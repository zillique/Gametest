# Budget de la ville entière

Calculé le 29/12/2026, complété le 30/12/2026 avec N1, A1 et R1, avec `python budget.py` sur les 70 immeubles du plan : 4 920 vues, tous les 4 m sur les deux trajets, 24 directions. **Mesuré** : V1, N1, A1, R1, la rue de V1 et la rue des ruines. Les triangles de la ville n'ont pas été recomptés. Le poids de la lumière, lui, a été revu avec les quatre immeubles : voir « Lumière de la ville, revue avec quatre immeubles ». Il dépasse ce qui est écrit dans le premier tableau. **Estimé** : tout le reste, en supposant que chaque immeuble tient les mêmes limites que V1.

## Deux versions de la même ville

Mêmes rues, mêmes immeubles, mêmes couleurs, mêmes triangles. Seule la taille des images change.

| En Mo téléchargés | Ordinateur | Téléphone | D'où vient le chiffre |
|---|---|---|---|
| Photos des matières | 32 (512 puis 1024) | 7 (512 seulement) | mesuré pour les photos et planches déjà faites : 4,9 en 512 et 18,0 en 1024, plus 4 photos et 2 planches à faire |
| Lumière, 48 pages | 69 | 21 (pages de 512, estimé) | mesuré sur les pages actuelles : 1,43 Mo par page pleine, sans l'image des néons |
| Reflets, 75 flaques et 12 pour les vitres | 21,0 (512) | 6,1 (256) | mesuré : 0,24 et 0,07 par flaque |
| Formes de 70 immeubles, sol, objets | 35 | 35 | V1 mesuré : 0,36, plus les objets de rue |
| Deux tanks | 8 | 8 | un tank fait : 5,8 |
| Ciel | 0,11 | 0,11 | mesuré, 3,4 avant |
| three.js et la page | 0,75 | 0,75 | |
| **Total** | **environ 167** | **environ 78** | |
| **Limite** | **150, dépassée** | **90, tient** | |

**Ce qui fait tenir les 90 Mo sur téléphone** : les photos restent en 512, la lumière est en demi-taille et les reflets sont en 256. Une image deux fois plus petite de côté pèse environ quatre fois moins. Il reste environ 12 Mo de marge.

**Sur ordinateur, la limite de 150 Mo est dépassée d'environ 17 Mo.** L'ancien total de 140 comptait 0,98 Mo par page de lumière. Les pages de A1 et R1 pèsent plus lourd, car elles sont pleines et leur lumière varie beaucoup. Solution proposée, pas encore faite : garder la pleine finesse de lumière jusqu'à 15 m de haut, et la demi-taille au-dessus et sur les côtés peu vus. Si 40 % des pages passent en demi-taille, on gagne environ 20 Mo : 147 au total, donc juste.

Les reflets en 512 et en 256 ont été regardés sur les 4 flaques, sous 3 angles : pas de défaut, le 256 est seulement plus flou. La lumière en demi-taille est pesée, mais pas encore regardée à l'écran.

## Ce que coûte V1

| | Au départ | Maintenant |
|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 74 826 / pareil / pareil | 29 146 / 5 912 / 1 500 |
| Matières de rendu | 20 | 3, communes à toute la ville |
| Formes téléchargées | 1,11 Mo | 0,36 Mo, plus 0,11 commun à la ville |
| Mémoire de la lumière, V1 et rue | 6,1 Mo | 2,1 Mo |

Volets, tuiles, faîtières, géraniums et pains sont des exemplaires communs : dessinés une fois, posés partout avec leur taille, leur teinte et leur lumière.

## Ce que coûte N1

| | Limite | N1 |
|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 30 000 / 6 000 / 1 500 | 23 202 / 5 984 / 1 262 |
| Matières de rendu | 3 communes | les 3 mêmes que V1 |
| Formes téléchargées | | 0,41 Mo |
| Images ajoutées (tôle peinte, carrelage, planche des enseignes et affiches) | | 0,71 Mo en 512, 2,45 en 1024 |
| Points de lumière | | 133 334, à 16 par mètre |
| Temps du calcul de lumière, 400 passages, 2 processeurs | | 9 min 37 s (577 s), 593 s avec le chargement |

**Lumière des néons rangée à part.** Elle prend une troisième image par page. Presque rien à télécharger (0,2 Mo pour une page pleine, 0,0003 pour une page vide), mais 1 Mo de mémoire par page. Pour les 48 pages, ce serait 48 Mo de mémoire en trop : il faudra ne la garder que pour les pages de la rue des néons. **À faire.**

