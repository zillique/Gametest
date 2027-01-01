# Reprise du lot 3, rue des neons (N2 a N11, sol de la rue, R6)

Depot : /home/user/gametest, dossier sources/tanks (appele DEPOT). Tous les fichiers .py et .cjs de etape2 y sont deja, sauf ceux de modeles/.

## Fait
- Modeles des dix immeubles, conformes a l'aveugle au tour 3 (pire couple 5,5).
- Quatre retouches de pose, faites apres ce verdict, avec controles justes :
  1. N10 : chaque auvent est centre sur une fenetre et plus large qu'elle. Trois fenetres larges sont devenues des fenetres separees ou plus etroites.
  2. N10 : jardiniere sous la boule 8 remplacee par une rampe de projecteurs ; celle au-dessus de GLACES par une tablette de bois centree sous la baie du billard. Un simple retrait etait impossible : la maquette impose un volume a ces deux places (controle des formes).
  3. N8 : les deux petits auvents rognes sont retires (la volee d'escalier passe devant). Une petite applique les remplace, pour la meme raison de volume.
  4. N4 : dragon raccourci et decale a gauche, la tete est degagee de l'enseigne.
- Controles sur N4, N8, N10 : formes 0 faute, appuis 0 faute, toits sans jour (controles/ess.out, ap.out, toits_4.txt).
  Changement de detail (1,11 % permis) : N4 0,51 ; N8 0,73 ; N10 0,54 (controles/tour_2.txt).
  Triangles (20 000 / 6 000 / 1 500 permis) : N4 15 931 / 3 895 / 1 044 ; N8 15 056 / 5 128 / 1 446 ; N10 14 546 / 4 433 / 1 093.

## Pas fait
1. Lumiere finale de N2 a N11, du sol de la rue (sol_est) et de R6. Carte jamais ouverte pour ce lot. Toutes les images actuelles ont une lumiere d'essai a 6 passages, pleine de grain.
2. Places des lots dans les 8 pages de lumiere (PAGES_PREVUES de limites.py) et poids : 15 Mo avant de jouer, 200 Mo d'images. Pas chiffre.
3. Solution memoire sur la version actuelle de rue/rue.js.
4. controle.py et les 7 controles de la rue, image finale vue du tank.

## Ou sont les choses
- modeles/ : a copier dans DEPOT/etape2 (n4.py, n8.py, n10.py, outils_neons.py, matiere_neons.js). Identiques au depot pour le reste.
- livre/ : neons_c_512 et neons_c_1024.ktx2, images demandees par matiere_neons.js.
- lumiere/ : lumiere finale des autres lots, NE PAS MODIFIER. lum_*.npz de V1 a V8, N1, A1, R1, sol_sud ; lumR.tgz (R2 a R6, sol_ouest, debris) ; choix_* et reduit_* de tous ces lots (derniere reduction faite sur la carte, lot 2).
- decor/ : images de matieres (mat/) et les deux ciels, a mettre dans le dossier de travail S.
- chaine/ : tout.py et installe.sh du lot 2 (a adapter), LISEZ_lot2.txt (mode d'emploi), envoi.sh (envoi en parts de 15 Mo), l2*.py et l3b.py (programmes de releve et de rapatriement), l2.log, npm/ (package.json et dep.mjs).
- memoire/ : rue.js et autour.js avec la solution, rue.diff et autour.diff (differences avec la version de depart, commit b34e825), sol, solc et enseigne en .ktx2 et .png, encode.mjs.
- scripts/ : ceux de mon dossier. Les chemins y sont ecrits en dur, a corriger si le dossier change.
- planches/ : planches du tour 3, et cle_planches.json (pas pour un juge). images/ : vues apres retouches (N9_rue date d'avant les retouches).

## Continuer, dans l'ordre
Outils : Python 3.13 avec bpy 5.3.1, numpy 2.6.0, scipy, Pillow ; three 0.188.0 ; playwright. `N3=<dossier npm>` : copier chaine/npm puis `npm install`.

1. Dossier de travail (S = dossier vide hors du depot, E = copie de DEPOT/etape2 avec modeles/ par-dessus ; dans E, matiere.js = matiere_neons.js, en gardant l'ancien a part) :
   `cp -r decor/* S/ ; cp lumiere/*.npz S/ ; tar xzf lumiere/lumR.tgz -C S`
   Attention : lumR.tgz contient son propre lum.json ; celui du lot 1b est lumiere/lum_lot1b.json. habille.py les recalcule.
   Le dossier voisin de E doit contenir maquette/ (plan.json), comme dans le depot.
2. Decor autour, avant toute scene : `TROIS=<three> node contexte.cjs S/contexte V1,V2,V3,V4,V5,V6,V7,V8,N1,N2,N3,N4,N5,N6,N7,N8,N9,N10,N11,A1,R1,R2,R3,R4,R5,R6`
3. Scene et essai rapide ici, 2 processeurs :
   `python -B scene.py S N1,N2,N3,N4,N5,N6,N7,N8,N9,N10,N11` ; `python -B lumiere.py S 6 lots=N8 proc=2`
   `python -B habille.py S sol_sud sol_est N1 N2 N3 N4 N5 N6 N7 N8 N9 N10 N11` ; `node compresse.mjs S N3`
   Controles : `node formes.mjs S N8` puis `python -B formes.py S N8` ; `python -B appuis.py S N8` ; `python -B toits.py S N8` ; `node tour.cjs S N8`
4. Carte : lire /home/user/methode-projets/outils/colab.md. `O=/home/user/methode-projets/outils/colab.sh` ; `bash $O sessions` et `bash $O usage` d'abord. Si la machine a ete effacee, la connexion est a refaire par l'utilisateur (colab.sh preparer, lien, code).
   `bash $O new -s lot3 --gpu T4` ; envoyer le paquet en parts (envoi.sh) ; `bash installe.sh` ; d'abord UN immeuble, par exemple `CARTE=egl python tout.py 1600 lumiere` avec CHANGES reduit a N8 ; regarder temps, taches, controle ; puis le reste.
   Dans tout.py, changer : MAISONS = N2 a N11 et R6, SOLS = sol_est, TOUS = tous les immeubles, les vues (QUATRE, SIX, RUES) et la rue du film (est).
   Relever toutes les 3 minutes au plus, rapatrier chaque lum_*.npz des qu'il est ecrit. A la fin : `bash $O stop -s lot3`, puis `bash $O usage`.
5. Reduction (demi.py) : REDUCTION et le seuil de 7,8 % a 6 m ne changent pas. Un lot qui depasse recoit un reglage plus serre dans SERRE de limites.py.
6. Memoire : reporter a la main les differences de rue.diff et autour.diff sur la version actuelle de rue/rue.js et rue/autour.js, copier les trois .ktx2 dans rue/, declarer le nouveau sol, puis controles de la rue.

## Pieges
- Ne jamais ouvrir la carte sans verifier « sessions » ; une T4 sans appel pendant 30 minutes a deja disparu avec son calcul.
- Dessin sur la carte : egl seulement. Chaque image commence par « dessin par ... » : ce ne doit pas etre SwiftShader.
- Cassables (lampadaires, camionnette) hors des ombres fixes : marque « dos » et exclusions de lots.json, comme au lot 2. plan.json a change : lampadaires 4, 11 et 15.
- La nouvelle rue peut changer la lumiere de N1 et du sol voisin, qui ne sont pas recalcules : mesurer l'ecart et le dire.
- Le rapport du lot 2 annonce 4 925 s pour toute la chaine du lot 1b : compter large.
- rue.js a change depuis l'essai memoire (conduite, bouton Vue) : ne jamais copier memoire/rue.js par-dessus.
- N10 : ne pas ajouter de volume hors de la place des balcons de la maquette ; retirer un garde-corps, un auvent ou un bac fait echouer le controle des formes.
- Un seul calcul lourd a la fois, 2 processeurs, et au moins 1,5 Go de disque libre.
- Solde Colab au moment de l'arret : 110,44 unites, aucune carte ouverte.

Taille du dossier : 185 Mo (lumiere 111, decor 61, le reste 13). Le plus gros fichier fait 53 Mo (lumR.tgz). Presque tous les fichiers de lumiere/ sont des liens vers mes dossiers de travail, sans place en plus.
