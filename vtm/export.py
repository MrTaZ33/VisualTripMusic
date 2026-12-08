"""Export MP4 : rendu hors écran à pas fixe (reproductible) → frames brutes dans FFmpeg (NVENC) + piste audio."""
import math
import subprocess
from pathlib import Path

import imageio_ffmpeg
import moderngl

from vtm.renderer import Renderer

OUTPUT = Path("output")
HEIGHTS = {"720p": 720, "1080p": 1080, "1440p": 1440, "4K": 2160}


def output_path(audio, res, vertical, safe) -> Path:
    return OUTPUT / f"{Path(audio).stem}_{res}{'_9x16' if vertical else ''}{'_safe' if safe else ''}.mp4"


def export(audio, analysis, plan, res="1080p", vertical=False, safe=False, fps=60) -> Path:
    h = HEIGHTS[res]
    size = (h * 9 // 16, h) if vertical else (h * 16 // 9, h)
    out = output_path(audio, res, vertical, safe)
    OUTPUT.mkdir(exist_ok=True)

    ctx = moderngl.create_context(standalone=True)
    r = Renderer(ctx, analysis, plan, size, safe)
    fbo = ctx.simple_framebuffer(size)

    # shortcut: un seul passage FFmpeg ; pour les sets de 1 h+ en 4K, passer à des segments reprenables
    ff = subprocess.Popen([
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-",
        "-i", str(audio),
        "-map", "0:v", "-map", "1:a", "-vf", "vflip",  # OpenGL lit l'image de bas en haut
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "320k", "-shortest", str(out),
    ], stdin=subprocess.PIPE)

    n = math.ceil(float(analysis["duration"]) * fps)
    shown = -1
    try:
        for i in range(n):
            r.render(i / fps, fbo, (0, 0, *size))
            ff.stdin.write(fbo.read(components=3))
            pct = 100 * (i + 1) // n
            if pct != shown:
                print(f"Export : {pct} %", flush=True)
                shown = pct
    finally:
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("FFmpeg a échoué")
    return out
