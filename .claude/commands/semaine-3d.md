---
description: Produit la série 3D de la semaine (5 épisodes) et la prépare dans Metricool en brouillon
---
Lis `studio3d/CLAUDE.md`, `INSTRUCTIONS_CLAUDE.md`, `historique.md` et le dernier fichier de `analyses/`.

1. Avec le MCP Metricool (marque Horsetrack uniquement), regarde les résultats des épisodes 3D déjà publiés :
   quels hooks, looks et thèmes ont le mieux marché. Note tes conclusions dans `analyses/`.
2. Écris 5 épisodes variés (émotion, humour/POV, « erreur évitée grâce au suivi », saison, coulisses), une fonction de l'app chacun.
3. Produis-les (voix, aperçus regardés, rendu final), copie-les dans `semaines/AAAA-MM-JJ/`, commit et push sur `main`.
4. Programme-les dans Metricool en **brouillon** (`draft: true`), 1 par jour, horaires de `getBestTimeToPostByNetwork`,
   avec `isAiGenerated: true`. Vérifie `getScheduledPosts` pour éviter les doublons.
5. Ajoute les épisodes à `historique.md` et fais-moi un récap court.
