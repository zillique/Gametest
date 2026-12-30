# Fiche : conduire le tank (étape 3, partie mouvement)

**But** : un tank que l'on conduit vraiment dans la ville, au clavier et à la souris, ou au doigt. Le décor est encore la maquette ; les immeubles finis la remplaceront sans rien changer ici. Tir réel, ennemi, dégâts et radar viennent à l'étape 4 : le bouton de tir existe mais lance seulement un recul et une lueur.

## Ce que l'on fabrique (dossier `conduite/`)
| Fichier | Rôle |
|---|---|
| `physique.js` | mouvement du tank, sans image, essayable en ligne de commande |
| `obstacles.js` | formes simples tirées de `plan.json` : murs, bordures, objets, relief |
| `camera.js` | caméra derrière le tank, libre à la souris ou au pouce droit |
| `commandes.js` | clavier, souris, doigts, en paysage et en portrait |
| `index.html` | page d'essai : maquette et tank fini |

## Mouvement
- Pas fixe de 1/60 s, indépendant de la vitesse d'affichage. Dessin adouci entre deux pas.
- 45 tonnes ressenties : 0 à 45 km/h en 6 à 8 s ; arrêt depuis 45 km/h en 8 à 12 m ; marche arrière 15 km/h au plus.
- Tourne sur place : 360 degrés en 9 à 12 s. En roulant, tourne moins vite quand il va plus vite. Jamais de glissade de côté de plus de 0,2 m/s : pas de « savonnette ».
- Après un virage de 0,4 s à 45 km/h puis relâché : moins de 1 degré d'angle parasite entre 1 et 2 s après.
- La caisse penche de 1 à 3 degrés à l'accélération et au freinage, puis revient sans rebondir plus d'une fois. Elle suit le relief lissé : cratères, trottoirs de 12 cm.
- Il monte sur les trottoirs. Contre un mur, il s'arrête ou glisse le long, sans trembler, sans traverser, sans se retourner.
- Chenilles et roues tournent à la vitesse réelle du sol, chaque côté pour lui ; sur place, en sens contraires.

## Tourelle et canon
- La visée est libre à la souris ; la tourelle la suit à 40 degrés par seconde au plus, le canon à 15, de -8 à +18 degrés.
- La tourelle garde sa direction dans la ville quand la caisse tourne (comme un vrai char). Deux repères à l'écran : où l'on vise, où pointe vraiment le canon.
- Le canon n'entre dans aucun mur : si la bouche en touche un, la tourelle s'arrête.

## Caméra
- 9 à 14 m derrière, 4 à 6 m de haut, assez haute pour voir la rue. Molette ou pincement : distance. Visée rapprochée au clic droit ou au bouton.
- Ne traverse aucun mur ; se rapproche en douceur, sans saut de plus de 0,3 m entre deux images.

## Commandes
- Ordinateur : flèches pour diriger le tank, souris pour tourelle et canon (demande 13). Ajouts : ZQSD, clic gauche ou espace pour tirer, clic droit visée, molette, Échap libère la souris.
- Téléphone : pouce gauche conduit (manette qui apparaît sous le doigt), pouce droit vise, bouton de tir de 72 points au moins, bouton de visée. Deux doigts en même temps sans gêne. Aucun bouton sous l'encoche. Paysage et portrait.
- Boutons Son (caché tant qu'il n'y a pas de son) et Recommencer. Textes en français.

## Contrôles (par programme, puis à l'œil)
1. Chaque chiffre ci-dessus mesuré dans `physique.js`, à 30, 60 et 120 images par seconde : écart de position après 20 s sous 5 cm.
2. Ceinture (400 m) et circuit des quatre rues (382 m) conduits par les commandes elles-mêmes, sans contact.
3. 200 trajets au hasard de 30 s avec chocs : aucun mur traversé, aucune valeur impossible, aucun tremblement (moins de 1 cm d'aller-retour à l'arrêt contre un mur).
4. Doigts simulés en 844 x 390 et 390 x 844 : avancer et viser en même temps ; doigt perdu, commande relâchée.
5. Page : 0 erreur ; vidéo de 20 s conduite par commandes simulées, regardée avant de livrer.
6. Rien du décor n'est recalculé par ces programmes.
