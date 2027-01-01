# Lot A, lampadaires : reprise (arrêt du 01/01/2027)

**Ne pas rapporter `chute.js` ni `chutes.json` : ils sont encore cassés.** Plus aucun fût ne reste debout une fois le tank parti, mais le fût traverse de nouveau parfois le canon. Le `chute.js` du dépôt reste le meilleur pour le canon. `controles-lampadaire.mjs` est bon à prendre quand `chute.js` le sera : avant, il ne fera que montrer plus de lignes FAUX.

Base : `sources/tanks` au commit 5f6fe7f, `combat/chute.js` inchangé au commit 9ff3e36. Rien n'a été écrit dans le dépôt.

## Fait
- `chute.js`, « secours » (`listeSecours`, `bonne`, `trajet`, `cherchePose`, `enSecours`, `malCouche`) : pas couché 1,5 s après le choc, coincé ou mal couché, le fût glisse en 0,25 à 0,9 s vers la pose couchée libre la plus proche. Elle est cherchée pendant le jeu, 40 essais par pas, et non lue dans `chutes.json` : la table ne vaut que pour un pied resté en place, or le tank le pousse de plusieurs mètres. L'ancienne recherche `vers()` est retirée. Aucun changement dans `jeu.js` : le secours ajoute un choc, qui fait déjà la poussière.
- `chutes.json` refait avec ce `chute.js` : 17 cases changées (10, 11, 17, 19).
- `controles-lampadaire.mjs` : nouveau contrôle `depart` (30 chocs par lampadaire, le tank s'arrête, roule ou recule, puis s'en va ; 4 : un choc suffit, il n'y a pas de place) ; les deux durées de chute affichées et jugées, avec et sans le temps passé sur le canon, seuils inchangés.

## Mesuré (contrôle complet sur les 24, après le dernier changement : `controle-t1/`, lignes FAUX dans `FAUX.txt`)
- Tenu : tank reparti, 0 fût debout sur 691 chocs, et 0 mal posé. L'ancien `chute.js` est refusé (3 sur 30 au lampadaire 9).
- NON TENU : 54 lignes FAUX sur 19 lampadaires (38 sur 15 avant, mais avec deux contrôles de moins par lampadaire et une durée plus indulgente).
  - Fût dans le canon : 18 chocs sur 2286, jusqu'à 25 cm (1, 3, 5, 6, 10, 12, 13, 16, 18, 20). C'était 0 avant : défaut créé par le secours.
  - Fût dans la caisse : 12 et 13 à 76 cm, 23 à 48 (inchangés), 15 à 1,71 m (nouveau). 3 et 10 sont réglés.
  - Fin dans un mur : 16 (77 cm), 23 (41), 10 (38), 5 (12), 14 (10), 0 (7), 1 (7).
  - Durée totale, canon compris : 1 (3,12 s), 6 (3,03), 7 (2,75), 20 (2,63) ; 10 a des chutes sans fin comptée 99 s.
  - Calcul : pire pas 23,7 ms au lampadaire 23, 15,7 au 3 (machine chargée, sans carte).
- Accepté si noté : sauts jusqu'à 13,8 degrés (0, 11, 13), 4, 9 à 110 degrés.
- 21 : durée « 0,50 » refusée pour un arrondi ; comparer à 0,495 ou mesurer pourquoi la chute est si courte.

## Pas fait
- Corriger les défauts ci-dessus, page, fautes volontaires (nouvelles et anciennes), parties, lignes dans `ERREURS.md`, fiche.
- `essais_fautifs_lampadaire.mjs` : les fautes qui visent du texte supprimé (`vers`, durée) sont à relire ; en ajouter une pour `depart` et une pour la durée totale.

## Pistes, non vérifiées
1. Canon : pendant le secours, si le canon avance dans le fût, le secours attend sur place (`S.bloque`) et le canon le traverse. Il faudrait appeler `canonPousse` à ce moment, puis chercher une autre pose.
2. Caisse, lampadaire 15 : le trajet est essayé avec le tank immobile. Prévoir sa place 0,3 à 0,5 s plus loin.
3. Fin dans un mur : `malCouche` n'est appelé qu'au repos, sauf si le canon touche encore (`!tient(av1)`), et 4 fois au plus. Regarder le 16 (tank de 52 -53) et le 10 (tank de -7 2).
4. 12 et 13, 76 cm : défaut d'avant le secours, pas encore étudié.

## Commandes
    N=<copie neuve>/combat   # combat et conduite copiés, le reste de sources/tanks en liens
    cp chute.js chutes.json controles-lampadaire.mjs $N/ ; cd $N
    export TROIS=<paquet three, avec build/three.module.js>
    node controles-lampadaire.mjs 9 depart          # 10 s
    DETAIL=1 node controles-lampadaire.mjs 16       # tout sur un lampadaire, 1 à 4 min
    node prepare-chutes.mjs > /tmp/c.json && cp /tmp/c.json chutes.json   # 3 min 20, après chaque changement de chute.js
    bash tous.sh <nom>                              # les 24, deux à la fois, 20 min environ ; corriger les chemins en tête

## Pièges
- Ne jamais écrire directement dans `chutes.json` avec `>` : le fichier serait vide pendant le calcul.
- Après chaque changement de `chute.js` : table, puis contrôle complet sur les 24, pas seulement la partie touchée.
- `OU=<n> node controles-lampadaire.mjs <rang> depart` montre le détail du choc n.
