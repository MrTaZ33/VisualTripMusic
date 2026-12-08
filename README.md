# VisualTripMusic

Visuels psychédéliques générés à partir d'un morceau de musique : fractales 2D et 3D, kaléidoscopes, tunnels, couleurs saturées, le tout synchronisé sur le beat, le tempo et la structure du morceau.

- **100 % scripté** : shaders GLSL et traitement du signal, aucune IA générative.
- **Reproductible** : le même fichier audio donne toujours la même animation.
- **Temps réel ou export** : aperçu en direct, export MP4 en 16:9 ou 9:16 jusqu'en 4K.

> ⚠️ Contient des effets lumineux rapides. Un mode safe limite les flashs pour les personnes photosensibles.

## Statut

En cours de conception — MVP en développement.

## Prérequis

- Windows 11, GPU compatible OpenGL 3.3+ (développé sur RTX 2080)
- Python 3.12
- [FFmpeg](https://ffmpeg.org/) dans le `PATH` (pour l'export vidéo)

## Architecture

```
audio → analyse → director (plan de scènes) → renderer GLSL → aperçu temps réel | export FFmpeg
```

Détails dans [CLAUDE.md](CLAUDE.md).
