"""python -m vtm play <audio|lien YouTube> [--vertical] [--safe]
python -m vtm prepare <audio|lien YouTube>          # télécharge + analyse + plan, affiche AUDIO:<chemin>
python -m vtm export <audio> [--res 1080p] [--vertical] [--safe]
python -m vtm snapshot <audio> --t 42 --out frame.png [--vertical] [--safe]"""
import argparse
import json

from vtm import analysis, director, youtube

FPS = 60


def load(path):
    print("Analyse…", flush=True)
    a = analysis.analyze(path)
    p = director.plan(a)
    plan_path = analysis.CACHE / f"{a['sha']}.plan.json"
    plan_path.write_text(json.dumps(p, indent=1, ensure_ascii=False), encoding="utf-8")
    print(director.describe(p), flush=True)
    print(f"PLAN:{plan_path}", flush=True)
    return a, p


def play(args, size):
    import moderngl_window as mglw

    from vtm.player import Player

    Player.audio_path = args.audio
    Player.analysis, Player.plan = load(args.audio)
    Player.render_size, Player.safe = size, args.safe
    Player.window_size = (450, 800) if args.vertical else (1280, 720)
    # args non vide sinon moderngl-window relit sys.argv (nos propres arguments)
    mglw.run_window_config(Player, args=["-wnd", "pyglet"])


def prepare(args, size):
    load(args.audio)
    print(f"AUDIO:{args.audio}", flush=True)


def export(args, size):
    from vtm.export import export as run

    a, p = load(args.audio)
    print(f"MP4:{run(args.audio, a, p, args.res, args.vertical, args.safe)}", flush=True)


def snapshot(args, size):
    import moderngl
    from PIL import Image

    from vtm.renderer import Renderer

    a, p = load(args.audio)
    ctx = moderngl.create_context(standalone=True)
    r = Renderer(ctx, a, p, size, args.safe)
    fbo = ctx.simple_framebuffer(size)
    # Le feedback dépend des frames précédentes : 2 s de préchauffe à pas fixe → image reproductible
    n = 2 * FPS
    for i in range(n + 1):
        r.render(max(0.0, args.t - (n - i) / FPS), fbo, (0, 0, *size))
    Image.frombytes("RGB", size, fbo.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save(args.out)
    print(args.out)


def main():
    ap = argparse.ArgumentParser(prog="vtm")
    ap.add_argument("command", choices=["play", "prepare", "export", "snapshot"])
    ap.add_argument("audio", help="fichier audio ou lien YouTube")
    ap.add_argument("--vertical", action="store_true", help="9:16 au lieu de 16:9")
    ap.add_argument("--safe", action="store_true", help="limite les flashs (photosensibilité)")
    ap.add_argument("--t", type=float, default=30.0, help="snapshot : instant en secondes")
    ap.add_argument("--out", default="snapshot.png")
    ap.add_argument("--res", default="1080p", choices=["720p", "1080p", "1440p", "4K"], help="export : résolution")
    args = ap.parse_args()
    if youtube.is_url(args.audio):
        args.audio = youtube.download(args.audio)
    size = (720, 1280) if args.vertical else (1280, 720)
    {"play": play, "prepare": prepare, "export": export, "snapshot": snapshot}[args.command](args, size)


if __name__ == "__main__":
    main()
