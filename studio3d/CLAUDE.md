# Studio 3D Horsetrack — « Histoires d'écurie »

Document de référence pour Claude Code. Lis-le en entier avant de toucher au studio.
Les règles de `ROUTINE_AUTO.md` (garde-fous) et `INSTRUCTIONS_CLAUDE.md` (Metricool) s'appliquent aussi ici.

## 1. Le but
Une série de vidéos courtes (20–30 s, 9:16) qui racontent des **histoires d'écurie** en 3D, avec voix off,
et qui finissent naturellement sur Horsetrack. Objectif : abonnés Instagram + téléchargements de l'app.
Production la plus rapide possible : la fondatrice écrit une idée en une phrase → Claude livre la vidéo finie.

## 2. Ce qui existe déjà
```
studio3d/
  render/scene.html     scène three.js : décors (looks), cheval animé, caméras, sous-titres, carte de fin
  render/render.py      rendu Playwright → ffmpeg (une vidéo par scène, puis assemblage + son)
  render/tts.py         voix ElevenLabs + horodatage mot à mot (API, clé ELEVENLABS_API_KEY)
  render/sync_timing.py cale la durée des scènes et l'apparition des mots sur la voix
  episodes/*.json       un épisode = une liste de scènes (voir §5)
  assets/Horse.glb      cheval low-poly animé (galop) — exemple three.js, licence MIT
  exemples/ep01-tonnerre.mp4  premier épisode (muet, calé sur la voix)
```
Rendu actuel : ~25 s de vidéo en ~3 min sur un serveur sans GPU, beaucoup plus vite sur un Mac.

## 3. Installation (une fois, sur le Mac ou l'environnement Claude Code)
```bash
cd studio3d
npm install
pip install playwright && playwright install chromium
brew install ffmpeg            # si absent
export ELEVENLABS_API_KEY=...  # dans ~/.zshrc ou les variables d'environnement de Claude Code
```

## 4. Produire un épisode
```bash
python render/tts.py episodes/epXX.json                      # voix + timings
python render/render.py episodes/epXX.json --stills          # 3 images par scène → out/epXX/ : LES REGARDER
python render/render.py episodes/epXX.json --audio voice/epXX.mp3
python render/render.py episodes/epXX.json --only later      # re-rendre une seule scène puis réassembler
```
Vidéo finale : `out/epXX.mp4`. Pour publier : la copier dans `semaines/AAAA-MM-JJ/` (URL publique pour Metricool).

## 5. Format d'un épisode
Chaque scène : `id`, `look` (night, grey, dawn, day, golden, brand), `anim` (idle, walk, trot, gallop, jump),
`cam` (push, orbit, side, track, low, wide, still), `caption` (texte écran, `\n` = retour ligne),
`voice` (texte lu). `dur` et `wordTimes` sont calculés automatiquement, ne pas les écrire.
Dernière scène toujours `look: "brand"`.

## 6. Règles d'écriture
- **Hook en moins de 2 s**, lisible en 1 s, qui crée une question (« Personne ne voulait de lui. »).
- Arc en 5 temps : hook → problème → déclic (le suivi) → résultat → morale → Horsetrack.
- **Une seule fonction de l'app par épisode** (soins & rappels, séances, concours, journal, budget, partage DP…).
- Ancrer dans la saison (décembre : boue, couvertures, tonte, jours courts, fêtes, budget de fin d'année).
- Histoires inventées → étiquette « fiction » visible (champ `label`). Jamais présentées comme de vrais témoignages.
- Santé : l'app organise, le véto soigne. Aucun conseil médical chiffré.
- Voix off IA ElevenLabs validée par la fondatrice pour ce studio (03/12/2026) → déclarer `isAiGenerated: true` / `isAigc: true`.
- Ton : tutoiement, complice, simple. Phrases de voix off courtes (8 mots max).

## 7. Feuille de route design (par ordre d'impact) — à attaquer une par une
1. **Charte Horsetrack** : la carte de fin et les sous-titres doivent suivre la charte (fond #F6F4F0, #231B6B,
   accents #6C5FD6/#B8B0F2, titres Fraunces, texte Inter). Aujourd'hui la carte de fin est verte/dorée : à refaire.
2. **Vraies captures de l'app** (`../captures/`) dans un iPhone 3D ou à plat sur la carte de fin, et une scène
   « démo » où l'écran de la fonction apparaît (ex. `sante_crop.png` pour un épisode rappels).
3. **Meilleur cheval** : modèle plus détaillé avec plusieurs animations (pas, trot, arrêt, tête qui broute),
   textures robe (bai, alezan, gris, pie). Garder des licences libres (CC0/MIT) et noter la source dans `assets/LICENCES.md`.
4. **Personnage** : une cavalière stylisée (low-poly cohérent) pour les scènes « Léa ».
5. **Décors** : écurie/box, carrière avec lettres de dressage, paddock boueux, neige, nuit avec lampe frontale.
6. **Rendu** : post-traitement (bloom léger, profondeur de champ, grain), ombres douces, brouillard volumétrique.
7. **Mouvement** : transitions entre scènes (whip, zoom, raccord), caméra plus vivante (petits tremblements, focus pulls).
8. **Son** : réutiliser les bruitages et le fond de `../scripts/render_reel.py` + sabots synchronisés au galop.
9. **Vitesse** : rendu des scènes en parallèle (un navigateur par scène), cache des scènes inchangées.

Après chaque amélioration : rendre les aperçus (`--stills`), les regarder, puis re-rendre `ep01` pour comparer.

## 8. Contrôle qualité avant de livrer
Aperçus regardés · texte jamais coupé ni sur le visage du cheval · aucune faute · cheval toujours dans le cadre ·
voix et sous-titres synchronisés · étiquette fiction présente · fin = Horsetrack + « Gratuit sur l'App Store ».
