"""Lien YouTube → fichier audio local (FLAC), gardé dans downloads/ pour rester reproductible."""
import sys
from pathlib import Path

import imageio_ffmpeg
import yt_dlp

DOWNLOADS = Path("downloads")


def is_url(s: str) -> bool:
    return s.startswith(("http://", "https://"))


def download(url: str) -> Path:
    opts = {
        "format": "bestaudio/best",
        "outtmpl": str(DOWNLOADS / "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "noprogress": True,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        # YouTube exige un runtime JS ; deno est installé dans le venv (paquet pip), à côté de python.exe
        "js_runtimes": {"deno": {"path": str(Path(sys.executable).with_name("deno.exe"))}},
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "flac"}],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        path = DOWNLOADS / f"{info['id']}.flac"
        print(f"YouTube : {info.get('title', info['id'])}", flush=True)
        # Déjà téléchargé : on réutilise le même fichier → même hash → même visuel
        if not path.exists():
            print("Téléchargement…", flush=True)
            ydl.process_ie_result(info, download=True)
    return path
