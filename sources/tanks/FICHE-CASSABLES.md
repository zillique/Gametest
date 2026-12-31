# Fiche : étendre la casse à tout le décor

Accord du 31/12/2026, question 38 (« La chute du lampadaire vous convient-elle, pour que je l'étende aux autres lampadaires, puis aux autres objets ? »), mot pour mot : « q38 oui ».
Règle de départ : `FICHE-COMBAT.md`, « Destruction du décor ». Modèle accepté : `FICHE-LAMPADAIRE.md` (mouvement, lampe, ombre, son : ne plus les changer). Fait dans `combat/`, sur la maquette, après l'étape 4 (tanks allégés). Comptes lus dans `combat/cassables.js` et le plan le 31/12.

## Lots, dans cet ordre
Chaque lot : un objet pilote par famille nouvelle, puis la famille, puis les contrôles. Le suivant ne part qu'après.

| Lot | Objets | Cassé par | Mouvement | Ce qui reste |
|---|---|---|---|---|
| A | 11 lampadaires modernes, puis 9 lanternes (4,1 m), puis 4 cassés (déjà penchés) : un pilote et des mesures par modèle | tank à plus de 8 km/h, obus | celui du pilote accepté | couché, moignon |
| B | 3 feux, clôtures 3 et 4 seulement (rang dans le plan, à partir de 0), un solide par travée de 3 m au plus | idem | feu : même chute que le lampadaire ; clôture : par travées, couchée dans le sens du choc | couchés, aplatis si le tank passe |
| C | 5 scooters, 3 bancs, 3 tables, 5 distributeurs, 24 étals | idem | bascule ou glisse selon sa forme ; étal et table en 3 à 6 morceaux (toile, plateau, pieds) | morceaux au sol |
| D | 15 voitures | tank à plus de 8 km/h : écrasée ; obus : brûle, reste solide et écrasable, 2 feux au plus, dans les 6 appels de feu du combat | relief de 0,30 m au plus ajouté à la hauteur du sol, pentes douces, tôle aplatie sous leur passage, vitres éclatées | tôle aplatie, ou brûlée |
| E | 2 abribus, 3 tas de sacs, 3 blocs de béton | tank à plus de 8 km/h, obus | verre et toit de l'abribus, sacs et bloc en 4 à 8 morceaux | morceaux au sol |
| F | 4 à 6 pans de mur neufs devant les ruines, à 1 m au moins du passage | obus, tank à plus de 8 km/h | écroulement en 1,5 s, 12 à 20 morceaux, poussière, son `mur` | tas franchissable |

Restent solides : immeubles, arbres, statue, fontaine, hérissons, gravats, piles et ponts, rempart, les 11 autres clôtures (0 et 1 ouvrent sur le chantier, 5 et 9 sur rien, 2, 6, 7, 8, 10, 11 et 12 laisseraient passer obus et vue entre les immeubles). Liste imprimée, chaque refus avec sa raison.

## À corriger avant le lot A
- Lampadaires 0 (3 essais sur 53) et 1 (2 sur 49) finissent penchés contre un mur : 0 demandé.
- L'image de 79 ms vue une fois sans carte : trouver sa cause, ou la mesurer sur une vraie carte.

- Numéro fixe de chaque cassable = liste et rang dans `plan.json`, comme `plan` dans `cassables_rue.json` (aujourd'hui le numéro suit une liste filtrée : il glisserait à chaque ajout).
- `chutes.json` pour les 24 lampadaires et les 3 feux.

Avant B, D et E : un numéro de dessin à chaque cassable (il manque à 15 voitures, 3 blocs, 3 sacs et aux clôtures) ; contrôle : exactement un par objet.
Avant F : écrire `combat/cassables.json` (place et taille des pans), puis refaire la boucle et les parties simulées.

## Dessin
- La pièce mobile est faite avec les triangles de l'objet du décor, à la même place, à la même image. L'objet debout reste celui du décor : aucun appel de plus tant que rien n'est cassé.
- Une forme commune à toutes les pièces, jamais un maillage par objet : toutes les pièces mobiles et tombées dans 2 appels au plus (image), 1 de plus pour les ombres. Rien n'est créé en jeu : tout est prévu au chargement.
- 60 morceaux mobiles à la fois au plus. Au-delà, les plus anciens déjà au sol s'arrêtent sur place. Retrait seulement hors champ ou à plus de 40 m.
- Ombre : même aspect que le pilote, autre méthode. Une seule carte d'ombre nue, sans aucun cassable, pour toute la ville ; chaque zone est recopiée d'elle, puis tous les cassables de la zone, debout ou tombés, y sont redessinés. Au plus 3 zones d'ombre recalculées par image ; un objet immobile ne recalcule rien.
- Halos peints au sol et reflets fixes : non recalculés (limite dite à l'utilisateur).
- Aucun son nouveau ni changé : `blindage` (choc lourd), `mur`, `explosion` déjà acceptés.
- La règle doit marcher avec la vraie ville : même forme de liste que `etape2/cassables_rue.json` (numéro, nom, place, boîte).

## Contrôles et seuils
| Contrôle | Seuil |
|---|---|
| Chaque cassable cassé une fois par le tank, une fois par obus | tous ; ensuite passage, obus et vue libres au même pas |
| Boucle entière roulable avec tout cassé, épaves comprises | oui |
| Lampadaires et feux : couchés, dans tous les sens essayés (36 par objet) | 100 % |
| Position finale : rien sous le sol (-5 cm), rien au-dessus de 50 cm (distributeur : 75 cm, aplati sous le tank ; voiture : 0,30 m sous les chenilles ; tas de mur : roulable) | tous |
| Morceau enfoncé dans un mur | 5 cm au plus |
| Échange debout / pièce : points changés de plus de 24 sur 255 en 640 x 480 | 60 au plus, chaque famille |
| Durée du mouvement | lampadaires et feux 0,5 à 2,5 s ; autres 0,2 à 2,5 s ; mur 1,5 s |
| Vitesse du tank | objet léger : perte 0 ; voiture, abribus, sacs : 20 % au plus ; bloc et mur : 40 % au plus ; aucun saut de plus de 3 cm par pas |
| Appels et triangles ajoutés au pire | 3 appels, 35 000 triangles à l'écran, ombre comprise (un étal en compte 2 424) ; rien de dessiné hors champ ; budget total du combat inchangé (45 appels, 80 000 triangles) |
| Formes, images, matières créées en jeu | 0 |
| Calcul du combat | 3 ms en moyenne, 8 au 99e centile, 12 au pire |
| Poids ajouté, tout compris | 0,2 Mo |
| Parties simulées (60 par niveau) | seuils de `FICHE-COMBAT.md`, inchangés ; ennemis coincés 0 |
| Rejouer | tout revient debout, même partie avec la même graine |
| Images par seconde sur T4 | pas moins qu'avant le lot (ordre des essais alterné) |
| Fautes volontaires | une par contrôle, toutes refusées |

Seuils nouveaux (enfoncement, 35 000 triangles, 0,2 Mo, 20 et 40 %, 3 zones d'ombre, durées) : les miens. Relue par un agent neuf le 31/12 : 12 points, tous intégrés ; les triangles sont passés de 12 000 à 35 000, le premier chiffre étant impossible (12 étals visibles).

## Ce qui lui est montré
Une vidéo par lot qui apporte un mouvement nouveau (B à F), 10 à 20 s, vue du joueur. Publication après le contrôle d'un agent neuf ; le lot A peut être publié seul.
