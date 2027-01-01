# Fiche de la ville entière

**But** : finir les 66 immeubles qui restent, les sols, les objets de rue, la place et la ceinture, avec le rendu accepté sur V1, N1, A1 et R1. Rien n'est créé avant la relecture de cette fiche par un agent neuf.

**Demande du commanditaire** : « des rues très variées », « en building, en couleurs etc ». Deux voisins ne doivent jamais sembler être le même immeuble repeint.

## Règles pour tous

- **Formes** : places, tailles, étages et couleurs viennent de `maquette/plan.json`, déjà accepté. Les tableaux plus bas les recopient : en cas de doute, le plan gagne.
- **Modèle** veut dire : mêmes outils, mêmes photos de matières, même façon de fabriquer que V1, N1, A1 ou R1. Jamais une copie de la façade.
- **Trois différences au moins** avec chaque voisin **et avec l'immeuble d'en face**, visibles depuis la rue sans lire l'enseigne, dont une de **forme** (toit, saillies ou percements). La couleur ne compte pas.
- **Essai à l'aveugle avant chaque calcul sur la carte** : une image de chaque côté de la rue, textes effacés, puis la même en gris, et chaque immeuble montré à côté de celui d'en face. Un agent neuf doit dire quels immeubles se ressemblent. Un seul couple trouvé : on corrige avant la carte. L'essai est refait sur le rendu fini, lumière comprise.
- **Limites par immeuble**, triangles : de près 24 000 (vieille ville et zone détruite), 20 000 (néons), 16 000 (tours) ; puis 6 000 et 1 500. Ce n'est pas une baisse de détail : les faces qu'aucune chaussée ne voit à moins de 33 m ne sont pas fabriquées de près (`etape2/faces.py` les trouve). Les quatre modèles gardent leurs chiffres ; points de lumière en moyenne, après réduction : tour 280 000, néons 220 000, vieille ville 180 000, zone détruite 200 000 ; aucune erreur dans la page.
- **Distance** : le changement de détail se juge au bord de l'immeuble, jamais au milieu, avec une marge par quartier (`etape2/limites.py`) : vieille ville +5 m, zone détruite 0, néons -4 m, tours -5 m. Un immeuble qui dépasse 1,11 % reçoit sa propre marge. Trouvé ainsi : R1, vu depuis la rue sud, saute à 1,123 %. Avec 2 m de marge en plus, la rue sud passe à 0,843 % au pire. Pas encore appliqué, car R1 est un modèle accepté.
- **Lumière** : tout ce qui est fixe est calculé d'avance et téléchargé. En jeu, on ne calcule que ce qui bouge.

## Formes solides : ce que la conduite connaît

La conduite et la caméra utilisent les rectangles du plan et la liste `conduite/saillies.json`, tirée de la maquette. Cette liste est arrondie à 25 cm : elle ne sert pas de référence. On compare à la vraie géométrie de la maquette, celle qu'écrit `maquette/exporte.cjs`.

Le plan donne places et tailles ; `immeubles.js` (fonction `vieille`) donne avancées, tourelle et lucarnes. Les 8 et 20 cm se comptent depuis le mur de la maquette, avancée comprise.

