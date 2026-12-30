# Fiche : conduire le tank (étape 3, partie mouvement)
Relue le 30/12/2026 par un agent neuf, 15 corrections intégrées. Les réglages marqués (r) sont à confirmer en conduisant.

**But** : un tank que l'on conduit vraiment dans la ville, au clavier et à la souris, ou au doigt. Le décor est encore la maquette ; les immeubles finis la remplaceront sans rien changer ici. Ennemi, dégâts et radar viennent à l'étape 4 : le tir donne seulement un recul de 0,35 m et une lueur, toutes les 5 s.

## Fichiers (dossier `conduite/`)
`physique.js` (mouvement, sans image, utilisable pour deux tanks), `obstacles.js`, `camera.js`, `commandes.js`, `index.html` et `essai.js` (page : maquette et tank fini), `controles.mjs`.

## Branchement du tank
- Déplacer `T.objet`, jamais `T.scene` (sinon les pièces tombées suivent). Avant = +z, cap = atan2(dx, dz), azimut = cap visé moins cap de caisse. `avance` = [gauche, droite] en mètres cumulés, voies à 1,42 m du centre : vitesse plus ou moins rotation x 1,42.
- Pencher `T.coque` seule, le train reste au sol ; gros plan au freinage maximal : caisse et chenilles ne se traversent pas. `T.selonDistance` à chaque image. Tank détruit : commandes coupées.

## Mouvement
- Pas fixe de 1/60 s, dessin adouci entre deux pas, 5 pas de rattrapage au plus par image. Commandes simulées datées en pas de physique.
- 0 à 45 km/h en 6 à 8 s. Frein commandé : arrêt depuis 45 km/h en 12 à 15 m. Commande relâchée : arrêt en 25 à 35 m, puis immobile. Bas : freine, puis recule après 0,2 s d'arrêt, 15 km/h au plus. En marche arrière, gauche fait tourner la caisse dans le même sens qu'en marche avant (r).
- Rotation : 35 degrés/s au plus, et vitesse x rotation 4 m/s² au plus (r). Établie en 0,3 s, arrêtée en 0,3 s. Ne pas reprendre `horaire()` de la maquette.
- **Pas de savonnette** : hors contact, glissade de côté de 0,2 m/s au plus. Après relâchement : 4 degrés de plus au total au maximum, moins de 1 degré/s dès 0,5 s, aucun retour en sens inverse, moins de 1 degré entre 1 et 2 s. 90 % de la rotation 0,3 s après la touche. Mesuré à 15, 30 et 45 km/h, à gauche, à droite, en marche arrière, au clavier et au pouce, sur le tank dessiné ET sur la caméra.
- La caisse penche de 1 à 3 degrés à l'accélération et au freinage, un seul rebond au plus.
- Tout est testé avec le vrai rectangle 7 x 3,6 m, jamais un cercle, rotation comprise : elle s'arrête au contact et l'on peut toujours repartir en sens inverse. Contre un mur il s'arrête ou glisse le long, sans trembler ni traverser.
- Contact de la chenille avec le sol : 2 cm d'écart par mètre au plus en ligne droite ; sur place, les deux côtés en sens contraires.

## Obstacles et relief
- Reprendre `obstacles()` de `maquette/boucle.js` sans la recopier. Ajouter une hauteur à chaque objet, et ce qui pend (toiles, câbles, fanions, pont) pour la caméra et le canon. Tout objet de plus de 20 cm est solide ou dans le relief : liste imprimée. Voitures et mobilier solides pour l'instant, cassables à l'étape 4.
- Une seule fonction de hauteur : `ht` de `maquette/decor.js` (cratères), pavés bombés, trottoirs de 12 cm sur lesquels il monte. Caisse posée sur un plan calculé sous les 14 roues ; `dz` borné de -3 à +6 cm, ou train recontrôlé au-delà.

## Tourelle et canon
- 40 degrés/s par rapport à la ville, compensation de la caisse en plus ; canon 15 degrés/s, de `T.elevMin` à +18.
- La bouche est à 6,2 m du centre : le canon, à sa hauteur réelle, bloque aussi l'avance et la rotation de la caisse. Jamais un point du tube dans un mur.
- La souris ou le pouce droit déplace un point visé (premier obstacle au centre de l'écran, ou 150 m). La caméra le suit tout de suite, la tourelle le rejoint à sa vitesse. Deux repères : point visé, et point réel du canon depuis la bouche.

## Caméra
- Distance normale 10 m, hauteur 4,3 m (r) ; molette ou pincement de 3 à 14 m, pour tourner autour du tank de près. Portrait : champ horizontal de 45 degrés au moins.
- Ne jamais entrer dans un mur prime : rapprochement immédiat si nécessaire, retour à 4 m/s au plus. Dos au mur : jusqu'à 4 m en montant, sans toucher ce qui pend.

## Commandes
- Ordinateur : flèches pour diriger le tank, souris pour tourelle et canon (demande 13). Ajouts : ZQSD, clic gauche ou espace pour tirer, clic droit visée rapprochée, molette, Échap libère la souris.
- Téléphone : pouce gauche conduit (manette qui apparaît sous le doigt), pouce droit vise, bouton de tir de 72 points au moins, bouton de visée, les deux pouces ensemble. Rien sous l'encoche. Paysage et portrait. Doigt annulé, page quittée ou touche perdue : commandes à zéro. Ni zoom ni menu du navigateur.
- Bouton Recommencer, images par seconde affichées, textes en français.

## Contrôles
1. Chaque chiffre ci-dessus mesuré à 30, 60, 120 images par seconde, avec des images irrégulières et une pause de 2 s : écart de position après 20 s sous 5 cm.
2. Pilote d'essai : ceinture (400 m) et circuit des quatre rues (382 m) avec les seules commandes du joueur, sans contact, écart au tracé 0,25 m au plus, durées notées.
3. 200 trajets au hasard de 30 s, graine notée, départs dans toutes les rues, chocs à 45 km/h de face, en biais, en reculant, tourelle au hasard, canon compris : enfoncement 1 cm au plus, aucune valeur impossible. Touche tenue 5 s contre un mur : moins de 1 cm et 0,2 degré d'aller-retour.
4. Pivot dans les deux sens aux points les plus étroits des rues nord, est et ouest. Trottoir et chaque cratère, droit et en biais : aucun saut de plus de 3 cm par pas.
5. Tour complet de caméra dans chaque rue et dans les coins : jamais dans un mur.
6. Doigts simulés en 844 x 390 et 390 x 844 : avancer et viser ensemble ; doigt perdu.
7. Page : 0 erreur, liste affichée de ce qui est calculé en direct. Vidéo de 20 s conduite par commandes simulées.
