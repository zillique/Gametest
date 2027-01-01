# État du lot 3, rue des néons : modèles finis
- N2 à N11 et sol_est (sol de la rue, flaques comprises) : tous dans les limites, formes solides 0 faute, aucun trou de toit, changement de détail 1,10 % au pire (N11).
- Mesures : tour.txt (N2 à N4, N6 à N10), tour2.txt (N5), tour3.txt (N11), tour4.txt (N9), tour_r6.txt ; formes2.txt, formes3.txt, formes4.txt ; toits2.txt, toits3.txt, toits4.txt.
- Images : im/ (rue et bas de chaque immeuble, axe de la rue, sol), face/, im6/ (R6 avant et après), planches aveugle_couleur.png et aveugle_gris.png, clé dans cle_planches.json (pas pour le juge).
- fin.sh refait tout depuis scene.py (les fichiers lourds ont été effacés ; don/livre est la page prête). La lumière est celle d'essai, 6 passages.
- Mémoire : essai dans mem/, pas installé.
- Reste : lumière finale, réduction de la lumière, mise en page de limites.py et rue/autour.js, jugement à l'aveugle.
- don/contexte et don/ktx effacés pour la place : les refaire avec contexte.cjs (voir NOTICE-FABRICANT.md) avant fin.sh.
- matiere.js : dans le depot il est range sous etape2/matiere_neons.js ; garder ma version ici ; a rapporter avec livre/neons_c_512.ktx2 et 1024. rue.js et index.html ont change (bouton Vue) : partir de la version du depot.

Lot 3, correction apres essai a l'aveugle : points 1 a 6 faits, appuis.py 0 faute, formes 0 faute, toits oui, tour max 1,075 % (N6 et N11). Planches K a U refaites (planches.py, graine 419, decor sans cables : ctx_sans). Carte NON lancee : attendre « aveugle conforme ».

Lot 3, tour 2 : N9 redessine (modules de trois tailles en quinconce, televiseur de toit, auvent uni), N4, N7, N8, N10 retouches. Controles justes, planches VA a ZI (graine 907, decor sans cables ni camionnette). Carte NON lancee. Solution memoire : a poser sur la version de rue/rue.js du depot au moment venu (direction assistee en cours).

Tour 3 : N10 refait (salle de billard au 1er, balcons et fenetres en avancee decales, store uni), N9 fenetres des rangs 2 et 3 sorties de derriere l'enseigne, N8 hublot du milieu retire au 1er et bandeau raccourci. Controles a zero faute. Planches neuves, graine 1153. Copies d'avant : avant3/. Carte non lancee.
Retouches de pose faites, arret propre : voir reprise/REPRISE.md