| Partie | Écart permis avec la maquette |
|---|---|
| Murs, piliers et coins, au sol | 2 cm |
| Relief ajouté sur un mur, entre 0,40 et 1,60 m du sol (la caisse du tank s'y arrête) | 8 cm au plus devant le mur |
| Relief ajouté sur un mur, du reste jusqu'à 15 m | 20 cm au plus devant le mur |
| Balcons, capsules, auvents, escaliers, enseignes, tourelles | à leur place dans la maquette, 10 cm au plus |
| Toits, et tout ce qui est au-dessus de 15 m | 30 cm |
| Objet de plus de 20 cm absent du plan | dans `obstacles_rue.json`, à 1 m au moins du passage du tank |

Contrôle par programme avant chaque calcul : `etape2/formes.mjs` puis `etape2/formes.py`, 0 faute ; puis `conduite/controles.mjs` relancé, sans faute. Si une forme doit vraiment sortir (poulie de V6 et de M4), on l'écrit dans `EXCEPTIONS` de `formes.py`, on refait la liste avec `conduite/saillies.mjs`, on relance encore `conduite/controles.mjs`, et l'agent de la conduite est prévenu.

Les quatre modèles ont été acceptés avant ce contrôle et ne le passent pas : V1 22 fautes (12 sous 4 m de haut), N1 50 (7), A1 4 (0), R1 30 (13). Ce sont surtout des climatiseurs placés autrement, des appuis de fenêtre, des tuyaux et des bords de toit. Ils restent tels quels ; les nouveaux immeubles doivent être à 0.

## Même famille dans la maquette : ce qui les sépare

| Famille | Immeubles |
|---|---|
| Pignon en cloche | V8, seul de la ville |
| Pignon à gradins | V2 brique, M1 damier, Y10 bandes de brique et de pierre |
| Colombages, pignon sur rue | V1 croix, V6 droits et serrés, Y9 courbes, Z4 bardage et briques en épi, M2 en éventail, M6 courtes croix et vigne |
| Colombages, toit parallèle à la rue | V3 losanges, V7 cadran, Z1 bas de pierre, Z5 pierre apparente, M4 presque nu, M7 four et poutres larges |
| Tourelle | V4 enduite, Z3 pans de bois, M5 pierre et lierre |
| Arcades | V5 pierre, Y8 bois, Z2 brique, M3 basses, M8 murées |
| Capsules | N2 rondes, N9 carrées, Y1 motel, Y6 en amande |
| Balcons | N3 encombrés, N6 vitrés, N10 filants, X8 tôle perforée, Y3 bois |
| Escalier de secours | N5 nu, N8 en cage, Y2 derrière une grille, Y7 au-dessus d'une halle |
| Pagode | N4 toit vert et claustras, N11 galeries de bois, Y4 porte ronde |
| Lattes | N7 verticales, X9 horizontales |
| Tours | A1 et X3 : acier et verre, terre cuite. A3 et X6 : quatre boîtes, deux boîtes de bois. A4 et X7 : lames verticales, horizontales. A5 et X4 : losanges, tubes en X |
| Ruines | R1, M10 et W2 : tailleur, cage d'escalier, cuisines. R3, W4 et M9 : cinéma, pharmacie, école. R5 et M11 : étais, colonnes. R6, W1 et M12 : papiers, garage, publicité |

**Même famille face à face** : vérifié sur toute la ville avec le plan, quatre couples seulement. Aucun voisin direct n'a le même modèle, sauf X1 et X2.

| Couple | Ce qui les sépare, couleur non comptée |
|---|---|
| V3 et V7 | losanges contre croix sous les fenêtres et poteaux droits ; lucarnes simples contre fronton arrondi et œil-de-bœuf ; grand cadran ; devanture large contre étroite |
| Z3 et M5 | tourelle à pans de bois contre pierre et lierre ; galerie ouverte au premier étage de M5 ; porte en ogive |
| M3 et Y8 | arcs bas contre arcs de bois ; un étage contre deux ; écailles contre grenier à claire-voie |
| M6 et Z4 | courtes croix et vigne contre pignon bardé ; consoles sculptées ; soupiraux contre porte de grange |
| X1 et X2 (voisins) | nu contre échafaudage complet ; 5 étages contre 7 ; monte-charge et filets contre parpaings et bâches |

## 1. Avenue des tours

Modèle A1. Matières en plus : béton, bitume.

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **A2** | A1 | -16,85 ; -27,1 | 11,7 × 11,7, 22 | blanc, bleu, orange | Seule tour **ronde** de l'avenue ; anneaux blancs épais à chaque étage, un sur cinq orange ; écran courbe au 3e ; disque et aiguille blanche en haut ; hall à colonnes rondes | panneau de verre courbe, anneau, porte à tambour, disque de toit |
| **A3** | A1 | -17 ; -39,05 | 11,8 × 12, 16 | blanc, orange, orange | Quatre **boîtes décalées** de côté et en retrait ; terrasses plantées visibles d'en bas ; un ton de verre par boîte ; montants en laiton ; jardinières au pied | dalle de terrasse avec garde-corps, plantes de terrasse, montant en laiton |
| **A4** Galerie Azur | A1 | 16,3 ; -15,25 | 10,5 × 10,6, 19 | bleu, jaune, jaune clair | **lames dorées** verticales qui sortent de 32 cm, verre bleu nuit ; vitrine de galerie sur 2 niveaux avec tableaux ; bandeau lumineux ; pas de retrait avant le 17e | lame dorée, vitrine double hauteur, tableaux (planche) |
| **A5** Médiathèque | A1 | 17 ; -26,65 | 11,7 × 12, 12 | blanc, blanc, rouge | **treillis blanc en losanges** posé devant le verre ; jardin et arbres sur le toit ; rayonnages de livres visibles au rez-de-chaussée ; stores rouges ; seule façade blanche du côté est | barre de treillis et son nœud, rayonnage, arbre de toit |
| **A6** Tour Hélia | A1 | 17,1 ; -38,9 | 12,2 × 12,2, 24 | bleu, bleu clair, jaune | Sommet coupé en **biseau** de 12 m ; verre bleu en grands carreaux de 2 étages sans montant saillant ; angle vitré ; auvent de verre suspendu à des câbles ; la plus haute | toit de verre incliné, joint creux, auvent suspendu |

Ceinture nord, même quartier :

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **X3** | A1 | -25,6 ; -63 | 10,8 × 10, 9 | rouge, crème, jaune | **terre cuite** et piliers pleins, fenêtres dans des murs et non un mur de verre ; couronne en escalier ; grande horloge ; entrée en marbre | pilier de terre cuite, fenêtre haute, horloge |
| **X4** | A1 | -14,6 ; -63 | 10,8 × 10, 6 | blanc, blanc, rouge | Treillis en **tubes fins en X**, 6 étages ; plantes grimpantes dans les mailles ; atelier de vélos au pied ; stores rouges | tube, plante grimpante, vélo |
| **X5** | à part : la gare | 1 ; -63,5 | 20 × 11, 0 | bleu, crème, orange | **voûte de verre** basse sur 20 m, seule construction sans étage ; quais visibles ; horloge ; mosaïque ; tram garé | arc de voûte, verre cintré, quai, mosaïque |
| **X6** | A1 | 16,8 ; -63,3 | 11,2 × 10,6, 11 | blanc, orange, orange | **deux boîtes** seulement, la haute décalée et en retrait ; loggias orange creusées dans la façade ; bois clair ; potager sur la terrasse | loggia de couleur, lame de bois |
| **X7** | A1 | 28,3 ; -63,3 | 11,4 × 10,6, 14 | bleu, blanc, jaune clair | **brise-soleil horizontaux** argentés (A4 a des lames verticales) ; verre bleu clair ; agence de voyage ; retrait au 12e ; mât d'antenne | brise-soleil, mât |

## 2. Rue des néons

Modèle N1. Matières en plus : aucune photo, une planche de petites choses. Seul quartier, avec les immeubles de la place, qui garde l'image de lumière des néons. Balcons et capsules avancent de 95 et 75 cm dans la maquette : ne pas aller plus loin.

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **N2** Orbito, Capsule 24h | N1 | 24,4 ; -10,5 | 5,4 × 10, 6 | turquoise, turquoise clair, rose | **capsules** en saillie à hublots ronds, 2 par étage ; citerne rose sur le toit ; rez-de-chaussée de casiers automatiques ; murs de plaques turquoise boulonnées | capsule (coque, hublot, joint), citerne, casiers |
| **N3** Karaoké, Bar Ouki | N1 | 30,3 ; -10,5 | 6,2 × 10, 5 | rose, rose clair, turquoise | **balcons** encombrés, tous garnis autrement (linge, plantes, cageots, vélo) ; garde-corps à barreaux roses ou pleins ; cabane sur le toit ; porte de karaoké capitonnée ; tuyaux en façade | balcon en 3 garde-corps, linge, cabane de toit, porte capitonnée |
| **N4** Le Dragon d’Or, Théâtre | N1 | 36,1 ; -10,5 | 5,2 × 10, 4 | rouge, orange, orange | Toit de **pagode** vert à coins relevés, un auvent par étage ; colonnes rouges ; fenêtres à claustra ; dragon doré en relief ; lanternes | toit courbe à tuiles rondes, claustra, colonne, lanterne, dragon |
| **N5** Hôtel Zélo, Pixou Jeux, Disques | N1 | 41,9 ; -10,5 | 6,2 × 10, 7 | bleu violet, rose clair, jaune | **escalier de secours** en zigzag sur toute la façade ; citerne jaune ; vitrine de jeux vidéo ; brique peinte en bleu ; enseigne d'hôtel verticale haute d'un peu plus de 3 étages (10 m) | volée et palier de fer, vitrine de jeux, enseigne verticale |
| **N6** Ramo, Club Violine | N1 | 13,1 ; 10,5 | 6,2 × 10, 6 | turquoise foncé, orange, rose | Balcons **fermés de vitrages** dépareillés et de rideaux (pas de barreaux) ; comptoir de rue ouvert avec tabourets et vapeur ; façade d'angle sur la place ; climatiseurs alignés ; conduit de cuisine en inox | loggia vitrée, comptoir ouvert, tabouret, conduit |
| **N7** Takumo, Arcade | N1 | 19 ; 10,5 | 5,4 × 10, 8 | violet foncé, violet clair, violet clair | **lattes lumineuses** verticales du sol au toit, aucun balcon ; façade lisse noire et violette ; entrée d'arcade en tunnel de lumière ; la plus haute de la rue ; toit plat à antennes | latte lumineuse, entrée en tunnel, borne de jeu |
| **N8** Soupe Soupe, Nuit 7 | N1 | 25,1 ; 10,5 | 6,6 × 10, 5 | rose, jaune clair, turquoise | Escalier de secours **crème enfermé dans une cage de grillage** (celui de N5 est nu et rose) ; carreaux roses ; deux petites échoppes de soupe à rideaux de toile ; fenêtres rondes ; cabane en bois sur le toit | cage de grillage, rideau de toile, fenêtre ronde |
| **N9** Modulo, Vidéo Club | N1 | 31,1 ; 10,5 | 5,2 × 10, 7 | orange, crème, bleu | Capsules **carrées à coins ronds**, éteintes et allumées en damier ; tôle orange nervurée ; vidéo-club à affiches ; grande horloge ; vieux téléviseur géant sur le toit (à la place de la citerne, trop proche de N2 ; juge à l’aveugle, 01/01/2027) | capsule carrée, horloge |
| **N10** Billard, Glaces | N1 | 36,6 ; 10,5 | 5,6 × 10, 6 | bleu violet, bleu clair, rose | Fenêtres et balcons pleins de tailles inégales, décalés d'un étage à l'autre ; salle de billard visible au premier étage, grosses boules et boule 8 en façade ; store rose uni (avant : balcons filants, trop proches de N3 ; juge à l'aveugle, 01/01/2027) ; vitrine de glacier arrondie ; parabole ; pas de cabane | boules de billard, fenêtres en avancée, vitrine arrondie, parabole |
| **N11** Palais Jade, Épices | N1 | 42,25 ; 10,5 | 5,5 × 10, 7 | turquoise, jaune, orange | Auvents **rouge sombre** sur des galeries de bois à balustres (N4 a des claustras et un toit vert) ; épices en pyramides dans la vitrine ; lampions en rangées ; mur vert à médaillons dorés | galerie de bois, pyramide d'épices, médaillon |

Ceinture nord et est, même quartier :

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **X8** Gare Nord 9 | N1 | 39,7 ; -63 | 11 × 10, 6 | bleu, orange, turquoise | Garde-corps en **tôle perforée orange**, un balcon sur deux fermé de vitres ; carrelage bleu nuit ; hall de gare routière ; horaires lumineux | tôle perforée (planche), panneau d'horaires |
| **X9** Électra | N1 | 51,7 ; -63 | 12,6 × 10, 8 | violet foncé, rose clair, rose clair | Lattes **horizontales** en vagues (N7 est verticale) ; grande figure de néon ; façade aveugle violette ; quais de livraison | latte courbe, figure de néon |
| **Y1** Motel Omo | N1 | 63 ; -51,6 | 12,4 × 10, 6 | rouge, crème, turquoise | Motel : capsules en rangées régulières, **portes numérotées** entre elles ; auvent d'entrée éclairé ; machine à glaçons ; rouge brique | porte numérotée, auvent d'entrée |
| **Y2** Studio 88 | N1 | 63 ; -39,3 | 11,8 × 10, 8 | bleu, orange, rose | Escalier de secours **derrière une grille ajourée** ; grandes verrières d'usine ; bleu canard ; studio photo ; projecteurs | grille ajourée, verrière d'usine, projecteur |
| **Y3** Bains | N1 | 63 ; -23 | 9,2 × 10, 5 | rose, turquoise clair, jaune | Établissement de bains : **cheminée de brique**, mosaïque de vagues, balcons couverts de bois ; rideaux d'entrée bleus ; vapeur | cheminée, mosaïque (planche), auvent de bois |
| **Y4** Jardin Rouge | N1 | 63 ; -13,8 | 8,8 × 10, 4 | vert, orange, orange | Façade verte percée d'une **porte ronde** ; auvents de bois clair, claustras en bambou ; plantes grimpantes ; seulement 4 étages | porte ronde, claustra de bambou |
| **Y6** Planète | N1 | 63 ; 13,8 | 8,8 × 10, 5 | bleu violet, crème, turquoise | Capsules à **hublots verts en amande** ; bandes lumineuses verticales entre elles ; citerne peinte en planète à anneau ; bleu violet | hublot en amande, bande lumineuse, planète |
| **Y7** Marché | N1 | 63 ; 22,6 | 8,4 × 10, 3 | rouge, crème, turquoise | Basse, 3 étages ; rez-de-chaussée ouvert en **halle de marché** ; escalier de secours crème ; toile rayée ; caisses et balances à l'intérieur | halle ouverte, caisse, balance |

## 3. Vieille ville

Modèle V1. Matières en plus : aucune photo, une planche de petites choses. V1, V3, V4, V6 et V7 : chaque étage avance de 16 cm de plus que celui du dessous, côté rue. V2, V5 et V8 : murs droits. Toutes les maisons ont une cheminée ; toutes celles dont le toit est parallèle à la rue ont 2 lucarnes.

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **V2** Au Coq Vert | V1 | 9,85 ; 27,15 | 6,9 × 8,5, 3 | rouge, crème, turquoise | **pignon à gradins** en brique, sans colombages ; coq de fer ; fenêtres à petits carreaux et arcs de brique ; ancres de fer en façade ; auberge à deux portes | pignon à gradins, arc de brique, ancre, coq |
| **V3** Fleurs | V1 | 10,85 ; 34,1 | 6,8 × 8,5, 2 | vert, vert olive foncé, rouge | Toit **parallèle à la rue** avec 2 lucarnes ; colombages en losanges, enduit vert sauge ; devanture de fleuriste en bois peint, fleurs derrière la vitre et aux fenêtres | lucarne, losange, devanture de bois |
| **V4** Livres | V1 | 12,25 ; 41,3 | 7,4 × 8,5, 3 | ocre clair, rouge, bleu | **tourelle** d'angle à toit pointu bleu ; enduit crème à pierres d'angle ; fenêtres hautes à meneaux ; librairie à vitrine à petits carreaux ; bas de mur en pierre | tourelle, pierre d'angle, meneau, vitrine à petits carreaux |
| **V5** Café du Puits | V1 | -9,25 ; 21,4 | 6,8 × 8,5, 2 | orange, turquoise, crème | **arcades** de pierre au rez-de-chaussée ; toit à croupe ; volets verts à lames ; tables de café derrière les arcs ; fer forgé plat aux fenêtres ; aucun colombage | arcade et pilier, volet à lames, garde-corps plat |
| **V6** Potier | V1 | -8,45 ; 28,05 | 6,3 × 8,5, 3 | crème, rouge, rouge | Colombages **droits et serrés**, rouge foncé sur blanc, deux travées seulement ; pignon très pointu à bardeaux de bois ; poulie de grenier ; pots en terre et four de potier | poutraison serrée, bardeau, poulie, pots |
| **V7** Horloger | V1 | -7,45 ; 34,8 | 7 × 8,5, 2 | corail, brun foncé, jaune | Toit parallèle à la rue, **grand cadran d'horloge** à la place de la fenêtre du milieu ; lucarnes à fronton arrondi et œil-de-bœuf ; croix de Saint-André noires seulement sous les fenêtres, poteaux droits ailleurs ; devanture étroite à montres (V3, en face, est à losanges) | cadran, croix de Saint-André, lucarne à fronton arrondi, œil-de-bœuf, devanture étroite |
| **V8** Luthier | V1 | -6,05 ; 41,7 | 6,6 × 8,5, 3 | jaune, crème, vert | Pignon **en cloche**, courbe et bordé de blanc (V2 est à gradins), à moins de 30 cm du volume de la maquette ; enduit jaune à bandeaux blancs ; **étages tous différents** : une grande baie cintrée d'atelier, puis deux fenêtres larges et un violon dans une niche, puis cinq petits arcs à colonnettes ; porte à droite, une seule vitrine ; glycine sur le mur nu | pignon courbe, baie d'atelier, niche, colonnette, glycine |

Ceinture est, sud et intérieur :

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **Y8** Épicerie | V1 | 63 ; 31,6 | 9,2 × 10, 2 | jaune, rouge, crème | Arcades **en bois** au lieu de pierre ; épicerie à sacs et tonneaux derrière les arcs ; enduit ocre lisse ; grenier à claire-voie | arc de bois, tonneau, claire-voie |
| **Y9** Toiles | V1 | 63 ; 40,8 | 8,8 × 10, 2 | vert, brun foncé, rouge | Pignon à **colombages courbes** vert d'eau ; toiles pliées en vitrine ; grande porte cochère ; pas de fleurs | poutre courbe, porte cochère, toile |
| **Y10** | V1 | 63 ; 51,6 | 12,4 × 10, 2 | rouge, crème, turquoise | La plus large, 4 travées ; gradins à **bandes de brique et de pierre** ; porche au milieu ; blason | bande de pierre, blason, porche |
| **Z1** | V1 | 51,8 ; 63 | 12,4 × 10, 1 | jaune clair, brun foncé, vert | Longue et **basse**, un seul étage sous un grand toit ; colombages seulement en haut ; bas en pierre ; portes d'écurie | avant-toit sur consoles, porte d'écurie |
| **Z2** Olives | V1 | 40,4 ; 63 | 10 × 10, 2 | corail, turquoise, crème | Arcades **en brique**, 2 étages, corail ; pressoir et jarres d'olives derrière les arcs ; galerie creusée en haut | arc de brique, galerie, jarre, pressoir |
| **Z3** Tissus | V1 | 30,2 ; 63 | 10 × 10, 2 | jaune, rouge foncé, bleu | Tourelle **à pans de bois** (celle de V4 est enduite) ; rouleaux de tissu en vitrine ; enseigne en ciseaux ; volets bleus | tourelle à pans de bois, rouleau de tissu |
| **Z4** | V1 | 20,2 ; 63 | 9,6 × 10, 2 | vert, rouge, rouge | Pignon **bardé de planches** ; briques en épi entre les poutres ; grange à deux battants, foin derrière | planche de pignon, brique en épi, grange |
| **Z5** | V1 | -3,4 ; 63 | 10 × 10, 1 | ocre clair, brun foncé, turquoise | Au pied du clocher : **pierre apparente**, un étage, mousse sur le toit ; cierges en vitrine ; petites fenêtres profondes | pierre apparente, fenêtre profonde |
| **M1** | V1 | 40,3 ; 18,75 | 6,1 × 9, 2 | orange, crème, vert | Gradins étroits **peints en damier** ; 3 fenêtres superposées à linteau blanc ; atelier de cordonnier | damier, linteau |
| **M2** Fromages | V1 | 40,3 ; 25,4 | 6,8 × 9, 2 | jaune, rouge foncé, turquoise | Colombages **en éventail** sur jaune paille ; fromagerie à meules ; frise sculptée sous le pignon | éventail, frise, meule |
| **M3** Thés | V1 | 40,3 ; 32,5 | 7 × 9, 1 | rouge, crème, jaune clair | Arcades **basses, plus larges que hautes**, un étage ; tuiles plates en écailles au-dessus des arcs, enduit rouge ; boîtes à thé derrière les arcs | arc bas, écaille |
| **M4** | V1 | 40,3 ; 40,5 | 8,6 × 9, 2 | crème, rouge, bleu | **lucarnes à foin** avec poulie ; colombages rouges seulement aux angles ; volets bleus à cœur ; mur blanc presque nu | lucarne à foin, volet à cœur |
| **M5** | V1 | 30,8 ; 40,3 | 9,6 × 9, 2 | jaune, rouge foncé, vert | Tourelle habillée de **pierre et de lierre** ; **galerie ouverte** au premier étage (Z3, en face, a un mur plein) ; murs jaunes à fresque ; porte en ogive | tourelle de pierre, galerie, fresque (planche), ogive |
| **M6** | V1 | 21,25 ; 40,3 | 9,1 × 9, 2 | ocre, brun foncé, bleu | Poutres **courtes en croix**, consoles sculptées sous chaque étage ; abricot ; cave à soupiraux ; vigne sur toute la façade | console sculptée, soupirail, vigne |
| **M7** Pain | V1 | -15,85 ; 40,3 | 7,9 × 9, 2 | vert olive, brun foncé, rouge | Boulanger : **grosse cheminée** et four rouge visible par la porte ; toit parallèle à la rue ; enduit olive fissuré ; poutres larges et rares | cheminée large, four |
| **M8** | V1 | -24,2 ; 40,3 | 8,4 × 9, 1 | ocre, brun, jaune clair | Arcades **à moitié murées** ; impacts et enduit tombé ; toit troué ; plus de volets : c'est la première maison de la zone détruite | arc muré, toit troué (pièces de R1) |

## 4. Rue détruite

Modèle R1. Matières en plus : tôle ondulée, toile et sacs. Le nombre d'étages restants par travée est dans `profil` du plan : le garder.

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **R2** | R1 | -33,05 ; -11,5 | 7,9 × 9, 5 | jaune clair, rouge, bleu | **ossature de béton nue**, planchers en l'air sur 5 étages, presque sans murs ; fers tordus ; meubles au bord du vide ; bâche orange ; poteau cassé qui pend | poteau et poutre de béton, fers, bâche (matière toile) |
| **R3** Cinéma | R1 | -41,05 ; -11,5 | 7,9 × 9, 3 | turquoise, crème, rouge | **coin arraché** en escalier ; fronton et marquise de cinéma ; toit mansardé crevé ; rangées de fauteuils rouges visibles ; écran déchiré ; bleu gris | marquise, fauteuil, mansarde, écran |
| **R4** Primeurs | R1 | -19,8 ; 11,75 | 9,6 × 9,5, 1 | jaune, turquoise, rouge | **basse**, un seul étage, longue vitrine éclatée ; store rayé en lambeaux ; cageots de légumes ; plafond effondré en pente ; carrelage au mur | store déchiré, cageot, vitrine éclatée |
| **R5** | R1 | -29,75 ; 11,75 | 10,1 × 9,5, 3 | corail, crème, bleu | **façade seule**, sans rien derrière : le ciel dans les fenêtres ; étais de bois ; rayons de soleil par les trous ; balcon qui pend ; 4 travées | étai, encadrement moulé, balcon pendu |
| **R6** | R1 | -39,95 ; 11,75 | 10,1 × 9,5, 4 | vert olive, crème, orange | **mur mitoyen** debout avec la trace des étages disparus : papiers, cheminées, escalier fantôme ; baignoire suspendue ; les travées montent vers l'ouest | trace d'escalier, conduit de cheminée, baignoire |

Ceinture nord, ouest et intérieur, avec les trois immeubles en chantier. Le chantier est un modèle à part : poteaux, dalles et garde-corps en pièces répétées, une seule fabrique pour les trois.

| | Modèle | x ; z | Taille, étages | Mur, menuiserie, accent | Ce qui le rend différent, vu de la rue | Pièces nouvelles |
|---|---|---|---|---|---|---|
| **X1** | chantier | -51,8 ; -63,5 | 12,4 × 11, 5 | ocre, orange, orange | Béton brut, 5 étages ; coffrages orange ; monte-charge contre la façade ; **filets verts** sur un côté | poteau, dalle, coffrage, filet, garde-corps |
| **X2** | chantier | -38,3 ; -63,5 | 14,2 × 11, 7 | jaune clair, turquoise, turquoise | 7 étages ; **échafaudage** complet turquoise ; murs à moitié montés en parpaings ; bâches qui pendent (X1, son voisin, est nu) | échafaudage, parpaing, bâche |
| **M9** | R1 | -32,6 ; 40,3 | 8 × 9, 2 | ocre, crème, turquoise | Coin tombé **vers la gauche** (profil 1, 2, 3) ; ancienne école : tableau noir, bancs ; ocre | pupitre, tableau noir |
| **M10** | R1 | -40,8 ; 40,5 | 8 × 8,6, 3 | ocre, crème, orange | Coupe à 4 niveaux : **cage d'escalier** au centre, portes sur le vide ; vieux rose sale ; lits de fer | escalier tournant, porte, lit de fer |
| **M11** | R1 | -40,3 ; 31 | 9,6 × 9, 2 | jaune, crème, bleu | Façade seule **à colonnes plates et fronton** (ancienne poste) ; vide derrière ; trous d'obus ronds | colonne plate, fronton |
| **M12** | R1 | -40,3 ; 21,5 | 9 × 9, 3 | vert olive, crème, orange | Mur mitoyen **à grande publicité peinte** effacée ; tuyaux de fonte ; pas de papiers aux 2 premiers niveaux | publicité (planche), descente de fonte |
| **W1** | R1 | -62,75 ; 50,9 | 11,4 × 9,5, 3 | ocre, crème, orange | Mur mitoyen bas ; **atelier de garage** : pont, pneus ; tôle ondulée arrachée | tôle ondulée, pneus, pont |
| **W2** | R1 | -62,75 ; 38 | 14 × 9,5, 2 | vert, crème, orange | La plus longue des ruines, 4 travées en gradins ; **cuisines** à carreaux de couleur, éviers, réfrigérateurs ; murs vert pâle | cuisine, réfrigérateur, évier |
| **W4** | R1 | -62,75 ; -36,9 | 11 × 9,5, 2 | ocre, crème, turquoise | Coin tombé, 2 niveaux ; **pharmacie** : croix éteinte à plat sur le mur, tiroirs ; morceau de dalle plié | croix, meuble à tiroirs, dalle pliée |
| **W5** | chantier | -63,5 ; -50,2 | 15,2 × 11, 4 | jaune clair, jaune, jaune | 4 étages, le plus large ; **banches jaunes** ; fers en attente ; plancher haut à moitié coulé | banche, fers en attente |

## Cas à part

| Quoi | Où | Comment |
|---|---|---|
| Tour radar | 1 ; -88, 74 m | Vue de loin seulement : 1 500 triangles, une version |
| Clocher et nef | 7,8 ; 61,4, 21 m et flèche de 15 m | Fabriqué comme V1 : pierre, horloge, abat-son, ardoise. Repère de la rue sud |
| Anneau de néon et son immeuble | 57,6 ; 0, rayon 7 m, immeuble de 27 m | Fabriqué comme N1. Le tube est en relief, l'immeuble aveugle à grands panneaux |
| Portique | 46,4 ; 0 | Pièce de N1, passage libre gardé |
| Viaduc | x -63,4, z -30,7 à 29,7, 13 m | Pierre et brique cassée ; la brèche reste où elle est |
| Pont routier | z -30,5, x 24 à 110, 6,6 m | Béton et bitume ; piles à x 43,2 et 59,6 |
| Rempart et 3 tours | z 58, x -58 à -8,6, 5 m | Pierre de V1 ; chaque tour a son toit : pointu, crénelé, éventré |
| Chantier et grue | x -44,4 à -23,4, z -44,6 à -30,4, grue de 36 m | Pièces de X1, X2 et W5. Grue en poutres simples, 3 000 triangles |
| 5 cœurs d'îlot (C2 à C5, C8) | derrière les rues | 1 500 triangles chacun ; on n'en voit que le haut |
| 29 lointains | hors du parcours | 800 triangles chacun, une seule image commune |

## Sols, place et objets

| Quoi | Nombre | Comment |
|---|---|---|
| Place | 20 × 20 m | Pavés déjà faits, dessin de couleurs du plan ; statue de 6,6 m, fontaine |
| Rues sud et ouest | 2 | Sol déjà fait |
| Rues nord et est | 2 | Nord : bitume rapiécé, rail, lignes peintes. Est : dalles et bitume mouillé |
| Ceinture | 47,4 à 55,6 m du centre | Un sol par quartier traversé, raccord sous une bordure ou des débris |
| Trottoirs, flaques, cratères, gravats | 40, 37, 5, 14 | Outils de la rue des ruines ; 75 petites images de reflet en tout |
| Véhicules | 15, dont taxis, berlines, camionnettes, petites voitures | 4 modèles, 9 000 triangles de près ; couleurs, portes et casse différentes |
| Arbres | 17 : ginkgo, platane, olivier, brûlé | 2 formes par espèce, tournées |
| Lampadaires | 24 : 11 modernes, 9 lanternes, 4 cassés | 3 modèles |
| Petits objets | 5 scooters, 5 distributeurs, 24 étals, 12 toiles, 13 clôtures, 9 barrages, 3 feux, 3 bancs, 3 terrasses, 3 murs de sacs, 2 abribus | Un modèle par type, 2 pour les étals ; étals garnis autrement |
| Fils, linge, fanions | 5, 4, 5 | Fixes, donc avec leur lumière calculée |

## Chiffres de la ville

Façades du plan multipliées par les coûts mesurés sur les quatre immeubles finis. Détail dans `etape2/BUDGET.md`, qui donne 170 Mo à télécharger sans l'image des néons ; elle est comptée ici (3 Mo à télécharger, 10 Mo de mémoire). Ce sont des **prévisions**, à refaire après chaque lot.

| | Seuil | Sans rien changer | Avec la solution | Solution |
|---|---|---|---|---|
| Triangles, pire vue | 600 000 | 668 000 avec la liste des visibles | **580 000** (vue courante 344 000), ennemi compté à 60 000 | Liste des immeubles visibles (26 au plus, dont 13 de près) et faces jamais vues non fabriquées de près. Le tank accepté n'est pas touché |
| Appels de dessin | 150 | 264 | **73** | Tout ce qui est fixe réuni par matière et par niveau (« multi-dessin »), ombre et reflet des tanks avec la version légère en un seul morceau. À programmer et à essayer. Vitres et lointains réunis seulement : 156 |
| Matières | 24 | 23 | **23** | 16 photos et 7 planches, dont 4 photos et 2 planches encore à faire. En plus, 3 matières de rendu communes. Il reste une seule place libre |
| Points de lumière | aucun | 27 millions | **16,4 millions** | Lumière réduite après le calcul, acceptée le 30/12/2026 (« Q23 OUI ») |
| Pages de lumière | aucun | 50 | **31** | Idem |
| Téléchargement, ordinateur | 150 Mo | 173 Mo | **145 Mo** | Lumière réduite ; image des néons seulement rue des néons et place |
| Téléchargement, téléphone | 90 Mo | 78 Mo | **environ 72 Mo** | Idem |
| Mémoire des images, ordinateur | 200 Mo | 256 Mo (231 dans l'ancien compte, qui oubliait des reflets) | **197 Mo** | Lumière réduite ; vitres et 2 flaques proches en 512, autres flaques en 256. Sans ce tri des flaques : 216 Mo |
| Plus gros fichier | 20 Mo | 4,8 Mo | 4,8 Mo | Aucune |
| Avant de jouer | 15 Mo | 13,9 Mo | 13,9 Mo | Aucune, mais la version légère du tank reste à faire |

**Marges faibles** : triangles (3 %), téléchargement (3 %), mémoire (1 %). Réserves chiffrées : un ennemi de 30 000 triangles de près rendrait encore 30 000 ; un ciel rangé sur 4 octets au lieu de 8 rendrait 8 Mo de mémoire (189 Mo). Elles sont recomptées après chaque lot, et un lot qui dépasse sa part n'est pas livré.

**Sans la réduction de lumière**, on serait à 173 Mo à télécharger et 237 Mo de mémoire (flaques triées), donc au-dessus des deux seuils. La règle simple seule (moitié au-dessus de 15 m et sur les faces peu vues) ne gagne que 7 Mo à télécharger : elle ne suffit pas.

**S'il faut encore gagner** : réduction plus forte, **pas couverte par l'accord**, à redemander avec des images. Déjà essayée sur A1 et R1 (32 % et 51 % des points gardés, contre 46 % et 64 %), au prix d'un écart un peu plus visible à 6 m.

**Réduction regardée à l'image** à 6 m et depuis la rue sur les quatre immeubles, les deux sols et les débris : aucun ne change plus que R1, donc aucun réglage resserré (`etape2/BUDGET.md`).

## Ordre des lots

Un quartier à la fois. Chaque lot suit le même chemin : modèles, contrôle des formes solides, essai à l'aveugle, carte T4, contrôle par un agent neuf, chiffres refaits. Le suivant ne part qu'après.

| Lot | Contenu | Pourquoi à cette place | Carte T4, calcul seul |
|---|---|---|---|
| 0 | Fait : contrôles et distance au bord pour tous les immeubles, plusieurs pages de lumière, contrôle des formes, budget, mesure des appels. Reste : liste des immeubles visibles, dessins réunis par matière, tri des flaques | Sans eux les seuils ne tiennent pas | Aucune |
| 1, **rue pilote** | V2 à V8 | Sol déjà fait, et le plus grand risque de « même maison repeinte » | 6 min |
| 2 | R2 à R6 | Sol et débris déjà faits | 5 min |
| 3 | N2 à N11, sol de la rue | Le plus de pièces nouvelles et l'image des néons | 8 min |
| 4 | A2 à A6, sol de l'avenue | Peu de pièces, grandes surfaces | 9 min au moins |
| 5 | Place, véhicules, arbres, objets de rue | Leur ombre touche les façades finies : les façades des quatre rues sont recalculées ici | 36 min, dont 31 de reprise |
| 6 | Ceinture nord, puis est, sud, ouest, avec les cas à part, les cœurs d'îlot et les lointains | Quatre envois séparés | 40 min en tout |

### Critères d'un lot

| Point | Seuil | Programme |
|---|---|---|
| Changement de détail | 1,11 % au plus, tour complet tous les 15° à la distance de chaque lot (`limites.py` : 25-28 et 50-55 m en général ; A1 72-79 ; R1 29-33 ; ruines 26-29 et 50-55), et dans l'axe de la rue tous les mètres | `tour.cjs`, `axe.cjs` |
| Images de 512 contre 1024 | quatre vues, écart moyen de 1 sur 255 au plus | `prises.cjs` avec et sans `taille=512` |
| Lumière réduite | points gardés notés ; à 6 m, 7,8 % au plus des points de l'image changés de plus de 8 sur 255 (valeur de R1) | `demi.py`, `ecart.py`, `controle.py` |
| Lumière | aucune fuite : regarder chaque joint mur et sol, mur et toit, à 2 m | `prises.cjs` |
| Formes solides | 0 faute, aucun objet traversé | `formes.py`, `conduite/controles.mjs` |
| Triangles, points de lumière, appels, bandes de lumière | limites plus haut | `controle.py` |
| Erreurs dans la page | 0 | tous |

**Part du lot 1** : formes 2,5 Mo ; lumière 3 pages, 4,3 Mo à télécharger, 6 Mo de mémoire. Sans réduction : 5 pages, 7,2 Mo et 10 Mo.

**Après le lot 1** : essai sur un vrai téléphone, 3 minutes, 95 % des images sous 33 ms, modèle du téléphone noté. Le lot 2 attend le résultat.

La lumière d'un lot est calculée avec ses voisins : finis s'ils existent, sinon en maquette. Quand un voisin devient fini, la rue touchée est recalculée une fois, au lot 5.

Temps de carte estimé à 146 s par million de points, mesuré sur trois lots ; la préparation et l'envoi sont en plus.
