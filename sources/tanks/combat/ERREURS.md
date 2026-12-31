# Erreurs trouvées pendant le combat

| Erreur | Cause | Contrôle |
|---|---|---|
| Le pilote des essais restait immobile sans tirer jusqu'à la fin (graine 1, normal) | Canon arrêté par la statue de la place ; le tank attendait sur place un canon qui ne pouvait pas tourner (l'ennemi avait la même règle, corrigée aussi) | Canon gêné plus d'une demi-seconde : le tank roule encore 1,5 s. `essai-court.mjs parties` |
| Enfoncement de 13 cm entre deux tanks (graine 2), faux | La mesure ajoutait un demi-disque au bout du tube, que la physique n'a pas | Mesure refaite sur la largeur du tube |
| À la 99e seconde de jeu, les effets jamais servis se seraient déclenchés sans position (vu en relisant le code, pas pendant une partie) | Heure de départ « 99 » prise pour « jamais » | Heure infinie ; deux parties complètes dans la page, 112 et 141 s, 0 erreur |
| Radar affiché en haut à gauche, sur la vie | La règle des images plein écran (`inset:0`) l'emportait | `inset:auto` ; `essai-page.cjs tactile` vérifie qu'aucun élément n'en couvre un autre |
