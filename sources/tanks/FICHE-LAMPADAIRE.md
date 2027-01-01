# Fiche : lampadaire cassable (pilote)

Un seul : le numéro 5 (7,6 ; -41), à droite de l'avenue, au soleil. `?pilote=0..5` en essaie un autre. Les 23 autres gardent l'ancien effacement en 0,25 s.

**Formes.** La copie est faite avec les triangles du lampadaire de la ville, coupés en dents à 30 cm du sol : moignon, fût avec bras et lampe, toile, 8 éclats de verre. 196 triangles, une forme, une matière, créées au chargement.
**Déclenchement.** Tank à plus de 8 km/h, ou obus. À la même image : la ville cache le sien par son numéro, la copie le remplace, il n'arrête plus ni tank, ni obus, ni vue.
**Mouvement.** Chute d'un poteau rigide autour de son pied (gravité 9,81), départ selon la vitesse du choc, un rebond (24 %), le bras se met à plat, la toile suit avec retard. Le tank pousse le pied, 8 m au plus. La hauteur, les murs, les voitures et les autres tanks l'arrêtent. Couché, il ne bouge plus ; un tank qui passe dessus l'aplatit.
**Sens.** Celui du choc. Si un mur ou une voiture occupe la place, la direction libre la plus proche, par pas de 10 degrés, 90 au plus ; lue dans `chutes.json`, calculé d'avance. S'il se bloque quand même contre un mur, il cherche une seconde fois, dans tous les sens.
**Lampe.** Tremble 0,14 s, puis noire. Le halo peint au sol et les reflets fixes ne sont pas recalculés.
**Ombre.** Vive pendant la chute, gardée une fois couché.
**Son.** « Choc lourd » au choc (0,8) et au sol (0,45). Aucun son ajouté ni changé.
**Coût.** Pendant la chute : +2 appels, +392 triangles (image et ombre). Couché : +1 appel, +196 triangles, aucun calcul d'ombre. Mémoire de la carte graphique : 64 Mo pour la copie de la carte d'ombre sans aucun objet cassable (4096 x 4096 points, 4 octets), une seule pour toute la ville, quel que soit le nombre de lampadaires.

| Contrôle | Seuil |
|---|---|
| Place libre : écart avec le sens du choc | 2 degrés |
| Place prise : écart choisi au choc | 90 degrés |
| Fin : couché, rien sous le sol (-5 cm), rien au-dessus de 50 cm | tous |
| Durée de la chute | 0,5 à 2,5 s |
| Immobile | 6 s |
| Fût dans le tank qui pousse | 35 cm |
| Fût et bras dans le canon du tank qui pousse, canon dans 12 directions | 0 (1 cm de mesure) |
| Saut du fût poussé par le canon | 10 degrés par pas |
| Tir dévié alors que la chute droite finit bien | 0 |
| Sur le sol dessiné : hauteur, puis jour sous le fût | 50 cm, 5 cm |
| Pire pas de calcul, lampadaires compris | 12 ms |
| Échange : points changés de plus de 24 sur 255, en 640 x 480 | 60 |
| Lampe 0,25 s après : écart avec la lampe noire | 0 point |
| Formes, images, matières créées en jeu | 0 |
| Appels et triangles ajoutés | 2 et 600 |

Ces seuils sont les miens : la fiche de combat n'en donne pas pour ce mouvement.

`node combat/controles-lampadaire.mjs` (sans image, 10 s), `node combat/essai-lampadaire.cjs [dossier] [numéro] [beau]` (page), `node combat/essais_fautifs_lampadaire.mjs [page]` (24 et 11 fautes). Après un changement de `chute.js`, du plan ou des obstacles : `node combat/prepare-chutes.mjs` (11 s).
