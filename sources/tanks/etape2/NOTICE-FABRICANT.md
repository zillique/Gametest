# Notice : fabriquer un quartier

Lire avant : `FICHE-VILLE.md` (ses règles, le tableau du quartier, les critères d'un lot) et les erreurs de `REGLES.md`. Le modèle à imiter est `v1.py`, `n1.py`, `a1.py` ou `r1.py`.

## Préparer
- `S` : dossier de travail hors du dépôt. `export TROIS=<paquet three 0.188.0>`. `N` : dossier npm qui contient `dep.mjs`. Python avec numpy, scipy, Pillow et bpy.
- Dans `S` : `mat/` (photos, faites par `matieres.py`, `divers.py`, `affiches.py`, `ruines.py`), `ciel_lumiere.hdr`, `ciel_vu.hdr`, et `contexte/`, fait par `node contexte.cjs $S/contexte V1,N1,A1,R1,<immeubles du lot>`.
- À écrire : un fichier par immeuble, `v2.py`, avec `construit(f, b, Z, enseigne)`. Pièces répétées : `communs.py`. Rien d'autre à déclarer : distance au bord, pages de lumière et contrôles suivent tout seuls.
- Ne pas toucher : `maquette/`, `tank/`, `conduite/`, `livre/`, `v1.py`, `n1.py`, `a1.py`, `r1.py`.

## Fabriquer, sans lumière (LISTE = V1,N1,A1,R1 et les immeubles du lot, LOT = le lot seul)
Toutes les commandes se lancent dans `etape2/`.
1. `python scene.py $S LISTE`
2. `python faces.py $S LOT` : triangles que personne ne voit de près. Les enlever.
3. `node formes.mjs $S LOT && python formes.py $S LOT image` : 0 faute. Rouge : dépasse. Bleu : manque.
4. `node ../conduite/controles.mjs` : sans faute.
5. Essai à l'aveugle par un agent neuf : voisins et vis-à-vis côte à côte.

## Lumière et mesures
6. Carte : envoyer `lumiere.py`, `scene.npz`, `ciel_lumiere.hdr` (et `morceaux_rue.json` pour la zone détruite), puis `python lumiere.py <dossier> 400 GPU lots=LOT,<sol de la rue> proc=8`. Compter 146 s par million de points. Rapporter les `lum_<nom>.npz`.
7. `python habille.py $S`, `python ciel_leger.py $S`, `node compresse.mjs $S $N`. Reflets : `node prises.cjs $S $S/img 960 540 cuire`, puis `compresse.mjs` encore.
8. Lumière réduite, accord du commanditaire « Q23 OUI ». Prendre d'abord des vues à 6 m de chaque lot avec la lumière entière : `node prises.cjs $S $S/avant 1920 1080 - V2_6m=...`. Puis `python demi.py $S`, `python scene.py $S LISTE`, `python habille.py $S pages`, `node compresse.mjs $S $N`, les mêmes vues dans `$S/apres`, et `python ecart.py $S/avant $S/apres $S` : 7,8 % au plus.
9. `node tour.cjs $S LOT`, `node axe.cjs $S <ouest, sud, est ou nord>`, `node appels.cjs $S`.
10. `python controle.py $S` : 0 faute. Une mesure absente compte comme une faute.
11. `prises.cjs` : quatre vues avec et sans `taille=512`, écart moyen de 1 sur 255 au plus ; chaque joint à 2 m, aucune fuite de lumière.
12. `python budget.py`, puis chiffres refaits dans `FICHE-VILLE.md`.

## Pièges
- `scene.py` réécrit `obstacles_rue.json` si R1 est dans la liste : vérifier avec git qu'il n'a pas changé.
- Étages en avancée (V3, V4, V6, V7) : 8 et 20 cm se comptent depuis le mur avancé de la maquette.
- Changement de détail au-dessus de 1,11 % : ajouter l'immeuble dans `ELOIGNE` (`limites.py`), refaire `tour.cjs` et `budget.py`. Ne jamais relever un seuil.
- Réduction de lumière : ne jamais relever le réglage de `REDUCTION`. Un lot au-dessus de 7,8 % reçoit un seuil plus bas dans `SERRE` (`limites.py`). `scene.py ... fin` redonne la lumière entière. Forme changée ou lumière refaite : relancer `demi.py`. À faire sur la lumière définitive seulement : sur une lumière d'essai, le grain empêche de réduire (R1 garde 92 % au lieu de 64 %).
- Une carte de lumière ne peut pas dépasser 1 024 points de côté : couper la surface.
- Un contrôle modifié se prouve avec `essais_fautifs.py` : l'exemple sain doit passer, chaque exemple fautif doit être refusé pour sa faute à lui.
- Longs calculs en arrière-plan. Aucun envoi dans `livre/` avant l'accord d'un agent neuf.
