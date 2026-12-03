---
description: Crée un épisode « Histoires d'écurie » 3D complet à partir d'une idée
argument-hint: [idée en une phrase, optionnelle]
---
Lis `studio3d/CLAUDE.md`, `historique.md` et les garde-fous de `ROUTINE_AUTO.md`.

Idée de la fondatrice : $ARGUMENTS
(Si vide : propose toi-même une histoire de saison qui n'a pas déjà été faite.)

1. Écris `studio3d/episodes/epNN-<slug>.json` (numéro suivant) en suivant les règles d'écriture du §6.
2. `python render/tts.py` puis `--stills` : regarde chaque image et corrige ce qui ne va pas.
3. Rendu final avec la voix. Vérifie la checklist du §8.
4. Montre-moi le chemin de la vidéo, la légende et les hashtags. Ne programme rien sans mon accord.
