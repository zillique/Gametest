# Budget de la ville entière

Calculé le 29/12/2026, complété le 30/12/2026 avec N1 et A1, avec `python budget.py` sur les 70 immeubles du plan : 4 920 vues, tous les 4 m sur les deux trajets, 24 directions. **Mesuré** : V1, N1, A1 et le bout de rue de V1. Les totaux de la ville n'ont pas été refaits avec les chiffres de A1. **Estimé** : tout le reste, en supposant que chaque immeuble tient les mêmes limites que V1.

## Deux versions de la même ville

Mêmes rues, mêmes immeubles, mêmes couleurs, mêmes triangles. Seule la taille des images change.

| En Mo téléchargés | Ordinateur | Téléphone | D'où vient le chiffre |
|---|---|---|---|
| Photos des matières | 32,3 (512 puis 1024) | 6,7 (512 seulement) | V1 mesuré : 3,3 en 512 et 12,7 en 1024, pour la moitié environ des matières de la ville |
| Lumière, 43 pages | 42,3 | 12,3 (pages de 512) | page de V1 mesurée : 0,98 entière, 0,29 en demi-taille |
| Reflets, 75 flaques et 12 pour les vitres | 21,0 (512) | 6,1 (256) | mesuré : 0,24 et 0,07 par flaque |
| Formes de 70 immeubles, sol, objets | 35 | 35 | V1 mesuré : 0,36, plus les objets de rue |
| Deux tanks | 8 | 8 | un tank fait : 5,8 |
| Ciel | 0,11 | 0,11 | mesuré, 3,4 avant |
| three.js et la page | 0,75 | 0,75 | |
| **Total** | **environ 140** | **environ 69** | |
| **Limite** | **150** | **90** | |

**Ce qui fait tenir les 90 Mo sur téléphone** : les photos restent en 512 (26 Mo de moins), la lumière est en demi-taille (30 Mo de moins) et les reflets sont en 256 (15 Mo de moins). Une image deux fois plus petite de côté pèse environ quatre fois moins. Les formes ne changent pas : elles font la moitié du total, ce sont elles qu'il faut surveiller.

**Sur ordinateur, la marge n'est que de 10 Mo.** Deux conditions : reflets des flaques en 512 (c'est fait), et lumière moins fine sur les néons et les tours.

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

**Lumière des néons rangée à part.** Elle prend une troisième image par page. Presque rien à télécharger (0,2 Mo pour une page pleine, 0,0003 pour une page vide), mais 1 Mo de mémoire par page. Pour les 43 pages, ce serait 43 Mo de mémoire en trop : il faudra ne la garder que pour les pages de la rue des néons. **À faire.**

## Ce que coûte A1

| | Limite | A1 |
|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 30 000 / 6 000 / 1 500 | 21 627 / 5 958 / 1 442 |
| Matières de rendu | 3 communes | les 3 mêmes que V1 |
| Formes téléchargées | | 0,71 Mo |
| Images ajoutées (acier brossé) | | 0,18 Mo en 512, 0,59 en 1024 |
| Points de lumière | | 299 987 : 12 par mètre sous 15 m et 4 au-dessus pour ce qui se voit de la rue ; 2 sur le côté collé à la tour ronde et sur l'arrière |
| Mémoire de la lumière | | 504 lignes sur 1 024 d'une page, soit 1,55 Mo (0,92 avant, à 5 ou 6 points par mètre) |
| Temps du calcul de lumière, 400 passages, 2 processeurs | | 21 min 7 s |

Les bureaux derrière les vitres (plafond, lampes, bureaux, stores) ne coûtent aucun triangle : un petit calcul par point de vitre, comme pour les fenêtres de V1. Une tour se juge à la distance de son pied, pas de son milieu, sinon elle passerait trop tôt en version simple.

**Une rue entière de tours** (A1 à A6), estimation à partir des points de A1 : 2,2 millions de points, 3,6 pages de lumière, soit 11 Mo de mémoire avec l'image des néons et 7,3 sans. Avec l'ancienne finesse : environ 6,5 et 4,4 Mo. Calcul de la lumière : environ 2 h 40 sur 2 processeurs.

V1, N1, A1 et leur bout de rue ensemble : 27,4 Mo sur le disque, 11,4 au premier affichage (la mémoire ne change pas : tout tient encore dans les 2 mêmes pages), 36,4 Mo de mémoire pour les photos, 6,3 pour la lumière et 11,2 pour les reflets.

## Ville entière, comparée aux seuils

