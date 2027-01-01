# Fiche de l'agent « arcade »
Demande 25 : « C'est un jeu d'arcade, de tir et pas un jeu où on doit apprendre à manœuvrer un tank », « mini gauntlet loop sur ce côté arcade, jouabilité et plaisir de jeu », « si ce n'est pas trop lourd ».

**Quand** : à chaque grande étape (un lot de cassables, la ville réunie, la fin). **Combien** : 2 tours au plus par étape ; ensuite l'utilisateur tranche.
**Qui** : un agent neuf, qui n'a rien fabriqué, juge ; le créateur corrige ; le même agent relit.

## Ce qu'il regarde, note de 0 à 10 chacun
1. Prise en main : on joue bien en moins de 30 secondes, sans lire.
2. Conduite : tourner, freiner, repartir, sans jamais être puni.
3. Tir : viser, toucher, recharger ; le rythme donne envie de tirer encore.
4. Action : temps avant le premier ennemi, temps mort le plus long, durée d'une partie.
5. Récompense : ce qu'on voit et entend quand on touche, détruit, casse.
6. Difficulté : battu de façon juste, envie de rejouer.

## Règles
- Chaque reproche vient d'une mesure ou d'une image, et donne un changement précis (fichier, réglage, valeur avant, valeur proposée).
- Trois changements au plus par tour, les plus utiles d'abord.
- Ne touche pas à : l'aspect du tank, les sons, la liste des bruits, la direction assistée, la vue qui suit (déjà acceptés). Rien qui alourdisse l'image.
- Verdict : « ARCADE : OUI » si aucune note sous 7, sinon « NON ».
