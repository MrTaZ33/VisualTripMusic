# VisualTripMusic

Visuels psychédéliques générés à partir d'un morceau de musique : fractales 2D et 3D, kaléidoscopes, tunnels, couleurs saturées, le tout synchronisé sur le beat, le tempo et la structure du morceau.

- **100 % scripté** : shaders GLSL et traitement du signal, aucune IA générative.
- **Reproductible** : le même fichier audio donne toujours la même animation.
- **Temps réel ou export** : aperçu en direct, export MP4 en 16:9 ou 9:16 jusqu'en 4K.

> ⚠️ Contient des effets lumineux rapides. Un mode safe limite les flashs pour les personnes photosensibles.

## Statut

10 scènes 2D/3D (Julia, plongeon Mandelbrot, Droste, kaléidoscope, fluide, mandala, tunnel, Mandelbulb, vol dans l'éponge de Menger, cathédrale apollonienne), « ADN visuel » calculé depuis l'audio et affiché, aperçu temps réel. Export MP4 jusqu'en 4K, interface graphique, historique YouTube.

## Prérequis

- Windows 11, GPU compatible OpenGL 3.3+ (développé sur RTX 2080)
- Python 3.12
- Rien d'autre : FFmpeg et Deno (pour YouTube) sont installés dans le venv par `pip`

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .[dev]
```

## Utilisation

**Interface** : double-clic sur `VisualTripMusic.bat`.

1. Choisis un fichier, colle un lien YouTube, ou double-clique un morceau de l'historique YouTube.
2. **Générer** : téléchargement (YouTube) + analyse + plan.
3. **Lire en direct** (fenêtre temps réel) ou **Exporter MP4** (720p → 4K, dans `output/`), puis **Lire le MP4**.

Même morceau + mêmes options = même rendu, image pour image.

**Ligne de commande** :

```powershell
# Aperçu temps réel (Espace : pause, ←/→ : ±10 s, Échap : quitter) — fichier ou lien YouTube
.\.venv\Scripts\python -m vtm play morceau.mp3 [--vertical] [--safe]
.\.venv\Scripts\python -m vtm play "https://www.youtube.com/watch?v=..."

# Export MP4 (NVENC) dans output/
.\.venv\Scripts\python -m vtm export morceau.mp3 --res 4K [--vertical] [--safe]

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

## Licence

[MIT](LICENSE)
