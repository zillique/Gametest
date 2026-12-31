# Fiche : alléger ce que le combat dessine

## D'où viennent les appels (relevé dans la page, `combat/releve-dessins.cjs`)
- Un tank a 10 morceaux : caisse, tourelle, masque, tube, trappes, roues, barbotins, poulies, rouleaux, maillons. Avec l'ombre douce du dessous et le feu : 12 appels ; 1 ou 2 de plus quand une jupe est tombée.
- **Les 24 appels et les 120 014 triangles : chaque tank est dessiné deux fois.** Dès qu'une fumée est à moins de 28 m, le feu redessine tous les tanks pour connaître la distance de la tôle, afin que la fumée s'efface en douceur en la touchant.
- **Les « 36 petits appels d'ombre » sont ce second dessin, pas des ombres** : 12 par tank, trois tanks visibles. Ce sont les seuls `Mesh ShaderMaterial` du tank.
- L'ombre : encore 10 appels et 59 780 triangles, avec la version de près.
- Les roues et chenilles d'un tank hors de l'image sont dessinées quand même (6 appels, 2 fois).

## Ce qui est regroupé, du plus gros gain au plus petit
| Point | Avant, par tank | Après | Risque |
|---|---|---|---|
| Distance pour la fumée : une silhouette d'un seul morceau, 14 892 triangles | 10 à 12 appels, 60 000 triangles de près | 1 et 15 000 | bord de la fumée un peu différent contre la tôle |
| Ombre : la même silhouette | 10 à 12 appels, 60 000 | 1 et 15 000 | ombre du tank sur lui-même, vue de près |
| Tourelle, masque, tube et trappes ensemble ; roues et chenilles ensemble | 9 appels | 2 | aucun attendu : mêmes triangles, mêmes images |
| Tank hors de l'image : plus rien | 12 appels | 0 | une pièce tombée loin doit rester visible |

La caisse garde son appel, car ses jupes se plient ; les jupes tombées, le feu et l'ombre douce aussi.

## Comment
Chaque pièce garde sa place dans une petite image de nombres, une par tank, relue par la carte pour chaque point. Les formes réunies sont faites une fois au chargement et partagées par tous les tanks. `tank/reunis.js` transforme un tank déjà créé ; la page de conduite, qui ne l'appelle pas, ne change pas.

La silhouette (`tank/livre/ombre.bin`, faite par `tank/fabrique-ombre.cjs`) ne contient que des numéros de points de `tank.glb` : la refaire si `tank.glb` change. Les maillons des deux bouts de la chenille y sont plus détaillés que les autres.

## Pour contrôler
- `node combat/releve-dessins.cjs 3 120` : appels et triangles, par tank et par rôle, au pire moment d'une partie.
- `node combat/images-dessins.cjs <projet> <dossier> simple|beau` avant et après, puis `python3 combat/compare-dessins.py <avant> <après> planche.jpg` : sort en erreur à partir de 0,1 % de l'image changée.
