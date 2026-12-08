# VisualTripMusic

Visuels psychédéliques générés à partir d'un morceau de musique : fractales 2D et 3D, kaléidoscopes, tunnels, couleurs saturées, le tout synchronisé sur le beat, le tempo et la structure du morceau.

- **100 % scripté** : shaders GLSL et traitement du signal, aucune IA générative.
- **Reproductible** : le même fichier audio donne toujours la même animation.
- **Temps réel ou export** : aperçu en direct, export MP4 en 16:9 ou 9:16 jusqu'en 4K.

> ⚠️ Contient des effets lumineux rapides. Un mode safe limite les flashs pour les personnes photosensibles.

## Statut

MVP fonctionnel : 4 scènes (Julia, kaléidoscope, tunnel, Mandelbulb), aperçu temps réel. Export vidéo à venir.

## Prérequis

- Windows 11, GPU compatible OpenGL 3.3+ (développé sur RTX 2080)
- Python 3.12
- [FFmpeg](https://ffmpeg.org/) dans le `PATH` (pour l'export vidéo)

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .[dev]
```

## Utilisation

**Interface** : double-clic sur `VisualTripMusic.bat`. Choisis un fichier ou colle un lien YouTube, puis ▶ Lire.

**Ligne de commande** :

```powershell
# Aperçu temps réel (Espace : pause, ←/→ : ±10 s, Échap : quitter) — fichier ou lien YouTube
.\.venv\Scripts\python -m vtm play morceau.mp3 [--vertical] [--safe]
.\.venv\Scripts\python -m vtm play "https://www.youtube.com/watch?v=..."

# Une image à un instant donné (reproductible octet par octet)
.\.venv\Scripts\python -m vtm snapshot morceau.mp3 --t 42 --out frame.png
```

La première analyse d'un morceau prend quelques secondes ; elle est ensuite mise en cache dans `cache/`.

Les liens YouTube sont téléchargés une fois en FLAC dans `downloads/` (via yt-dlp) puis réutilisés : garde ce fichier pour retrouver exactement le même visuel. Respecte les conditions d'utilisation de YouTube et les droits des artistes.

## Architecture

```
audio → analyse → director (plan de scènes) → renderer GLSL → aperçu temps réel | export FFmpeg
```

Détails dans [CLAUDE.md](CLAUDE.md).
