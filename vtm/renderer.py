"""Renderer : dessine l'instant t d'après l'analyse et le show plan. Ne prend aucune décision artistique."""
from pathlib import Path

import moderngl
import numpy as np

from vtm.analysis import sample
from vtm.director import CAMERAS, TRANSITIONS

SHADERS = Path(__file__).parent / "shaders"
VERT = """#version 330
void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }
"""
SHOW = """#version 330
uniform sampler2D tex; uniform vec2 uView; out vec4 fragColor;
void main() { fragColor = texture(tex, gl_FragCoord.xy / uView); }
"""


def _smoothstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Renderer:
    def __init__(self, ctx: moderngl.Context, analysis, plan, size, safe=False):
        self.ctx, self.a, self.plan, self.size, self.safe = ctx, analysis, plan, size, safe
        common = (SHADERS / "common.glsl").read_text(encoding="utf-8")

        def prog(name):
            src = "#version 330\n" + common + (SHADERS / f"{name}.frag").read_text(encoding="utf-8")
            return ctx.program(vertex_shader=VERT, fragment_shader=src)

        self.scenes = {name: prog(name) for name in dict.fromkeys(s["scene"] for s in plan["segments"])}
        self.post = prog("post")
        self.show = ctx.program(vertex_shader=VERT, fragment_shader=SHOW)
        self.vaos = {p: ctx.vertex_array(p, []) for p in [*self.scenes.values(), self.post, self.show]}

        def target():
            tex = ctx.texture(size, 4, dtype="f2")
            tex.repeat_x = tex.repeat_y = False
            return tex, ctx.framebuffer([tex])

        self.bufA, self.bufB = target(), target()
        self.feedback = [target(), target()]
        self.cur = 0

        self.starts = np.array([s["start"] for s in plan["segments"]])
        self.tr_times = np.array([tr["t"] for tr in plan["transitions"]])
        beats = analysis["beats"]
        if safe:  # au plus ~3 impulsions par seconde
            kept = []
            for b in beats:
                if not kept or b - kept[-1] >= 0.34:
                    kept.append(b)
            beats = np.array(kept)
        self.beats = beats
        self.sync = int(plan["dna"]["sync"]["value"] == "beat")

    def _set(self, prog, **uniforms):
        for k, v in uniforms.items():
            if k in prog:
                prog[k].value = v

    def _draw_scene(self, seg, buf, f):
        prog = self.scenes[seg["scene"]]
        buf[1].use()
        sh = seg["shape"]
        self._set(prog, uRes=self.size, uMotion=f["motion"], uBeat=f["beat_pulse"] * seg["flash"],
                  uPhase=f["beat_phase"], uBass=f["bass"], uMid=f["mid"], uHigh=f["high"], uEnergy=f["energy"],
                  uShape=tuple(sh[:4]), uShape2=tuple(sh[4:]), uSym=float(seg["symmetry"]), uDetail=seg["detail"],
                  uCam=CAMERAS.index(seg["camera"]), uCamSpeed=seg["camera_speed"], uEvolve=seg["evolution"],
                  uBeats=f["beats_count"], uColor=f["color"], uSync=self.sync, uSym3=float(seg["sym3d"]))
        if "uPal" in prog:
            prog["uPal"].write(np.array(seg["palette"], dtype="f4").tobytes())
        self.vaos[prog].render(moderngl.TRIANGLES, vertices=3)

    def render(self, t, target: moderngl.Framebuffer, viewport):
        f = sample(self.a, t, self.beats)
        if self.sync:  # couleurs : petit pas à chaque beat, grand pas en début de mesure (4 beats)
            b = f["beats_count"]
            f["color"] = float(0.015 * (np.floor(b) + _smoothstep(np.mod(b, 1) * 4)) + 0.06 * (np.floor(b / 4) + _smoothstep(np.mod(b / 4, 1) * 4)))
        else:  # morceau peu rythmé : les couleurs respirent avec l'énergie
            f["color"] = 0.04 * f["motion"] + 0.15 * f["energy_slow"]
        if self.safe:
            f["beat_pulse"] *= 0.5
        segs = self.plan["segments"]
        k = max(int(np.searchsorted(self.starts, t, side="right")) - 1, 0)

        # Transition en cours ? (centrée sur la frontière entre deux segments)
        mix, a_seg, b_seg, style = 0.0, segs[k], None, 0
        if len(self.tr_times):
            j = int(np.argmin(np.abs(self.tr_times - t)))
            tr = self.plan["transitions"][j]
            if abs(t - tr["t"]) < tr["dur"] / 2:
                a_seg, b_seg = segs[j], segs[j + 1]
                mix = _smoothstep((t - tr["t"] + tr["dur"] / 2) / tr["dur"])
                style = TRANSITIONS.index(tr["style"])

        self._draw_scene(a_seg, self.bufA, f)
        if b_seg is not None:
            self._draw_scene(b_seg, self.bufB, f)

        prev_tex, _ = self.feedback[self.cur]
        out_tex, out_fbo = self.feedback[1 - self.cur]
        out_fbo.use()
        self.bufA[0].use(0)
        self.bufB[0].use(1)
        prev_tex.use(2)
        # Réglages de post-traitement : ceux de A, glissant vers ceux de B pendant la transition
        def lerp(key):
            return a_seg[key] if b_seg is None else a_seg[key] + (b_seg[key] - a_seg[key]) * mix
        self._set(self.post, texA=0, texB=1, texPrev=2, uMix=mix, uStyle=style, uSafe=int(self.safe),
                  uRes=self.size, uMotion=f["motion"], uBeat=f["beat_pulse"] * lerp("flash"), uBass=f["bass"],
                  uHigh=f["high"], uEnergy=f["energy"], uContrast=lerp("contrast"))
        self.vaos[self.post].render(moderngl.TRIANGLES, vertices=3)
        self.cur = 1 - self.cur

        target.use()
        self.ctx.viewport = viewport
        out_tex.use(0)
        self._set(self.show, tex=0, uView=viewport[2:])
        self.vaos[self.show].render(moderngl.TRIANGLES, vertices=3)
