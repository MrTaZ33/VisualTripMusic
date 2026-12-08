# VisualTripMusic — consignes pour Claude

Générateur de visuels psychédéliques (2D, 3D, fractales) pilotés par l'analyse d'un morceau de musique.
Projet perso. L'utilisateur est dev mais pilote : Claude code, l'utilisateur valide.

## Règles non négociables

- **Aucune IA générative pour l'image.** Tout visuel est scripté (shaders GLSL, maths). L'analyse audio est du traitement du signal classique.
- **Reproductible** : même fichier audio exact (SHA-256) + même version du moteur = même animation, image pour image.
  - Graine = SHA-256 du fichier → `numpy.random.Generator(PCG64)` dédié. Jamais de `random` global, d'heure, ni d'ordre non déterministe.
  - Toute modif qui change le rendu d'un morceau existant incrémente `ENGINE_VERSION`, écrit dans le show plan.
- **100 % automatique** : pas de réglages artistiques exposés. Seules options : format, résolution, mode safe.
- **Mode safe** (flashs) activable : limite à ~3 flashs/s et adoucit les variations de luminance.
- Style de code : skill `ponytail` (changement minimal complet, pas d'abstraction "pour plus tard").

## Stack

- Python 3.12 (analyse, director, orchestration) + GLSL 330 (tout le visuel).
- Rendu : ModernGL ; fenêtre d'aperçu : moderngl-window.
- Analyse audio : librosa (+ numpy/scipy). Pas d'Essentia (pas de bindings Python sous Windows).
- Export : frames lues du FBO → pipe stdin FFmpeg → encodeur NVENC (h264_nvenc / hevc_nvenc), audio muxé.
- Machine cible : Windows 11, NVIDIA RTX 2080.

## Architecture (pipeline en 4 étapes)

```
audio → analysis/ → analyse (cache .npz par hash)
      → director/ → show_plan.json (scènes, temps, palettes, transitions) — fonction pure
      → render/   → render(t) : compositor 2D/3D + post-fx + transitions (GLSL)
      → player/ (temps réel, horloge = audio)  |  export/ (pas fixe → FFmpeg, par segments)
```

- Le director calcule un **ADN visuel** (variables globales du morceau + variables par section, chacune avec sa raison) à partir des descripteurs audio et de la graine ; `director.describe()` l'affiche, l'interface aussi.
- Synchro : si l'ADN dit `sync = beat`, la caméra (`camT()`) avance par poussées d'un beat et les couleurs (`uColor` dans `pal()`) changent au beat et à la mesure ; sinon horloge fluide `motion`. Zoom infini 3D (caméra `scale`) réservé aux scènes de `director.SELF_SIMILAR`.
- Le renderer ne décide rien : il dessine `t` d'après le plan. Player et export partagent le même renderer.
- Scènes = `vtm/shaders/<nom>.frag`, déclarées dans `director.SCENES`. Uniforms communs dans `common.glsl` (forme, symétrie, détail, caméra) ; `post.frag` ne fait que transitions + contraste (aucun effet superposé, image nette).
- Longs sets (1 h+) : analyse par blocs, export par segments reprenables puis concaténés.
- Formats natifs 16:9 et 9:16 (les scènes connaissent leur ratio, pas de recadrage). Aperçu 720p, export jusqu'en 4K.
- Sources audio : fichiers locaux, ou liens YouTube téléchargés une fois en FLAC dans `downloads/` (historique dans `downloads/history.json`). Spotify impossible (DRM).

## Cahier des charges (résumé)

- Usages : clips vidéo + écoute perso.
- Genres prioritaires : électro rythmée, ambient/chill, hip-hop/dub/reggae.
- Réagit à : beat/kick, BPM (variable), bandes basses/médiums/aigus, énergie, structure (intro/montée/drop/break), ambiance (mode, tempo, brillance), mélodie/notes.
- Synchro serrée sur les passages rythmés, fluide sur les passages calmes. Fréquence des changements de scène selon le morceau.
- Visuel : surtout abstrait, éléments figuratifs émergents (yeux/visages, nature/champignons, créatures, géométrie sacrée).
- Effets : respiration, kaléidoscope, tunnels/zooms infinis, feedback, morphing, motifs qui coulent, aberration chromatique, particules.
- Fractales : Mandelbrot/Julia, IFS/fractal flames, Mandelbulb, Mandelbox/Menger. 2D seule, 3D seule, alternées ou superposées.
- Couleurs : toujours très saturées, palette par morceau qui évolue selon les sections.
- Texte (titre/artiste, paroles) : optionnel, off par défaut. Paroles = plus tard (fichiers .lrc).
- Transitions toujours douces.

## MVP

Fichier audio → 4-5 scènes (Julia 2D, kaléidoscope, tunnel, Mandelbulb 3D), réaction beat/BPM/basses/énergie,
transitions smooth, palette auto, reproductible, aperçu temps réel 720p. Export vidéo ensuite.
