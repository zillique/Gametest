# Budget de la ville entière

Calculé le 29/12/2026 avec `python budget.py` sur les 70 immeubles du plan : 4 920 vues, tous les 4 m sur les deux trajets, 24 directions. **Mesuré** : V1 et son bout de rue. **Estimé** : tout le reste, en supposant que chaque immeuble tient les mêmes limites que V1.

## Ce que coûte V1

| | Avant | Maintenant |
|---|---|---|
| Triangles de près / dès 33 m / dès 79 m | 74 826 / pareil / pareil | 29 566 / 5 830 / 1 500 |
| Matières de rendu | 20 | 3, communes à toute la ville |
| Formes téléchargées | 1,11 Mo | 0,38 Mo |
| Mémoire de la lumière, V1 et rue | 6,1 Mo | 2,1 Mo |

Volets, tuiles, faîtières, géraniums et pains sont des exemplaires communs : dessinés une fois, posés partout avec leur taille, leur teinte et leur lumière.

## Ville entière, comparée aux seuils

| | Seuil | Prévu | Avis et solution |
|---|---|---|---|
| Triangles à l'écran, pire vue | 600 000 | 596 000 (vue courante 313 000) | Juste. Tient seulement avec la **liste des immeubles visibles**, calculée d'avance pour chaque endroit. Sans elle : 680 000. Si un immeuble dépasse, passer au niveau moyen dès 27 m : 537 000. |
| Appels de dessin | 150 | environ 190 si rien n'est fait | **Dépassé.** Réunir par rue les vitres et les versions lointaines, et mettre les exemplaires dans la version moyenne : environ 145. V1 et sa rue : 14, mesuré. |
| Matières | 24 | 3 de rendu, 16 photos et 4 planches | Tient. |
| Mémoire des images | 200 Mo | 201 Mo | **Dépassé d'un rien.** Lumière en demi-taille au-delà de 80 m : environ 160 Mo. |
| Monde entier | 300 Mo | environ 200 Mo | Tient. |
| Carrefour et boucle (FICHE-PILOTE) | 90 Mo | environ 200 Mo | **Dépassé.** Reflets des flaques en 512 (0,24 Mo au lieu de 0,87) : 150 Mo. Il reste à choisir : accepter 150 Mo, téléchargés en roulant, ou garder en 512 les reliefs peu visibles : environ 135 Mo. |
| Fichier le plus lourd | 20 Mo | 1,4 Mo | Tient. |
| Premier affichage | 15 Mo | environ 13 Mo | Tient, avec le plan plus bas. V1 et sa rue seuls : 9,9 Mo, mesuré. |

Détail des triangles de la pire vue : immeubles 367 500, objets de rue 42 000, sol 40 000, fanions et câbles 25 000, lointain 2 000, tanks 75 000, leur ombre 30 000, leur reflet 15 000.

Détail de la mémoire : photos 50, lumière 86, reflets des 8 flaques proches 11, reflets des vitres 6, deux tanks 40, ciel et divers 8.

**Lumière.** Les façades de la ville font 148 fois celles de V1, surtout à cause des tours. Au même détail partout, la lumière seule prendrait 146 Mo. Prévu : même détail en vieille ville et rue détruite, moitié moins de points pour les néons, quatre fois moins pour les tours.

## Matières prévues

Trois matières de rendu pour toute la ville : **ville** (tout ce qui est plein), **feuilles** (feuillages, fleurs, toiles), **verre**. Les photos sont rangées dans un seul tableau, chargées par quartier.

- Déjà faites (8) : enduit, bois, bois peint, tuiles, pierre, brique, pavés, dalles.
- Tours (2 de plus) : béton, bitume.
- Néons (2 de plus) : métal peint et rouillé, carrelage.
- Rue détruite (4 de plus) : gravats, tôle ondulée, terre et boue, toile et sacs.
- Une planche de petites choses découpées par quartier (4).
- Sans photo : fer, fonte, zinc, laiton, verre, intérieurs.

## Calculé d'avance et téléchargé depuis Gametest

Lumière du soleil et du ciel, rebonds, ombres du décor, lumière des néons, saleté et mousse, relief des matières (images), reflets du décor dans les flaques et dans les vitres, liste des immeubles visibles, trois niveaux de détail.

**Flaques** : une photo ronde du décor prise au ras de chaque flaque, avec la distance de chaque chose, remet le reflet à sa place. **Aucun miroir en direct.** S'il en fallait un, il redessinerait le décor : jusqu'à 370 000 triangles et une centaine de dessins de plus, donc hors budget.

## Ce qui reste calculé en direct

1. Les tanks : caisse, chenilles, roues, tourelle, canon.
2. L'ombre des tanks et des objets mobiles sur le décor.
3. Le reflet des tanks dans la flaque la plus proche (à faire).
4. Obus, fumée, feu, débris, objets que l'on casse.
5. La caméra, les chocs, l'ennemi.
6. Les éclats du soleil sur les matières et le mélange des reflets selon l'angle de vue.
7. Le choix du niveau de détail et le fondu entre deux niveaux.
8. Le halo et les couleurs finales de l'image.

La page d'essai recalcule encore en direct les ombres de la maquette, une seule fois au chargement. Cela disparaît quand tout le décor est fini.

## Téléchargement par morceaux

| Ordre | Quoi | Mo |
|---|---|---|
| 1. Avant de jouer | Page et outils 0,8 ; ciel 0,5 ; tank en images légères 2 ; photos en 512 : 4,2 ; immeubles vus de la place, version lointaine : 1 ; ceux de la place, version moyenne : 0,7 ; lumière en demi-taille : 3 ; flaques de la place : 0,8 | 13 |
| 2. Dès que l'on joue | La place en version fine, sa lumière entière, tank entier | 15 |
| 3. En roulant | La rue vers laquelle on roule d'abord, puis les trois autres, puis la ceinture : lumière, versions fines, flaques | 20 à 35 par rue |
| 4. À la fin | Photos en 1024, une par une, en fondu | 25 |

Rien n'est affiché avant d'être prêt : la version légère reste en place, puis la fine arrive en fondu. Rien n'est déchargé en route, sauf les reflets des flaques lointaines.

## À surveiller

- Changement de niveau, caméra immobile, points modifiés de plus de 16 sur 255 : 0,24 % à 31 m et 0,10 % à 76 m. Le seuil est 0,1 % : **pas tenu à 31 m** entre avant et après. Ce sont des bords d'un point de large, étalés par un fondu de 4 m. Prochain gain possible : les tuiles et les bords des colombages.
- Image par seconde et chaleur : pas encore essayés sur un vrai téléphone.