## Ce que coûte A1

| | Limite | A1 |
|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 30 000 / 6 000 / 1 500 | 21 627 / 5 958 / 1 442 |
| Matières de rendu | 3 communes | les 3 mêmes que V1 |
| Formes téléchargées | | 0,71 Mo |
| Images ajoutées (acier brossé) | | 0,18 Mo en 512, 0,59 en 1024 |
| Points de lumière | | 498 053 : 12 par mètre sur tout ce qui se voit depuis les rues, à toute hauteur ; 2 à 3 seulement sur ce qui ne se voit jamais |
| Place dans les pages de lumière | | 792 lignes sur 1 024, soit 2,4 Mo de mémoire avec l'image des néons (504 lignes avant) |
| Temps du calcul de lumière, 400 passages | | sur carte, avec R1 et la rue des ruines : 145 s pour les trois |

**Ce qui reste à 2 ou 3 points par mètre sur A1, et pourquoi cela ne se voit pas.** Le programme `visible.py` cherche ce que voient des caméras à 2,6 et 7 m de haut, partout sur les chaussées. Restent :

| Pièces | Où | Points par mètre | Pourquoi c'est caché |
|---|---|---|---|
| 1 à 10 | dessus des traverses, côté nord, à 9,4 et 12,8 m de haut, 5 travées | 5,3 | dessus de 19 cm de large, plus haut que l'oeil |
| 11 à 20 | dessus des traverses, côté ouest, aux mêmes hauteurs, 5 travées | 5,3 | pareil |
| 21 | dessous du plateau doré du comptoir, dans le hall, à 1,1 m | 2,6 | tourné vers le sol, sous l'oeil |
| 22 | dessous du distributeur, à 0,2 m du sol | 3,8 | tourné vers le sol |
| 23 | dessous de la casquette dorée du distributeur, à 1,9 m | 3,1 | tourné vers le sol, sous l'oeil |

S'y ajoutent 73 dessus de toits et de terrasses au-delà de 15 m (372 m²), visibles du ciel seulement. Si un jour la caméra vole, il faudra les refaire.

Les bureaux derrière les vitres (plafond, lampes, bureaux, stores) ne coûtent aucun triangle : un petit calcul par point de vitre, comme pour les fenêtres de V1. Une tour se juge à la distance de son pied, pas de son milieu, sinon elle passerait trop tôt en version simple.

**Une rue entière de tours** (A1 à A6), estimation à partir des points de A1 : 4,4 millions de points, 8,1 pages de lumière, soit 25 Mo de mémoire avec l'image des néons et 17 sans. Calcul de la lumière : environ 11 min sur carte.

## Ce que coûte R1

| | Limite | R1 | Rue des ruines |
|---|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 30 000 / 6 000 / 1 500 | 23 847 / 4 513 / 902 | sol 10 320 / 2 952 / 930 ; débris, quatre morceaux de rue, au plus 4 696 / 375 / 0 chacun |
| Matières de rendu | 3 communes | les 3 mêmes que V1 | les mêmes |
| Formes téléchargées | | 0,48 Mo | 0,19 Mo |
| Images ajoutées (terre et boue, planche des papiers peints et affiches) | | 0,57 Mo en 512, environ 2,2 en 1024 | |
| Points de lumière | 12 par mètre | 488 498 : 12 par mètre sous 15 m et 4 au-dessus, partout, vu ou pas | sol 135 047, débris 511 494, à 12 par mètre partout |
| Place dans les pages de lumière | | 888 lignes sur 1 024 | 1 400 lignes environ, en cinq bandes |

La rue est coupée en quatre morceaux de 8,75 m pour les débris. Chacun change de détail à la distance de son bord : aucun débris n'apparaît à moins de 28 m du joueur. R1 et V1 se jugent aussi à la distance de leur bord, et V1 change 5 m plus loin.

**Ce que coûtent les débris.** Leur lumière prend autant de points que R1, car chaque petite face a ses propres points. Si la mémoire manque, c'est là qu'il faudra réduire en premier.

## Les quatre immeubles et leurs rues ensemble

