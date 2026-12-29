# Fiche de l'étape 2 : un immeuble fini par quartier, une flaque, la lumière

**But** : trouver le rendu final sur un petit morceau, « Réaliste et coloré », avant de l'étendre aux 70 immeubles. C'est aussi le premier vrai essai de la lumière calculée d'avance.

## Le morceau
La place et l'entrée des quatre rues, vues de la place : 4 immeubles proches de la place, un par quartier, finis (A1, N1, V1, R1 dans `plan.json`) ; le reste de la ville en maquette derrière. Formes, places et couleurs : `maquette/plan.json`, déjà accepté, à ne pas changer.

| Immeuble | Matières réelles | Détails à voir de près |
|---|---|---|
| **Tour** | verre teinté légèrement inégal, acier brossé, joints noirs | plafonds et stores derrière les vitres, traces de pluie, vitres fêlées |
| **Néons** | béton peint écaillé, tôle, carrelage, plastique lumineux | tubes de néon en relief avec fixations et fils, gouttières, climatiseurs, affiches arrachées |
| **Vieille ville** | enduit usé, poutres au vrai bois, tuiles, pierre | volets, fers forgés, mousse, coulures sous les fenêtres |
| **Zone détruite** | brique cassée, béton et fers tordus, plâtre, papier peint sale | épaisseur des murs et des planchers visible, suie, gravats qui correspondent aux trous |

- **Sol** : pavés de la place et bitume, bordures, plaques, traces de chenilles, une grande flaque qui touche deux quartiers.
- Couleurs de la maquette gardées, mais salies et mouillées, toujours vives : même couleur dominante que la maquette, côte à côte ; aucune surface unie de plus de 1 m sans variation visible.

## Lumière
- Calculée avec Blender (Cycles) : lumière qui rebondit et ciel dans une carte ; ombres du soleil dans une carte à part ; lumière des néons à part.
- Soleil de `plan.json`, effacé du ciel photographié. Essai sur un immeuble d'abord, durée notée, résultats sauvegardés après chaque carte.
- Images de reflets calculées au centre de la flaque et dans chaque rue. Points de lumière tous les 4 m pour le tank.
- Un tank simple provisoire roule dans la scène pour vérifier l'ombre qui glisse sur lui et ses reflets. Le vrai tank viendra ensuite.

## Seuils
| Point | Seuil |
|---|---|
| Matières | 24 au plus pour toute la ville, prises ici ; 2 images chacune : couleur ; relief et rugosité réunis |
| Finesse de la lumière | 12 points par mètre sur les façades, 25 au sol sur la place ; aucun carré ni bande visible à hauteur de jeu. Pour la ville ensuite : 12 points par mètre sous 15 m de haut, 4 au-dessus, 12 au sol des rues, rien sur les faces cachées |
| Poids du morceau, images compressées | 15 Mo au premier affichage (matières en 512), 35 Mo en tout |
| Mémoire des images du morceau | 110 Mo au plus, dont 67 de matières communes à toute la ville |
| Triangles à l'écran, ville comprise | 600 000 au plus, ombres et reflets compris ; lointain simplifié dès cette étape |
| Fuites | aucune ligne claire ou noire au pied des murs, dans les angles, sous les corniches |
| Ombre sur le tank | jamais plus sombre que l'ombre seule, à 2 niveaux sur 255 près |
| Reflet de la flaque | immeubles reflétés à leur place à 30 cm près au centre, 1 m au bord ; si ce n'est pas tenu après deux essais, miroir en direct d'un décor simplifié, et le dire |
| Temps d'image | mesuré avec et sans lumière précalculée, mêmes conditions |

## À corriger au passage dans la maquette
Rails tordus de la zone détruite (x -28 à -29, z 0) qui traversent le tank : les aplatir et les compter comme obstacles ; 60 cm libres au moins autour du tank rue des néons ; le tank suit cratères et bosses ; néons moins chargés ; ruines moins « jouet », portes et tableaux non répétés.

## À montrer
Les quatre immeubles vus de la place, un gros plan de chacun, la flaque, le tank au soleil puis à l'ombre, et un avant / après avec la maquette. En paysage et en portrait. Puis une vidéo de 20 s.
