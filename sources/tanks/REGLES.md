# Jeu de tanks : règles

## Demandes du commanditaire (mots exacts, coquilles corrigées, 29/12/2026)
1. « un jeu en pré-calcul sur HTML unique, quelque chose qui permette beaucoup de détails »
2. « un jeu de tank où il faut détruire d'autres tanks », « un monde un peu type Call of Duty », « ultra détaillé pour pousser le raisonnement à fond de cette idée »
3. « très léger sur le téléphone, et beaucoup de détails hébergés sur un GitHub Pages »
4. « 3js type unity avec décor précalculé dans gametest, pour tester notre hypothèse d'un monde fin et détaillé sur gametest et de ne calculer que ce qui est mobile, donc les tanks »
5. « Les tanks doivent pouvoir être détruits etc, bref, une vraie simulation de tank »
6. « dans une ville […] pour voir les détails, reflets, ombres, etc, avec des rues très variées, radars etc »
7. « il faut des rues très variées, en building, en couleurs etc pour voir la richesse de ce que peut faire 3js unity. Y réfléchir auparavant, et avant de créer »
8. « cela permettra aussi de voir les ombres et reflets sur les tanks, les canons etc »
9. **Le cap de tout le projet** : « bref, un jeu qui soit une démo technique 3js unity »
10. Style : choix **A, « Réaliste et coloré »** : mêmes rues, mêmes couleurs, vraies matières usées, salies, mouillées. « très coloré pour certaines rues mais c'est une démo technique »
11. « il faut que l'on puisse rouler dans les rues en faisant une boucle, donc pas de cul-de-sac sur le côté »
12. « les tanks doivent pouvoir être détruits, le canon dirigé etc »
13. « on dirige le tank avec les flèches du clavier, droite, gauche etc et le canon est orienté et dirigé par la souris »
21. 01/01/2027 : « je trouve que c'est un peu compliqué de déplacer le tank en faisant tourner la base, puis avancer etc. […] faire tourner automatiquement la base pour faire en sorte que quand je clique sur la flèche droite cela va à droite, flèche gauche à gauche, flèche avant j'avance et flèche arrière je vais en marche arrière ? Ce sera plus simple et agréable à jouer je pense ». Fait dans `conduite/dirige.js` (droite et gauche de l'écran ; contrôle `conduite/controles-dirige.mjs`). Remplace la façon de tourner de la demande 13. Avis après essai, 01/01/2027 : « beaucoup mieux pour le deplacement, plus jouable ! ». Conduite acceptée : ne plus la changer sans demande.
22. 01/01/2027, sur la rue pilote, comparée au combat : « je préfère, plsu facile à jouer ». À retenir pour la réunion des deux. Il ne parlait que du déplacement (« je n'ai regardé que ca »), puis, le même jour : « pour moi le deplacemen test parfait ds les 2 jeux ». Conduite close : ne rien y chercher de plus.
23. 01/01/2027, décor : « ah oui l'inverse en bref plus c'est détaillé plus c'est joli » (il parlait donc du décor fini de la rue, pas de la maquette du combat).
24. 01/01/2027, **but rappelé** : « plsu c'est beau et détailél dana la limite de fluidité mieux c'est . d'om l'interet de stocker le précalculé sur github pages, l'objectif de cette sessions et jeu de tank, voir si cela fonctionne ».

## Règles tirées de ses avis sur les jeux précédents
- Demande type Unity (jeu soigné), sa préférée. Lumière franche, vraies ombres. Tout le décor au même niveau de soin, pas seulement le tank du joueur.
- Rien qui apparaisse d'un coup. Conduite stable, jamais « savonnette ». On peut monter sur les trottoirs.
- Reflets au sol sans carrés ni escaliers. Caméra assez haute pour voir la rue.
- Pilotable au doigt, en paysage et en portrait, et au clavier.
- Accord par étapes : un petit morceau de ville essayé sur SON téléphone avant toute extension.

## Contrôles chiffrés
| Point | Seuil |
|---|---|
| Premier affichage jouable | 15 Mo téléchargés au plus |
| Image, sur son téléphone | 60 par seconde visées ; 95 % des images sous 33 ms pendant 3 minutes, modèle du téléphone noté |
| Appels de dessin / triangles à l'écran | 150 / 600 000 au plus, ombres et reflets compris |
| Mémoire des images | 200 Mo au plus (somme calculée), images compressées pour la carte graphique, matières en 1024 par défaut |
| Fichier le plus lourd / monde entier | 20 Mo / 300 Mo |
| Décor qui surgit | caméra immobile, avant et après chaque changement de détail : moins de 0,1 % des pixels modifiés. Écart accepté par le commanditaire le 30/12/2026 sur images de V1 (1,11 %) et A1 (0,87 %) : « Q21 oui très bien, je ne vois pas la différenc ». Pour les autres immeubles (lecture du chef de projet) : ne pas dépasser 1,11 % au pire côté, et aucun saut visible à l'oeil |
| Angle parasite une seconde après un virage | à 45 km/h, virage de 0,4 s puis relâcher : moins de 1 degré entre 1 et 2 s après |
| Reflets sur le tank | même tank photographié dans deux rues : les couleurs reflétées changent nettement ; images en gros plan du canon, de la tourelle et des roues à chaque contrôle |
| Ombres sur le tank | le canon et la tourelle portent une ombre visible sur la caisse ; l'ombre d'un immeuble traverse le tank peu à peu, jamais d'un coup |
| Boucle | depuis chaque rue, on rejoint les trois autres sans demi-tour et sans repasser par la place ; 0 cul-de-sac ; passage de 6 m au moins, 4,4 m seulement sur 5 m de long, 9 m dégagés à chaque virage (tank de 3,6 m sur 7 m) ; prouvé par calcul, puis deux tours conduits par le programme : la ceinture, et le circuit par les quatre rues |
| Canon | la tourelle tourne sur 360 degrés et le canon monte et descend, tous deux séparés de la caisse, au doigt et à la souris, à l'arrêt comme en roulant ; l'obus part de la bouche du canon |
| Destruction | les deux tanks : intact, chenille cassée, détruit ; chaque passage montré en vidéo |
| Variété des rues | contrôlé sur la maquette avant de fabriquer, puis sur le rendu fini : une image par rue, textes des enseignes effacés, couleurs gardées ; un agent neuf qui ne connaît pas le plan les distingue toutes ; couleur dominante, hauteur, sol et forme des toits différents entre deux rues voisines |
| Variété des immeubles | jamais deux façades identiques côte à côte ; 4 modèles au moins par rue |
| Reflets | flaque agrandie 2 fois à 3 instants : aucun carré visible |
| Ombre du tank dans une ombre d'immeuble | jamais plus sombre que l'ombre seule, tolérance 2 niveaux sur 255 |
| Erreurs dans la page | 0 |

## Limites à dire
- Le décor précalculé est fixe : un immeuble ne peut pas s'écrouler librement. Les objets cassables (voitures, murets, réverbères, vitrines) sont prévus d'avance, avec leur version cassée.
- La lumière du jour ne change pas pendant la partie.

## Erreurs à ne pas refaire
(une ligne par erreur : l'erreur, sa cause, le contrôle qui la trouve, la date)
- **Premier affichage à 15,70 Mo pour 15 (01/01/2027).** Chaque quartier ajoute des pages de lumière au départ, même celles qu'on ne voit pas. Contrôle : `node rue/controles.cjs premier` à chaque nouveau quartier. Remède : `tard` dans `rue/depart.json` (une image unie de 225 octets en attendant), jamais pour une page visible au départ.
- **R4 visible au départ avec une lumière unie (01/01/2027).** Page jugée lointaine sans regarder les quatre coins de la vue de départ. Contrôle : image du départ avant et après le chargement complet, comparées sur toute la largeur.
- **Rayon de soleil de R5 à bords droits en travers du ciel (01/01/2027).** Vu de loin il est beau ; à 9 m ses bords coupent le ciel, et la page d'essai ne le dessine pas. Contrôle : essai à l'aveugle fait dans la page de jeu, pas dans la page d'essai. Remède : il s'efface entre 20 et 9 m (`rue/autour.js`).
- **Deux immeubles des néons trop proches, et détails sans attache (01/01/2027).** Essai à l'aveugle du lot 3 : un couple à 6 sur 10 en gris (même grille de 3 travées, balcons dépareillés, cabane de toit, comptoir à tabourets) ; volée d'escalier du haut qui finit dans le vide (2 immeubles), climatiseurs à moitié enfoncés dans un petit toit, câbles dont un bout ne touche rien. Cause : ressemblance jugée en couleur, et contrôle des formes qui ne regarde ni l'arrivée des escaliers ni les deux bouts des câbles. Contrôle : toit et rez-de-chaussée de forme différente pour deux immeubles de même grille ; chaque volée arrive à un palier ou au toit, chaque bout de câble à moins de 5 cm d'un appui, aucun appareil enfoncé de plus de 5 cm.
- **Pointillés noirs pris pour un défaut de la ville (01/01/2027).** Ils suivent les arêtes dans la version téléphone dessinée sans carte ; sur une T4, aucun. Trois réparations essayées pour rien. Contrôle : tout défaut fin vu sans carte se vérifie d'abord sur une carte.
- **Morceaux absents une fois, cause non trouvée (01/01/2027).** Un chargement sur T4, version téléphone : l'enseigne du tailleur, des meubles et R4 entier (vu de face de R5) manquaient. Non revu sur 16 chargements identiques (images égales à 1 sur 255 près), ni en jeu. À surveiller : comparer les images de deux chargements à chaque passage sur carte.
- **Carte Colab fermée par Google pendant un calcul (01/01/2027).** Le second allègement de la lumière des ruines est perdu, la lumière elle-même était déjà rapatriée. Cause probable, non prouvée : 28 minutes sans aucun appel à la carte, alors que les 90 minutes précédentes, relevées toutes les 3 minutes, avaient tenu. Contrôle : un relevé au plus toutes les 3 minutes tant que la carte travaille, et chaque résultat rapatrié dès qu'il est écrit, jamais seulement à la fin.
- Ombres trop bleues (29/12/2026) : ciel très bleu utilisé tel quel comme éclairage. Contrôle : un trottoir clair à l'ombre garde sa couleur.
- Deux arbres dans des immeubles (29/12/2026) : objets jamais contrôlés contre les murs. Contrôle : `maquette/controles.mjs`, 0 objet traversé.
- Climatiseurs devant les enseignes (29/12/2026) : posés au hasard. Contrôle : lire chaque enseigne sur l'image.
- Rails en pointillés (29/12/2026) : relief du sol plus haut que le rail. Contrôle : vue plongeante sur le rail.
- Rayures blanches sur un toit (29/12/2026) : jour entre les rangs de tuiles. Contrôle : regarder les toits d'en bas.
- Rails tordus à travers l'arrière du tank (29/12/2026) : objets oubliés dans la liste des obstacles, alors que « 0 contact » était annoncé. Contrôle : tout objet de plus de 20 cm de haut est dans la liste, puis regard sur une image par seconde du film.
- Tank refusé de près au premier contrôle (29/12/2026) : boue en petits carrés, poulie et jantes à facettes, phares sans verre. Causes : image trop grossière à cet endroit, triangles dépensés ailleurs. Contrôle : gros plan à moins de 2 m de chaque zone, regardé à 100 % avant de livrer.
- Première maison à 74 826 triangles et 20 matières sur 24 (29/12/2026) : le budget de la ville n'avait pas été ramené à un immeuble. Contrôle : un immeuble au plus 30 000 triangles de près, 6 000 dès 35 m, 1 500 dès 80 m, et matières communes listées pour toute la ville avant d'en faire un autre.
- Canon retourné au virage de la rue des néons (30/12/2026) : la tourelle qui s'efface devant un obstacle pouvait partir du mauvais côté, sans limite d'écart, et y rester. Contrôle : regard devant, 220 trajets de 20 s, 0 canon à plus de 40 degrés de la vue pendant plus de 2 s, à deux graines, et retour en 3 s au plus après un arrêt. Revenu le même jour, 3 passages sur 150, quand le joueur s'arrête dans le virage puis repart, car seuls des trajets sans arrêt étaient essayés. Contrôle ajouté : 300 passages avec arrêt, à trois graines nouvelles, 0 cas.
- Caméra qui bascule seule, mal de mer possible (30/12/2026) : elle montait et se penchait pour garder le tank petit, et seuls ses sauts étaient mesurés, pas son calme. Contrôle : regard balayé, bascule à plus de 30 degrés/s pendant 3 % du temps au plus, 45 degrés/s au plus, 10 changements de sens par minute au plus.
- Objets qui clignotent quand la caméra passe (30/12/2026) : la place était limitée à 32 objets effacés (16 sur téléphone), les plus proches chassaient les plus gros, et rien ne retenait un objet effacé. Contrôle : `controles-vue.mjs`, moins de 1 aller-retour de moins d'une seconde par minute, et aucune image où un objet à effacer reste sans place.
- Rails tordus de nouveau sur le passage du tank, à 1,83 m de haut (30/12/2026) : la rue refaite redessinait des rails que la conduite avait retirés, sans liste commune. Contrôle : sur toute la chaussée, le rail dépasse le sol de 5 cm au plus ; tout objet de plus de 20 cm absent de plan.json est écrit dans `etape2/obstacles_rue.json`, à 1 m au moins du passage du tank.
- Débris qui surgissent dans la rue, 2,04 % de l'image d'un coup (30/12/2026) : la distance était mesurée depuis le milieu d'une rue de 35 m, donc des débris proches changeaient de détail. Contrôle : `etape2/axe.cjs`, tous les mètres dans les deux sens, 1,11 % au plus par changement et aucun débris qui apparaît à moins de 25 m du joueur.
- Rails en pointillés pour la deuxième fois (30/12/2026) : le rail avait une hauteur fixe et le sol creusé passait par-dessus, surtout dans les niveaux de détail simplifiés. Contrôle : rail comparé tous les centimètres au sol dessiné, aux 3 niveaux, 1 cm au moins au-dessus partout hors des deux bouts enfouis.
- Budget qui ne compte pas comme le jeu (30/12/2026) : distance prise au milieu des immeubles, ennemi à 15 000 triangles au lieu de 60 000, murs trop bas d'un étage, image trop étroite ; 596 000 annoncés, environ 653 000 réels. Cause : règles recopiées au lieu d'être partagées. Contrôle : `etape2/budget.py` et `scene.py` lisent `limites.py`, 600 000 au plus, sortie en erreur sinon.
- Chiffre écrit sans calcul derrière (30/12/2026) : 145 appels de dessin annoncés, 264 calculés sans rien changer ; reflets à 7 Mo pour 30 réels. Contrôle : `appels.cjs` mesure la page, `budget.py` calcule la ville ; chaque nombre de la fiche sort d'un programme.
- Chiffres pas mis à jour partout (30/12/2026) : 48 pages dans un tableau, 50 dans un autre, temps de carte et enseigne de N5 faux. Contrôle : après chaque correction, chercher l'ancien nombre dans FICHE-VILLE.md et BUDGET.md, 0 reste.
- Contrôle écrit pour quatre immeubles nommés (30/12/2026) : les suivants seraient passés sans être mesurés. Contrôle : `controle.py` prend ses noms dans `lots.json`, une mesure absente est une faute, et `essais_fautifs.py` montre que chaque faute est refusée.
- Formes comparées à une copie arrondie à 25 cm pour des tolérances de 2 à 20 cm (30/12/2026). Contrôle : `formes.py` compare à la vraie géométrie de la maquette, 0 faute.
- Ressemblance cherchée seulement entre voisins (30/12/2026) : V3 et V7, face à face, trop proches. Contrôle : trois différences avec chaque voisin et avec celui d'en face, couleur non comptée, et vis-à-vis côte à côte dans l'essai à l'aveugle. Revenu le 31/12/2026 : V2 et V8, aux deux bouts de la même rue, confondus par l'essai à l'aveugle (pignon à gradins, 3 étages de 3 fenêtres aux mêmes places, bandeaux, porte en arc au milieu). Cause : la fiche elle-même leur donnait le même toit et ne les séparait que par la matière et la couleur, et seuls les voisins et les vis-à-vis étaient comparés. Contrôle : comparer tous les immeubles de la même rue deux à deux, en gris, sommets des toits visibles (28 couples pour la rue sud), avant tout calcul sur la carte ; jamais le même toit avec le même nombre de fenêtres par étage dans une rue.
- Lot lancé sans critères ni essai sur téléphone écrits (30/12/2026). Contrôle : tableau « Critères d'un lot » rempli avant la carte ; 3 minutes sur téléphone après le lot 1, 95 % des images sous 33 ms.
- **Son saturé au tir** (contrôleur, 30/12/2026) : crête à 1,137 en roulant avec un impact à 10 m. Cause : le frein de volume laisse passer l'attaque du canon. Contrôle : `outils/controle_sons.cjs`, crête sous 0,9 dans tous les cas.
- **Tir fantôme** (contrôleur, 30/12/2026) : un tir fait son coupé partait 20 s plus tard, quand on remettait le son. Cause : l'état n'était plus suivi pendant le silence. Contrôle : même outil, 0 bruit de tir au retour du son.
- Décor autour de la rue devenu noir, reflets et mesures faussés sur la carte (31/12/2026) : le navigateur perdait la carte pendant le chargement une fois sur deux, et les étapes suivantes continuaient avec des reflets noirs. Cause : dessin par Vulkan ; par EGL (`CARTE=egl`), aucune perte sur 3 essais. Contrôle : toujours `CARTE=egl`, et `page.cjs` rouvre la page tant que le journal dit « Context Lost » ; aucune étape ne garde ce message après « pret », et chaque planche est regardée avant de croire un chiffre d'écart.
- Rayures claires ENCORE sur un toit (31/12/2026, déjà vu le 29/12, vu par le contrôleur) : jours entre les tuiles du toit de V6 et du toit bleu de V4, regardés seulement d'en bas et sur des images d'essai. Contrôle renforcé : chaque toit dessiné sur fond rose vif sous 8 directions, 0 point rose à l'intérieur du toit ; ce contrôle doit d'abord refuser V6 dans sa version du 31/12.
- Lucarnes de V3 et V4 à jour, on voit le ciel entre le fronton et le toit (31/12/2026) : même cause, même contrôle sur fond rose.
- Deux surfaces au même endroit au coin des poutres, bouts blancs en dents de scie sur V6, V3 et V1 (31/12/2026) : poutre de façade et poutre de côté finissent sur le même plan. Contrôle : dans `formes.py`, aucune paire de faces parallèles à moins de 3 mm l'une de l'autre qui se recouvrent et sont visibles de la rue.
- Cul-de-lampe de V4 à travers le store (31/12/2026) : le contrôle des formes ne comptait pas les toiles. Contrôle : les stores font partie des formes solides contrôlées.
- Vitre de la lanterne de V2 qui montre un morceau d'enseigne, « IE » (31/12/2026) : mauvaise zone de l'image commune. Contrôle : gros plan de chaque petit objet à moins de 1 m.
- Bouts de guirlande qui percent les poutres de V1 et V7 ou finissent contre un volet sans crochet (31/12/2026) : attaches placées sans tenir compte du relief des façades. Contrôle : distance de chaque fanion à la façade d'au moins 3 cm, et un crochet à chaque bout.
- Attente trop longue avant de jouer, « Q35 jouable en 39 s peut être sur min tel » (31/12/2026) : à chaque ouverture, la page reprenait 18 photos d'ambiance et préparait 14 matières deux fois. Cause : seule la taille téléchargée était surveillée, jamais le temps de préparation. Contrôle : temps partie par partie sur une carte, et nombre de programmes de dessin (28 au lieu de 43 au téléphone).
- Ombre d'une maison disparue pendant cette correction (31/12/2026) : l'ombre fixe était faite avec les seules maisons vues par la caméra. Contrôle : comparer avant et après depuis quatre endroits, dont un tourné vers une autre rue ; moins de 2 % de points changés de plus de 24 sur 255.

## Demande 14 (29/12/2026)
« oui parfait. ne pas oublier, pour alleger que les précalcul seront fait et télécharger sur le guithub pour ne garder en calcu len corus de jeu que ce qui est mobile, comme nous l'avons vu »
- « oui parfait » répond à : ce niveau de réalisme et ces couleurs conviennent-ils pour toute la ville ? La maison V1 est donc le modèle de rendu.
- Contrôle : pendant le jeu, aucune lumière, ombre ni reflet du décor fixe n'est recalculé ; seuls tanks, tirs, fumée, destruction et radar le sont. La page donne la liste de ce qui est calculé en direct.
- Flammes en rubans beiges collés, métal brûlé qui ressemble à de la pierre (29/12/2026) : même grain appliqué partout, feu trop transparent. Contrôle : à l'ombre, le cœur du feu est la zone la plus claire de l'image et sa base est continue ; tôle brûlée regardée à 1 m.
- Bas des flammes coupé en lignes droites vu de haut (29/12/2026) : panneaux de feu qui traversent la tôle, images prises seulement à hauteur d'homme. Contrôle : vues à 35, 50 et 90 degrés, aucun bord droit.
- Livre du tank à 6,39 Mo pour 6 permis (29/12/2026) : planche de feu ajoutée sans repeser le tout. Contrôle : poids total du dossier après chaque ajout, 6 000 000 octets au plus.

## Demande 15 (29/12/2026)
« ok pourquoi pas »
- Répond à : deux versions de la même ville, la complète sur ordinateur (environ 150 Mo) et une allégée sur téléphone (images plus petites, 90 Mo au plus) ?
- Contrôle : poids réellement téléchargé pour un tour complet, mesuré dans chaque version : 150 Mo au plus sur ordinateur, 90 Mo au plus sur téléphone ; 15 Mo au plus avant de jouer dans les deux.
- Mêmes rues, mêmes immeubles, mêmes couleurs dans les deux versions : seule la taille des images change.
- Reflet précalculé cassé en éclats dans une flaque, vu en avançant (29/12/2026) : vérifié seulement de quelques points fixes. Contrôle : chaque flaque comparée à un vrai miroir, sous 3 angles et en avançant sur 2 m, aucun éclat.
- Allègement qui abîme des détails déjà acceptés : pains, tuiles, géraniums (29/12/2026). Contrôle : garder les vues acceptées et comparer les mêmes cadrages avant de livrer.
- Poids avant de jouer compté trop bas, ciel et photos oubliés (29/12/2026). Contrôle : additionner tous les fichiers réellement téléchargés, page et outils compris.
- Pièce tombée au sol qui tourne avec le tank (29/12/2026) : elle restait attachée à la caisse. Contrôle : avancer le tank de 5 m et le tourner de 90 degrés, chaque pièce au sol bouge de 0 m.
- Coin carré et flammes isolées sur la tourelle (30/12/2026) : défaut pâle de la planche renforcé par les couleurs, pied en demi-cercle, nappes traversant la tourelle. Contrôle : feu agrandi 2,5 fois à 3 hauteurs et 5 instants, ni bord droit ni morceau isolé.

## Demande 16 (30/12/2026)
« bah si tu peux lancer la ville entière quand tu en auras besoin, ceela devrat etre aussi bon »
- Répond à : « Je ne lancerai pas la ville entière sans votre avis sur ces quatre modèles. » Donc : la ville entière peut être lancée sans attendre son avis.
- Inchangé : les quatre immeubles modèles passent d'abord le contrôle d'un agent neuf ; essai du calcul sur un seul immeuble avant la ville ; carte Colab seulement si elle est libre, jamais arrêter celle d'une autre session.
- Reflets de flaques par recherche de distance, point par point : cassures restantes après deux tours (30/12/2026). On passe à la correction par boîte (façades planes), continue. Contrôle : flaque agrandie 2 fois, 3 angles, aucun escalier ni éclat.
- Définition d'un contrôle changée par le créateur après un échec (conduite, 30/12/2026). Contrôle : le contrôleur rejoue avec la définition écrite dans la fiche ; tout écart est dit au commanditaire.
- Conduite, 30/12/2026 : le canon tourné de côté accroche un lampadaire et arrête le tank net (69 cas sur 160). Cause : canon solide sans effacement de la tourelle. Contrôle : 160 passages à 25 km/h, regard à 75 degrés, 0 perte de plus de 7 km/h en un soixantième de seconde.
- Conduite, 30/12/2026 : la caméra saute jusqu'à 5,2 m quand on balaie la vue. Cause : rapprochement sans anticipation. Contrôle : balayage sur le circuit, aucun saut de plus de 0,5 m entre deux images.
- Conduite, 30/12/2026 : objets effacés à moitié devant la caméra (poutres, volets, lierre et tronc d'arbre qui flottent), et guirlande qui barre le tank à l'arrêt. Cause : l'effacement visait des boîtes de 4 m au plus, sans savoir à quel objet elles appartiennent, et ne regardait que le centre du tank. Contrôle : `controle-groupes.cjs`, 0 groupe nommé effacé en partie (plus de 5 % de ses triangles dessinés, fondu terminé) et 0 objet autonome entre la caméra et le tank non effacé plus de 0,5 s à l'arrêt. Renforcé le même jour : la caméra traversait encore des jardinières et des poutres restées dessinées, car seuls les objets à effacer étaient mesurés, et par leurs boîtes. La mesure se fait sur les triangles de tout ce qui est dessiné, effaçable ou non : `traverse.mjs`, deux graines dont une nouvelle, 0 traversée et 0 image à moins de 12 cm de l'objectif.
- Deux versions de Three.js dans le même jeu (30/12/2026) : tank et conduite faits en 0.188, ville en 0.180 ; la ville ne s'affiche pas en 0.188 (iblIrradiance inconnu). Cause : chaque agent a pris la version de son dossier. Contrôle : une seule version, écrite dans REGLES.md, et chaque partie ouverte avec elle sans aucune erreur de page. Version du jeu : 0.188.0.
- Vitres fêlées en toiles d'araignée, étoiles blanches de loin (30/12/2026) : trait trop épais, jamais regardé à 35 m. Contrôle : chaque salissure ou fêlure regardée à 5, 20 et 40 m ; de loin, jamais plus claire que la façade.
- Changement de détail mesuré d'un seul côté : 0,19 % annoncés, 1,22 % trouvés vus de l'ouest (30/12/2026). Contrôle : mesurer par trois côtés et garder le pire.
- Trame de points qui reste figée si le tank s'arrête pendant le changement de détail (30/12/2026) : fondu lié à la distance. Contrôle : arrêt d'une seconde à 31 m, aucune trame après 0,3 s.
- Seuil de lumière de A1 remplacé par 8 au lieu des 12 de la fiche (30/12/2026). Contrôle : recopier le seuil de la fiche, jamais de mémoire.
- Pire côté du changement de détail mal choisi (30/12/2026) : A1 annoncé à 0,18 % à 76 m, trouvé à 0,67 % depuis la rue des ruines, car les points de mesure étaient choisis à la main et l'un d'eux cachait l'immeuble. Contrôle : tour complet tous les 15 degrés, immeuble non caché, pire valeur gardée.
- Version téléphone (images en 512) fausse depuis le début, sols trop clairs et rouille noire (30/12/2026) : toutes les images montrées et contrôlées étaient en 1024. Contrôle : à chaque livraison, quatre vues en 512 contre 1024, écart moyen de 1 sur 255 au plus.

## Demande 17 (30/12/2026)
« Q23 OUI »
- Répond à : « acceptes-tu la lumière allégée, montrée sur les trois images, pour toute la ville ? »
- L'accord porte sur le réglage montré : écart sous 3 sur 255, 46 % des points gardés sur A1 et 64 % sur R1. Il ne porte pas sur la réduction plus forte (32 % et 51 %) : pour celle-là, il faut lui redemander avec des images.
- Contrôle, à chaque lot : part des points gardés notée ; à 6 m, points de l'image changés de plus de 8 sur 255 : 7,8 % au plus, la valeur de R1. Un lot qui dépasse reçoit un réglage plus serré, jamais un seuil plus large.
  - Exception accordée le 31/12/2026, réponse mot pour mot : « Q29 oui ». Question posée : accepter la lumière allégée des six maisons V2 à V7 (V2 10,26 ; V3 10,04 ; V4 9,94 ; V5 9,17 ; V6 11,04 ; V7 10,98 %). Elle ne vaut que pour ces six maisons, 11,04 % au plus ; ailleurs la limite reste 7,8 %.

## Demande 18 (30/12/2026)
« tu peux déjà regarder pour les effets sonores de roulement de tank, de tir, explosions etc » (coquilles corrigées)
- Bruits d'origine en licence libre CC0, licence relue sur la page de chaque son, auteurs dans `conduite/sons/CREDITS.txt`.

## Demande 19 (30/12/2026)
« Q25 moteur gros camion, chenille cliquetis court, tourelle mécanique, canon profond, obus et culasse, explosion et débris, mur qui tombe, choc lourd, tir au loin. Aucune voix car inutile » (coquilles corrigées)
- Ces neuf bruits et eux seuls. Aucune voix dans le jeu : ni chef de char, ni messages radio.
- Branchés dans l'essai de conduite : moteur, chenilles, tourelle, tir, rechargement, explosion à l'impact, tir au loin. En attente de la destruction et de l'ennemi : mur qui tombe, choc lourd.
- Contrôle : au toucher de « Jouer » les sons partent ; à l'arrêt chenilles et tourelle à 0 ; le tir est suivi d'une explosion si l'obus touche, et de la culasse qui finit quand le canon est prêt (5 s) ; bouton « Son » ; silence page cachée ; 0 erreur ; la conduite ne change pas.

## Demande 20 (31/12/2026)
« Q31 oui. Termine le jeu de tank, en priorité »
- « Q31 oui » : l'essai du MetaHuman en entier est mis de côté jusqu'à ce qu'un projet en ait besoin.
- Le jeu de tanks passe avant tout autre chantier. Deux travaux de front : la ville (rue pilote, puis les autres quartiers) et le combat (`FICHE-COMBAT.md`), dans des dossiers séparés.

## Demande 25 (01/01/2027)
« vue libre. et mets une direction assistée pour pouvoir tourner plus rapidement dans les virages car à pleine vitesse j'arrive toujours dans le mur d'en face. C'est un jeu d'arcade, de tir et pas un jeu où on doit apprendre à manœuvrer un tank. Éventuellement, si ce n'est pas trop lourd, fais intervenir aux grandes étapes un agent d'arcade pour qu'il évalue la jouabilité et le côté arcade justement et retour au créateur sur ce qui ne va pas. En gros mini gauntlet loop sur ce côté arcade, jouabilité et plaisir de jeu » (coquilles corrigées)
- Q42 tranchée : vue libre au démarrage.
- Direction assistée : `conduite/assiste.js`. Mesure : joueur simulé au clavier seul, pied au plancher, qui appuie trop tôt ou trop tard (`conduite/joueur-arcade.mjs`).
- À chaque grande étape : un agent « arcade » neuf juge jouabilité et plaisir, puis retour au créateur. Petite boucle, peu de tours.

### Erreur à ne pas refaire
- « à pleine vitesse j'arrive toujours dans le mur d'en face » (01/01/2027) : le contrôle permettait 14 m d'élan dans un virage, en terrain vide, alors que les rues font environ 8 m de large. Contrôle : le joueur simulé fait les tours dans la vraie ville, au clavier seul ; il doit refuser l'ancienne conduite.

## Demande 26 (01/01/2027)
« désolé je t'ai dit une erreur, la direction assistée oui, mais cela fonctionne déjà bien, je n'avais pas compris qu'il fallait orienter le point blanc pour me diriger plus facilement. et à bien y réfléchir démarrage plutôt sur vue suit, peut-être plus pratique » (coquilles corrigées)
- Démarrage sur « Vue : suit » (remplace Q42 ci-dessus). La direction assistée reste.
- Il faut dire au joueur, dès l'accueil, que le tank va vers le point blanc.

## Demande 27 (01/01/2027)
« q43 j'aime pas comme le tank anticipe le virage. garde comme avant il faut juste que le virage puisse être un peu plus serré » (coquilles corrigées)
- Le guide automatique (`assiste.js`) est retiré des deux jeux : plus aucun freinage ni virage décidé par le jeu avant le joueur. Remplace la « direction assistée » des demandes 25 et 26.
- La conduite redevient celle d'avant (version 7633ab7), avec un virage un peu plus serré. Rien d'autre ne change dans la conduite.
- Démarrage sur « Vue : suit » et aide du point blanc : gardés (demande 26).
- Le nombre de tanks (question 43) n'est pas tranché par cette réponse.

### Erreur à ne pas refaire
- « j'aime pas comme le tank anticipe le virage » (01/01/2027) : un pilote automatique a été ajouté pour tenir un contrôle simulé (tours sans choc), et étendu aux deux jeux sans essai par le joueur. Contrôle : sans appui de côté, le tank lancé va tout droit, 0 degré de virage et 0 freinage devant un mur ou un coin de rue ; la version avec guide doit être refusée. Toute aide qui agit à la place du joueur se montre d'abord sur un seul jeu.

## Demande 28 (01/01/2027)
« q43 5 tanks pour le moment car j'ai peur que l'aire soit trop petite » (coquilles corrigées)
- Q43 tranchée : 5 tanks à détruire, 2 vivants au plus, comme aujourd'hui. « Pour le moment » : à reposer quand la ville entière sera jouable.