| | Limite | Mesuré |
|---|---|---|
| Téléchargé en tout sur ordinateur, three.js compris | 35 Mo | 33,8 Mo |
| Téléchargé en tout sur téléphone, three.js compris | | 15,5 Mo |
| Premier affichage, three.js compris | 15 Mo | 13,0 Mo |
| Grandes images, reçues en cours de jeu | | 20,8 Mo |
| Mémoire des images | 110 Mo | 71,6 Mo : photos 40,5, lumière 15,7 (5 pages), reflets 15,4 |
| Matières de rendu | 24 | 3 |

Ces poids viennent d'une lumière d'essai à 4 passages. Ils sont à repeser avec la lumière finale (`controle.py`).

**Petites images d'abord, grandes ensuite.** Au départ : photos en 512, reliefs en 256, reflets en 256. Pendant le jeu, les grandes arrivent une par une, la carte en reçoit une par image dessinée, puis la finesse monte en 2 secondes. D'une image à la suivante, l'écart moyen mesuré est de 0,05 sur 255 au plus. Sur téléphone (`?taille=512`), rien n'est remplacé.

**Défaut trouvé et réparé.** Les photos en 512 étaient fausses depuis l'étape précédente : sols et affiches trop clairs, rouille noire. L'outil de réduction mélangeait la couleur et la transparence, où une autre donnée est rangée. Les photos en 1024 étaient justes, et toutes les images montrées jusqu'ici étaient en 1024. Après réparation, l'écart moyen entre 512 et 1024 est de 0,5 à 0,7 sur 255 sur quatre vues.

## Ville entière, comparée aux seuils

| | Seuil | Prévu | Avis et solution |
|---|---|---|---|
| Triangles à l'écran, pire vue | 600 000 | 596 000 (vue courante 313 000) | Juste. Tient seulement avec la **liste des immeubles visibles**, calculée d'avance pour chaque endroit. Sans elle : 680 000. |
| Appels de dessin | 150 | environ 190 si rien n'est fait | **Dépassé.** Réunir par rue les vitres et les versions lointaines, et mettre les exemplaires dans la version moyenne : environ 145. |
| Matières | 24 | 3 de rendu, 16 photos et 7 planches | Tient. |
| Mémoire des images, ordinateur | 200 Mo | environ 217 Mo | **Dépassé.** Lumière en demi-taille au-delà de 80 m : environ 170 Mo. |
| Mémoire des images, téléphone | 200 Mo | environ 100 Mo | Tient. |
| Fichier le plus lourd | 20 Mo | 4,8 Mo (un tank) | Tient. |
| Avant de jouer | 15 Mo | 13,9 Mo | Tient avec le plan plus bas, dans les deux versions. |

Triangles de la pire vue : immeubles 367 500, objets de rue 42 000, sol 40 000, fanions et câbles 25 000, lointain 2 000, tanks 75 000, leur ombre 30 000, leur reflet 15 000.

