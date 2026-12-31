# Fiche : combat (étape 4)
Écrite le 31/12/2026. À relire par un agent neuf avant toute création. (r) : réglage à confirmer en jouant.

**Demandes couvertes (REGLES.md)** : 2 « un jeu de tank où il faut détruire d'autres tanks », 5 et 12 (tanks destructibles, canon dirigé), 6 (radar), 19 (sons `mur` et `blindage`), 9 (démo technique). Le 31/12/2026 : « Termine le jeu de tank, en priorité ».
**Ne change pas** : conduite, caméra, tank, sons déjà acceptés. Tout le nouveau est dans `combat/` ; un fichier de `conduite/` ne reçoit qu'un branchement, et ses contrôles repassent.
Fait sur la maquette ; la ville finie remplacera le décor sans rien changer ici : le combat ne connaît que `creeMonde` (obstacles) et `plan.json`.

## La partie
- Mission : détruire 5 tanks ennemis. Durée visée 5 à 8 min (r). Un seul écran de fin : gagné ou perdu, temps, tirs, précision, bouton Rejouer. Rien d'autre à apprendre.
- 2 ennemis vivants au plus en même temps. Un nouveau arrive 6 s après une destruction, sur la ceinture, à 60 m au moins du joueur et caché à sa vue : il entre en roulant, il n'apparaît jamais à l'écran.
- Trois niveaux choisis au départ : facile, normal (défaut), difficile. Ils ne changent que la visée et la cadence de l'ennemi.

## Obus
- Part de la bouche du canon (`axeCanon`), 300 m/s (r), chute de 9,8 m/s². Trajet avancé par pas de 1/60 s, coupé en segments : jamais de mur ni de tank traversé, à 30 comme à 120 images par seconde. Traînée lumineuse courte.
- Rechargement 5 s pour le joueur, comme aujourd'hui ; 7 s en facile, 6 en normal, 5 en difficile pour l'ennemi.
- Le tir ami n'existe pas entre ennemis : l'obus s'arrête sur eux, sans dégât.

## Dégâts, les mêmes règles pour les deux camps
- Le point touché est calculé sur la forme réelle : boîte de caisse et boîte de tourelle orientées, pas un cercle. Face touchée : avant, côté, arrière, dessus, tourelle, train.
- Points de vie 100. Avant 25, côté 40, arrière 60, tourelle 35 (r). Le joueur en a 160 en facile, 130 en normal, 100 en difficile.
- Ricochet si l'obus arrive à moins de 20 degrés de la surface : 0 dégât, étincelles, son `blindage`.
- Train touché : 25 et chenille de ce côté cassée (`T.passe('chenille')`). Le tank tourne alors vers ce côté et roule à 30 % de sa vitesse pendant 8 s, puis la chenille est réparée (r). Une seule à la fois.
- Sous 50 : état abîmé, fumée légère. À 0 : feu, puis détruit, tourelle au sol (états déjà acceptés). L'épave reste solide, on ne la traverse pas ; aucune boucle ne doit être bouchée : si le passage libre est inférieur à 4,4 m, l'épave se laisse pousser à 5 km/h.
- Joueur détruit : 3 s de vue tournante, puis écran de fin.

