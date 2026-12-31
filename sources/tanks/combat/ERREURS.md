# Erreurs trouvées pendant le combat

| Erreur | Cause | Contrôle |
|---|---|---|
| Le pilote des essais restait immobile sans tirer jusqu'à la fin (graine 1, normal) | Canon arrêté par la statue de la place ; le tank attendait sur place un canon qui ne pouvait pas tourner (l'ennemi avait la même règle, corrigée aussi) | Canon gêné plus d'une demi-seconde : le tank roule encore 1,5 s. `essai-court.mjs parties` |
| Enfoncement de 13 cm entre deux tanks (graine 2), faux | La mesure ajoutait un demi-disque au bout du tube, que la physique n'a pas | Mesure refaite sur la largeur du tube |
| À la 99e seconde de jeu, les effets jamais servis se seraient déclenchés sans position (vu en relisant le code, pas pendant une partie) | Heure de départ « 99 » prise pour « jamais » | Heure infinie ; deux parties complètes dans la page, 112 et 141 s, 0 erreur |
| Radar affiché en haut à gauche, sur la vie | La règle des images plein écran (`inset:0`) l'emportait | `inset:auto` ; `essai-page.cjs tactile` vérifie qu'aucun élément n'en couvre un autre |
| Pas de calcul de 20 à 36 ms à l'arrivée d'un ennemi | Les places d'arrivée étaient toutes essayées dans le même pas, parfois avec un détour et un canon à calculer | Un seul gros calcul par pas ; `controles-combat.mjs temps` |
| Saccades en pleine partie : 6 matières et une dizaine de formes préparées au premier dégât, au premier feu, au détour d'une rue | Le chargement ne montrait qu'un état du tank, et seulement le décor devant la caméra | Tous les états, les deux finesses, tous les effets et tout le décor dessinés une fois au chargement : 0 matière, 0 forme, 0 image créée en 75 s de jeu |
| Ennemi coincé plus de 6 s contre une épave (graine 1001, normal et facile) | Il poussait une épave dont l'autre côté était bouché, reculait, puis recommençait | Une épave qui n'a pas cédé compte comme route fermée pendant 40 s ; `controles-combat.mjs parties` |
| La caméra pouvait traverser un autre tank | Seuls les murs nommés « durs » l'arrêtaient | `mou: false` sur les tanks et les épaves ; distance mesurée à chaque partie |
| Une épave poussée laissait sa tourelle et ses roues tombées sur place | Les morceaux tombés gardaient la place du tank au moment de la chute | `T.deplace` les avance avec elle |
| Son saturé quand trois tanks tirent ensemble : crête 1,60 pour 0,9 permis | Le frein du son laisse passer l'attaque, prévu pour un seul tank | Les bruits des autres tanks baissent quand ils partent ensemble, et une butée au-dessus de 0,86 ; cas « trois tanks » dans `outils/controle_sons.cjs` : 0,892. Le tank seul ne change pas |
| Page cachée puis reprise : l'horloge des effets sautait du temps passé ailleurs (vu en relisant) | Le temps écoulé entre deux images n'était pas borné | Borné à 5 pas ; `essai-page.cjs clavier` |
| Fumée devenue une tache blanche | La fumée transparente et la lumière passaient ensemble par le réglage d'exposition | Les deux passent séparément, puis s'ajoutent |
| Contrôle des faces : 342 coups « manqués » sur 1 200, faux | Le contrôle tirait à travers des murs entre lui et le tank | Il relit le trajet et écarte ces tirs : 0 |
| Ennemi qui n'arrive pas à faire demi-tour dans une rue étroite | Il ne savait qu'avancer | Il recule quand la route est derrière lui ; `parties` : ennemis coincés plus de 6 s |
| Ennemi au canon accroché à un obstacle, bloqué des dizaines de secondes | Le compteur « canon gêné » s'annulait au pas même où il se déclenchait ; un court arrêt effaçait aussi le compteur « bloqué » | Décision tenue 2 s ; oubli après 3 s d'arrêt voulu seulement ; `parties` |
| Partie sans fin : ennemi et joueur face à face sans jamais pouvoir tirer | L'ennemi attendait un alignement impossible | Chargé 4 s sans être aligné, il change de place ; `parties` : 0 sans fin |
| Arrivées visibles : 5 sur 786 | Trop peu de points du tank vérifiés | 18 points à 3 hauteurs ; `parties` : 0 |
| Épave poussée enfoncée de 14,7 cm dans un mur | Un arrondi faisait sauter le dernier coin du contour ; les objets ronds n'étaient vus que par points | Tous les coins, distance exacte aux objets ronds ; `mur` : 0,00 cm |
| Contrôles de la caméra, des obus et des épaves qui acceptaient une faute | Le cas à juger ne se présentait presque jamais dans la mesure | Essais dirigés `camera` et `mur` ; 20 fautes refusées sur 20 |
| Éclair du canon : boule blanche sans forme sur un quart de l'image, à chaque tir, seulement sur une vraie carte (vu sur T4) | Racine d'un nombre négatif au bord d'une particule : un point sans valeur, étalé par le halo. Première explication (lampe trop près du mur) fausse, essayée sans la vérifier sur la carte | Toujours essayer les effets sur une vraie carte : tirs à 0,4, 2,5 et 9 m d'un mur, 3 % de points au-dessus de 235 au plus |