Mémoire sur ordinateur : photos 54, lumière 96 (48 pages, sans l'image des néons), reflets 7, deux tanks 40, ciel 17, divers 3. Sur téléphone : photos 14, lumière 24, reflets 2, tanks 40, ciel 17, divers 3.

### Lumière de la ville, revue avec quatre immeubles

Chaque quartier a maintenant un immeuble mesuré. On prend ses points par mètre carré de façade, multipliés par les façades de tout le quartier dans le plan. Toits, objets et pièces intérieures sont compris.

| Quartier | Modèle | Points par m² de façade | Façades du quartier | Points |
|---|---|---|---|---|
| Tours | A1 | 253 | 26 400 m² | 6,7 millions |
| Néons | N1 | 469 | 11 900 m² | 5,6 millions |
| Vieille ville | V1 | 1 457 | 5 100 m² | 7,5 millions |
| Rue détruite | R1 | 1 180 | 4 300 m² | 5,1 millions |
| Place, rues, trottoirs, ceinture | sol de la rue des ruines | 206 par m² de sol | environ 7 300 m² | 1,5 million |
| Débris de la rue des ruines | mesuré | | | 0,5 million |
| **Total** | | | | **environ 27 millions** |

Une page de lumière tient en pratique 540 000 points : cela fait **50 pages**, contre 43 prévues avant. Les tableaux de cette page comptent encore 48 pages. L'ancien compte de 40 millions (300 fois N1) reste comme plafond prudent : 75 pages, et là rien ne tiendrait.

## Matières prévues

Trois matières de rendu pour toute la ville : **ville** (tout ce qui est plein), **feuilles** (feuillages, fleurs, toiles), **verre**. Les images sont rangées dans un seul tableau, chargées par quartier.

- Déjà faites (12 photos et 5 planches) : terre et boue, planche des papiers peints, enduit, bois, bois peint, tuiles, pierre, brique, pavés, dalles, tôle peinte, carrelage, fer et rouille, tons des pavés, planche des petites choses, planche des néons.
- Tours (2 de plus) : béton, bitume. L'acier brossé est fait.
- Rue détruite (2 de plus) : tôle ondulée, toile et sacs. Les gravats sont faits avec la brique, l'enduit et la terre.
- Une planche de petites choses par autre quartier (2).

## Calculé d'avance et téléchargé depuis Gametest

La règle : rien de fixe n'est recalculé en jeu.

- Lumière du soleil et du ciel, rebonds, ombres du décor, lumière des néons.
- Saleté, mousse, emplacement des flaques.
- Bords de l'enduit écaillé, mélange des deux enduits, rouille, ton des pavés, différences de ton des murs et des toits : **dans des images depuis cette version**. Avant, la carte graphique les calculait à chaque image.
- Relief des matières, reflets du décor dans les flaques et dans les vitres, liste des immeubles visibles, trois niveaux de détail.

**Flaques** : une photo ronde du décor prise au ras de chaque flaque. Le jeu la relit en supposant les façades posées sur une boîte simple, une par flaque : le reflet est continu, sans déchirure, avec un petit décalage des enseignes. Le contour vient d'une carte du niveau de l'eau et de la hauteur de chaque pavé. **Aucun miroir en direct.** S'il en fallait un, il redessinerait le décor : jusqu'à 370 000 triangles et une centaine de dessins de plus, donc hors budget.

## Ce qui reste calculé en direct

1. Les tanks : caisse, chenilles, roues, tourelle, canon.
2. L'ombre des tanks et des objets mobiles sur la maison et la rue. **À faire** : la page d'essai garde encore l'ombre vive de toute la maquette. Il faudra une ombre où seuls les objets mobiles comptent, posée sur la lumière calculée d'avance.
3. Le reflet des tanks dans la flaque la plus proche. **À faire.**
4. Obus, fumée, feu, débris, objets que l'on casse.
5. La caméra, les chocs, l'ennemi.
6. Les éclats du soleil et la force des reflets, qui changent avec l'angle de vue.
7. La lecture du reflet dans la photo de chaque flaque et les fines ondulations de l'eau. Seulement là où il y a de l'eau à l'écran.
8. **L'intérieur des pièces derrière les fenêtres.** La raison : la pièce doit bouger derrière la vitre quand on se déplace, une image fixe paraîtrait collée au carreau. Cela ne coûte aucun triangle, un petit calcul par point de fenêtre, et évite une image par pièce.
9. Le choix du niveau de détail et le fondu entre deux niveaux.
10. Le halo et les couleurs finales de l'image.

La page d'essai recalcule encore en direct les ombres de la maquette, une seule fois au chargement. Cela disparaît quand tout le décor est fini.

## Téléchargement par morceaux

| Ordre | Quoi | Mo |
|---|---|---|
| 1. Avant de jouer, les deux versions | Page et three.js 0,75 ; ciel 0,11 ; tank en images légères 2 ; photos en 512 sans les reliefs des autres quartiers 4,4 ; immeubles vus de la place, version lointaine 1 ; ceux de la place, version moyenne 1,2 ; exemplaires communs 0,1 ; lumière en demi-taille 3 ; flaques 0,8 ; vitres 0,5 | 13,9 |
| 2. Dès que l'on joue | La place en version fine, tank entier, fin des reliefs en 512 | environ 13 |
| 3. En roulant | La rue vers laquelle on roule d'abord, puis les autres, puis la ceinture | le reste, par rue |
| 4. À la fin, ordinateur seulement | Photos en 1024, une par une, en fondu | 25,6 |

Avec toutes les photos en 512 dès le départ (6,7), on serait à 16,2 Mo : c'est pour cela que les reliefs des autres quartiers attendent. La version légère du tank n'est pas encore faite.

Rien n'est affiché avant d'être prêt : la version légère reste en place, puis la fine arrive en fondu. Rien n'est déchargé en route, sauf les reflets des flaques lointaines.

## À surveiller

- **Changement de niveau.** L'objectif de départ, 0,1 % des points modifiés, n'est pas tenu à 31 m. L'écart de V1 et A1 a été accepté sur les images. Pour R1 la règle est : 1,11 % au plus au pire côté. Mesure par un tour complet, tous les 15 degrés, caméra immobile à 2,6 m, seul l'immeuble testé change. Les anciennes valeurs, prises de deux ou trois côtés, rataient souvent le pire : A1 à 76 m était donné à 0,18 %, c'est 0,46 %.

| Immeuble | Distance | Côtés mesurés (les autres tombent dans un immeuble) | Pire côté | Plus de 8 sur 255 | Plus de 16 sur 255 | Pire depuis une chaussée |
|---|---|---|---|---|---|---|
| V1 | 31 m | 14 sur 24 | 210° | 0,98 % | 0,68 % | 0,98 % |
| V1 | 76 m | 22 | 255° | 0,18 % | 0,11 % | 0,18 % |
| N1 | 31 m | 11 | 135° | 0,58 % | 0,35 % | 0,42 % |
| N1 | 76 m | 20 | 180° | 0,03 % | 0,02 % | 0 |
| A1 | 31 m | 14 | 30° | 0,76 % | 0,45 % | 0,76 % |
| A1 | 76 m | 21 | 120° | 0,46 % | 0,37 % | 0,46 % |
| R1 | 31 m | 17 | 150° | 0,85 % | 0,63 % | 0,79 % |
| R1 | 76 m | 19 | 180° | 0,01 % | 0,01 % | 0 |

  Angle : 0° à l'est, 90° au sud, 180° à l'ouest, 270° au nord. Ce sont des bords d'un point de large, les fleurs et les plantes. Le niveau moyen est presque plein (5 867 à 5 982 triangles sur 6 000) : aller plus bas demande une autre méthode, pas plus de réglages.
- **Le fondu dure 0,3 s, dans le temps** : il ne reste jamais figé si le tank s'arrête. On passe au niveau plus léger au-delà de 33 m et on revient en dessous de 29 m (79 et 72 m pour le niveau lointain). Pendant ces 0,3 s, les deux niveaux sont envoyés à la carte, mais chaque point de l'écran n'appartient qu'à un seul : vérifié sur 368 images de A1 et R1, aucun point dessiné par les deux.
- three.js 0.188.0, la même version que le tank et la conduite. Les formules de lumière de la ville sont écrites dans `matiere.js` pour garder l'aspect accepté.
- Image par seconde et chaleur : pas encore essayés sur un vrai téléphone.

## Calculer la lumière de la ville sur une carte graphique

- **Essayé pour de vrai** sur une carte T4 : A1, R1 et la rue des ruines, 400 passages.
- **Fichiers à envoyer** : `lumiere.py`, `scene.npz` (192 Mo aujourd'hui) et `ciel_lumiere.hdr` (0,7 Mo). Rien d'autre.
- **Versions** : Python 3.13, `pip install bpy==5.3.1 numpy==2.6.0`. Carte NVIDIA avec OptiX.
- **Commande** : `python lumiere.py <dossier> 400 GPU lots=A1,R1,sol_ouest proc=8`. `proc` partage la part du soleil entre les processeurs : le résultat est identique, au dernier chiffre, à celui d'un seul processeur. Un fichier `lum_<nom>.npz` par lot, écrit dès qu'il est fini.

| Temps mesurés, 400 passages | Points | Temps |
|---|---|---|
| Carte T4 et 8 processeurs, les trois lots | 993 137 | 145 s, dont 30 s pour le soleil |
| 2 processeurs sans carte, R1 seul | 323 361 | environ 30 min |

Soit 146 s par million de points avec la carte (30 pour le soleil sur les processeurs, 116 pour le reste), contre environ 93 min par million sur 2 processeurs : **environ 38 fois plus vite**.

| Ville entière, **estimé** | Points | Carte T4 et 8 processeurs | 2 processeurs |
|---|---|---|---|
| Compte par quartier | 26 millions | **environ 1 h 05** | environ 40 h |
| Plafond prudent | 40 millions | environ 1 h 40 | environ 62 h |

- **À ajouter** : la recherche des points cachés, environ 1 h 15 sur 2 processeurs, à faire avant.
- **Ce que l'estimation ne sait pas** : elle suppose que le temps par point reste le même. Une ville finie a beaucoup plus de triangles, donc des rayons un peu plus lents. La mémoire n'a pas été mesurée sur la carte. Il faudra envoyer la ville par quartier, avec les voisins, et garder chaque lot dès qu'il est fini.
- **Pas encore possible pour la ville entière** : seuls V1, N1, A1, R1 et deux rues sont modelés.
