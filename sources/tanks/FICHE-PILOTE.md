# Fiche du morceau pilote : un carrefour

**But** : vérifier l'hypothèse. Un décor très détaillé, dont la lumière est calculée d'avance, tourne-t-il bien sur son téléphone quand seuls les tanks sont calculés en direct ? Et est-ce assez beau ?

## Décor (fixe, précalculé)
- **Lieu** : un carrefour de ville imaginaire, 150 m sur 150 m environ avec sa rue de ceinture (voir « La boucle » dans `PLAN-VILLE.md`), vidé par la guerre, fin d'après-midi après la pluie. Quatre rues sans rien en commun, décrites dans `PLAN-VILLE.md` : avenue des tours au nord, rue des néons à l'est, vieille ville au sud, zone détruite à l'ouest.
- **Immeubles** : 24 au moins dans les rues, plus la ceinture (pièces et matières déjà faites, aucune matière nouvelle), 3 par côté de rue, 4 modèles au moins par rue. Fabriqués avec 4 jeux de pièces, un par quartier (murs, fenêtres, balcons, toits), assemblés autrement à chaque fois. 24 matières au plus, en 1024. Détail fin jusqu'au 4e étage, plus simple au-dessus. Fenêtres en creux de 15 cm au moins, corniches, balcons, enseignes inventées, pièces visibles dans les immeubles éventrés. Couleurs de `PLAN-VILLE.md`, jamais deux voisins identiques.
- **Place centrale** : 20 m, statue abîmée, rail de tram.
- **Sol** : bitume, pavés, trottoirs, bordures de 12 cm, traces de chenilles, plaques, gravats, flaques.
- **Objets** : 8 voitures garées dont 3 épaves, réverbères, feux, abribus, bancs, sacs de sable, barrages antichars, câbles, arbres, un mât radar qui tourne sur un toit (mobile, comme les objets cassables : exclus des ombres et reflets précalculés, ombre calculée en direct).
- **Matières** : photographiées, libres de droits (CC0) : couleur, rugosité et relief sur chaque grande surface.

## Lumière
- Soleil chaud, 25 à 35 degrés, venant du sud légèrement ouest, au-dessus de la vieille ville, qui est basse : il éclaire la place et l'avenue des tours, la rue des néons reste dans l'ombre. Vérifié sur la maquette avant le grand calcul. Lumière des néons calculée d'avance elle aussi. Soleil effacé du ciel photographié, pour ne pas compter deux fois.
- Calculé d'avance avec Blender (Cycles) : lumière qui rebondit, ombres du soleil **rangées à part**, coins sombres. L'ombre à part permet au tank de porter la sienne sans assombrir deux fois. Une carte fixe des ombres du soleil assombrit aussi les tanks qui passent derrière un immeuble.
- Grille de points de lumière pour éclairer les objets mobiles selon l'endroit.
- Reflets des flaques et des vitres : images calculées d'avance au centre de chaque groupe de flaques, corrigées selon la position. Essai sur une flaque d'abord ; si c'est laid, miroir en direct d'un décor simplifié, et le dire. Seuls les tanks sont ajoutés en direct.

## Mobile (calculé en direct)
- **Tank du joueur** : char moderne inventé, 7 m, kaki usé ; caisse en plaques, tourelle, canon, 7 roues par côté, chenilles dont les maillons défilent, trappes, phares, antennes, boue. Dessin propre, sans marque ni insigne réel.
- **Ombres et reflets sur les tanks** : peinture mate un peu satinée, métal nu et brillant aux arêtes usées, sur le canon et les chenilles, optiques en verre, gouttes et traces d'eau. Le tank reflète la rue où il se trouve (images calculées d'avance, fondues en passant d'une rue à l'autre) : verre bleuté sur l'avenue, ocre dans la vieille ville, rose et turquoise sous les néons. Ombre du canon sur la caisse et de la tourelle sur le pont, ombres d'immeubles, d'arbres et de câbles qui glissent sur lui. Lueur du tir sur le canon et sur le sol.
- **Vue rapprochée** : la caméra peut tourner autour du tank et s'en approcher, pour regarder ces détails.
- **Un tank ennemi**, sable et camouflage, qui patrouille et tire.
- **Simulation** : masse de 45 tonnes, inertie, rotation sur place, 45 km/h au plus, caisse qui penche au freinage, recul au tir, tourelle qui tourne moins vite que la visée, obus avec chute, rechargement de 5 s. Blindage plus épais devant que derrière : ricochet possible de face. Trois états : intact, chenille cassée (immobile), détruit (explosion, tourelle projetée, épave qui fume).
- **Partie** : les trois états valent pour les deux tanks. Ennemi détruit : gagné ; joueur détruit : perdu ; puis Recommencer. La caméra ne traverse pas les murs. Sons libres de droits ou calculés : moteur, chenilles, tir, explosion.
- **Radar** : écran rond en coin, balayage, ennemis en points rouges, cachés s'ils sont derrière un immeuble depuis plus de 3 secondes.
- **Effets** : flamme, fumée, poussière des chenilles, étincelles, impacts qui restent sur les murs.
- **Objets cassables** : voitures écrasées, réverbère qui tombe, barrière.

## Commandes
Pouce gauche : avancer et tourner. Pouce droit : viser. Gros bouton de tir, bouton de visée rapprochée. Sur ordinateur (demande n° 13) : flèches du clavier pour diriger le tank (haut avance, bas recule, gauche et droite tournent la caisse, sur place aussi) ; la souris oriente la tourelle et le canon, indépendamment de la caisse. Ajouts de ma part : clic gauche ou espace pour tirer, clic droit pour la visée rapprochée, molette pour la distance, ZQSD en double des flèches. Bouton Recommencer, bouton Son.

## La preuve
- Un bouton « Précalculé / Calculé en direct ». Même décor, mêmes matières, même finesse d'image, qualité automatique coupée. « En direct » recalcule à chaque image les ombres de tout le décor et les reflets ; la lumière qui rebondit y est remplacée par une lumière simple, et c'est écrit à l'écran.
- Trajet automatique de 20 s, dans l'ordre A, B, B, A, 5 premières secondes ignorées. Afficher les images par seconde, les 5 % d'images les plus lentes, et la durée de 100 images calculées hors écran (l'écran plafonne et cacherait l'écart).
- Hypothèse retenue si le précalculé tient 30 images par seconde, coûte au moins 30 % de moins, et si lui le trouve plus beau.

## Ordre de fabrication
1. **Maquette** des quatre rues : faite, rues et couleurs acceptées. **1 bis** : ajout de la boucle, contrôlée par calcul et par un tour complet filmé.
2. **Un immeuble fini par quartier et une flaque**, avec la lumière calculée d'avance, et le tank fini : essai technique, images montrées.
3. **Les quatre rues finies et la ceinture en version simple mais roulable**, tank pilotable, tourelle et canon dirigés, bouton de comparaison : essai sur son téléphone, son avis. Finition de la ceinture ensuite.
4. **Ennemi, tir, destruction, radar, casse** : second essai.
Le pilote montre quatre quartiers sur huit et un seul ennemi. Le reste vient après son avis.

## Livraison
- Un seul lien à partager, connexion nécessaire. Carrefour et boucle : 90 Mo au plus, 15 Mo avant de pouvoir jouer. Écran de chargement ; images légères d'abord, fines ensuite en fondu.
- Page légère : `jeux/tanks/index.html`. Décor : `jeux/tanks/monde/carrefour/`. Fabrication : `sources/tanks/`.