## Ennemi
- Même `physique.js` que le joueur, mêmes vitesses, commandes de même forme : { avance, tourne, tir } et un point visé. Il ne triche ni en vitesse ni à travers les murs.
- Chemin sur un graphe tiré des trajets de `plan.json` (ceinture, circuit, place). Il contourne épaves et débris ; coincé 3 s : il recule et change de route.
- Il voit le joueur si la ligne bouche-joueur est libre et à moins de 120 m. Il l'entend tirer à 80 m : il va vers ce point.
- Trois conduites : patrouille ; attaque (s'arrête ou ralentit, vise, tire) ; repli derrière un angle pour recharger quand il est sous 40 points. Aucun aller-retour entre deux conduites en moins de 1,5 s.
- Visée : écart au hasard de 2,5 degrés en facile, 1,3 en normal, 0,6 en difficile, réduit de moitié après 2 s de vue continue ; pas de premier tir avant 1,5 s de vue (r). À la première attaque de la partie, le premier obus passe à côté.

## Destruction du décor
- Prévue d'avance, sans jamais recalculer la lumière du décor fixe. Cassables : voitures, lampadaires, bancs, étals, sacs, blocs de béton de moins de 1,2 m, panneaux, pans de mur marqués de la zone détruite. Liste complète imprimée, tirée de `plan.json`, avec pour chacun : ce qui le casse (écrasé par le tank, obus) et ce qui reste.
- Objet léger (lampadaire, banc, étal, panneau) : tombe au contact du tank au-dessus de 8 km/h, sans l'arrêter. Voiture : écrasée par le tank (hauteur ramenée à 45 % en 0,4 s, vitres éclatées), brûle si un obus la touche. Mur marqué : s'écroule en 1,5 s en 12 à 20 morceaux, poussière, son `mur`.
- Les morceaux tombent, s'arrêtent, puis restent au sol. Au plus 60 morceaux mobiles à la fois, réunis en 2 appels de dessin. Rien ne disparaît sous les yeux du joueur : retrait seulement hors champ ou à plus de 40 m.
- Impact sur un mur solide : trou noirci (24 au plus, les plus anciens fondent en 2 s hors champ si possible), éclats, poussière, son `explosion`.
- Ce que l'on a cassé cesse d'être un obstacle, pour les tanks, les obus et la vue des ennemis, au même instant.

## Radar et écran de jeu
- Radar rond en bas à gauche au clavier, en haut à droite au doigt : 120 m de rayon, l'avant du tank en haut, plan simplifié des rues tiré de `plan.json`, secteur de la tourelle, trace verte qui tourne en 2 s.
- Un ennemi s'allume au passage de la trace et s'éteint peu à peu. Le lieu compte, comme prévu au plan : portée 120 m sur la place et la ceinture, 70 m en ruelle et entre les tours (r). Un ennemi immobile depuis 4 s est deux fois moins visible.
- Autour du viseur : temps de rechargement, vie, chenille cassée, ennemis restants. Flèche rouge au bord, 1,5 s, du côté d'où vient un tir reçu. Repère de touche ou de ricochet. Textes en français, lisibles à 390 points de large, rien sous les pouces ni sous l'encoche.
- Aucune voix, aucun son hors des neuf acceptés, volumes acceptés inchangés.

## Seuils
| Point | Seuil |
|---|---|
| Appels et triangles, 2 ennemis, 1 épave et une explosion à l'écran | 150 et 600 000 dans la ville finie. Le combat ajoute au plus 45 appels et 95 000 triangles : un seul ennemi ou épave en version de près à la fois, les autres en version de 15 000 |
| Images par seconde | 95 % sous 33 ms sur T4 en 844 x 390, processeur ralenti 4 fois, pendant 3 min de combat |
| Calcul du combat | 3 ms par image au plus en moyenne, 8 au pire, sur cette machine à un processeur |
| Poids ajouté | 0,5 Mo au plus |
| Mémoire | aucune croissance après 5 parties de suite : même nombre de géométries, images et programmes à 2 près |
| Saccade au premier tir ou à la première explosion | aucune image de plus de 50 ms : matières préparées pendant le chargement |

## Contrôles (`combat/controles-combat.mjs`, sans image, graines notées)
1. 1 000 tirs au hasard à 30, 60 et 120 images par seconde : même point touché à 5 cm près ; 0 mur traversé.
2. 200 tirs sur chaque face : face annoncée exacte, dégâts exacts ; 0 ricochet au-dessus de 20 degrés, 100 % au-dessous.
3. 60 parties simulées par niveau, joueur tenu par un pilote moyen : 0 ennemi coincé plus de 6 s, 0 arrivée visible, 0 tank enfoncé de plus de 1 cm, 0 partie sans fin au bout de 15 min. Part gagnée : 75 à 95 % en facile, 45 à 75 en normal, 15 à 45 en difficile (r).
4. Même graine, mêmes commandes : même partie.
5. Destruction : chaque cassable de la liste cassé une fois par le tank et une fois par obus ; après quoi le passage est libre, la vue aussi, et la boucle entière reste roulable, épaves comprises.
6. Un contrôle fautif pour chacun (`essais_fautifs_combat.mjs`) : il doit être refusé.
7. Page : 0 erreur, clavier et deux pouces simulés, portrait et paysage, son coupé puis remis, page cachée puis reprise (la partie se met en pause), Rejouer 5 fois.
8. Contrôles de `conduite/` repassés : mêmes résultats qu'avant.
9. Film de 30 s, 1080p, sur la carte : ennemi vu, échange de tirs, ricochet, chenille cassée, mur qui tombe, voiture écrasée, ennemi détruit, radar lisible. Une image par seconde regardée.

## Ordre
Règles sans image d'abord (obus, dégâts, ennemi, radar : contrôles 1 à 5), puis page et effets, puis film, puis contrôleur neuf. Rien n'est publié avant ce contrôle.