| | Seuil | Prévu | Avis et solution |
|---|---|---|---|
| Triangles à l'écran, pire vue | 600 000 | 596 000 (vue courante 313 000) | Juste. Tient seulement avec la **liste des immeubles visibles**, calculée d'avance pour chaque endroit. Sans elle : 680 000. |
| Appels de dessin | 150 | environ 190 si rien n'est fait | **Dépassé.** Réunir par rue les vitres et les versions lointaines, et mettre les exemplaires dans la version moyenne : environ 145. |
| Matières | 24 | 3 de rendu, 18 images et 4 planches | Tient. |
| Mémoire des images, ordinateur | 200 Mo | environ 207 Mo | **Dépassé d'un rien.** Lumière en demi-taille au-delà de 80 m : environ 165 Mo. |
| Mémoire des images, téléphone | 200 Mo | environ 100 Mo | Tient. |
| Fichier le plus lourd | 20 Mo | 4,8 Mo (un tank) | Tient. |
| Avant de jouer | 15 Mo | 13,9 Mo | Tient avec le plan plus bas, dans les deux versions. |

Triangles de la pire vue : immeubles 367 500, objets de rue 42 000, sol 40 000, fanions et câbles 25 000, lointain 2 000, tanks 75 000, leur ombre 30 000, leur reflet 15 000.

Mémoire sur ordinateur : photos 54, lumière 86, reflets 7, deux tanks 40, ciel 17, divers 3. Sur téléphone : photos 14, lumière 22, reflets 2, tanks 40, ciel 17, divers 3.

**Lumière.** Les façades de la ville font 148 fois celles de V1, surtout à cause des tours. Même détail en vieille ville et rue détruite, moitié moins de points pour les néons, quatre fois moins pour les tours : 43 pages au lieu de 148.

## Matières prévues

Trois matières de rendu pour toute la ville : **ville** (tout ce qui est plein), **feuilles** (feuillages, fleurs, toiles), **verre**. Les images sont rangées dans un seul tableau, chargées par quartier.

- Déjà faites (14) : enduit, bois, bois peint, tuiles, pierre, brique, pavés, dalles, tôle peinte, carrelage, fer et rouille, tons des pavés, planche des petites choses, planche des néons.
- Tours (2 de plus) : béton, bitume.
- Rue détruite (4 de plus) : gravats, tôle ondulée, terre et boue, toile et sacs.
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

- **Changement de niveau, pas tenu.** Mesure refaite de trois côtés à 31 m et de deux à 76 m, caméra immobile, seul l'immeuble testé change. On garde le pire. Seuil : 0,1 % des points modifiés. Le chiffre de 0,19 % donné ici pour V1 venait d'un seul côté, le plus favorable, et ne comptait que les écarts de plus de 16 : il était trompeur.

| Immeuble | Distance | Pire côté | Plus de 8 sur 255 | Plus de 16 sur 255 |
|---|---|---|---|---|
| V1 | 31 m | ouest | 0,94 % | 0,64 % |
| V1 | 76 m | nord | 0,21 % | 0,13 % |
| N1 | 31 m | sud-ouest | 0,52 % | 0,31 % |
| N1 | 76 m | ouest | 0,13 % | 0,10 % |
| A1 | 31 m | sud-est | 0,87 % | 0,50 % |
| A1 | 76 m | nord | 0,18 % | 0,13 % |

  Ce sont des bords d'un point de large, les fleurs et les plantes. Le niveau moyen est presque plein (5 958 à 5 982 triangles sur 6 000) : aller plus bas demande une autre méthode, pas plus de réglages.
- **Le fondu dure 0,3 s, dans le temps** : il ne reste jamais figé si le tank s'arrête. On passe au niveau plus léger au-delà de 33 m et on revient en dessous de 29 m (79 et 72 m pour le niveau lointain). Pendant ces 0,3 s, les deux niveaux sont dessinés ensemble.
- three.js 0.188.0, la même version que le tank et la conduite. Les formules de lumière de la ville sont écrites dans `matiere.js` pour garder l'aspect accepté.
- Image par seconde et chaleur : pas encore essayés sur un vrai téléphone.

## Calculer la lumière de la ville sur une carte graphique

- **Fichiers à envoyer** : `lumiere.py`, `scene.npz` (110 Mo aujourd'hui) et `ciel_lumiere.hdr` (0,7 Mo). Rien d'autre.
- **Versions** : Python 3.13, `pip install bpy==5.3.1 numpy==2.6.0`. Carte NVIDIA avec OptiX.
- **Commande** : `python lumiere.py <dossier> 400 GPU`. Avec `lots=N1` pour un seul immeuble. Résultat : un fichier `lum_<immeuble>.npz` par immeuble, 1 à 4 Mo, écrit dès qu'il est fini.
- **Mémoire** : 1,3 Go mesurés sur le processeur avant le calcul des rayons. Pour la ville finie, estimation : 8 Go de mémoire vive et 4 Go sur la carte.
- **Temps, estimé** : la ville fait environ 300 fois les points de N1, donc environ 48 h sur 2 processeurs. Sur carte graphique, le temps n'est pas connu : calculer N1 d'abord, puis multiplier par 300. La recherche des points cachés reste sur le processeur, environ 1 h 15.
- **Pas encore possible pour la ville entière** : seuls V1, N1 et un bout de rue sont modelés. L'option carte graphique est écrite, **jamais essayée**.
