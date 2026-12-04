# Étape 2-3 : les 18 vidéos Nelyvo

- `videos/` : les 18 fichiers finaux (1080 × 1920, 30 i/s, H.264, AAC), nommés Nelyvo_01_A.mp4 … Nelyvo_10_A.mp4.
- `FICHES_VIDEOS.md` : sources, images générées, remplacements, points à trancher, notes de contrôle qualité.
- `controle_qualite/` : planches d'images (une toutes les 0,5 s), mosaïque des 18 premières images, mesures.
- `sources_preparees/` : images agrandies par IA, animations des vagues, clips R1c retouchés (pour remonter sans régénérer).
- `outils/` : scripts de montage (Python, PIL, ffmpeg). Les chemins du bloc de tête de `build.py` pointent vers le dossier de travail de la session et sont à adapter.
