# Gametest : règles de rangement

But : mettre en ligne des jeux et des scènes 3D pour les essayer et les partager par un simple lien.
Adresse : https://zillique.github.io/Gametest/ . Le dépôt est PUBLIC, tout ce qui y est envoyé est visible par tous.

## Où ranger
- `<nom>/` à la racine : un dossier par jeu ou par scène, nom court, car il fait le lien à partager (« oui des liens courts c'est mieux », 29/12/2026). Exemple : `dauphin/`.
- `jeux/` et `scenes/` : anciennes adresses, seulement de petites pages qui renvoient vers les nouvelles. Ne rien y ajouter d'autre, ne pas les supprimer.
- Dans chaque dossier : `index.html` (la page) et `apercu.jpg` (image, 640 px de large).
- `<nom>/monde/` : pour un gros jeu, son décor précalculé, découpé en morceaux chargés au fur et à mesure (`monde/<zone>/<morceau>`), avec une liste `monde/liste.json`. Adresses relatives seulement.
- `catalogue.json` : liste de tout ce qui est en ligne. La page d'accueil est fabriquée à partir de ce fichier, ne pas la modifier à la main.
- `outils/` : programmes du dépôt. `sources/` : fabrication des jeux sans dépôt propre (règles, fiches, état, programmes).
- Noms en minuscules, sans accent ni espace, avec des tirets.

## Pour ajouter une page
1. Créer son dossier, y mettre `index.html` et `apercu.jpg`.
2. L'ajouter à `catalogue.json`, avec un fichier de crédits (licences des modèles, matières et sons).
3. Lancer `python3 outils/accueil.py` : il doit afficher `OK`.
4. Envoyer sur `main`, attendre la mise en ligne, puis ouvrir le lien public et vérifier que la page démarre sans erreur.

## À respecter
- Rien de privé, de médical ni de client, aucun nom, e-mail, mot de passe ni clé.
- Ne jamais renommer ni déplacer un dossier déjà partagé sans laisser à l'ancienne adresse une page de renvoi : son lien ne marcherait plus.
- Aucun fichier de plus de 50 Mo, moins de 900 Mo en tout (contrôlé par `outils/accueil.py`).
- Les programmes de fabrication restent dans le dépôt du projet ; à défaut de dépôt propre, dans `sources/<nom-du-jeu>/` (public aussi : rien de privé).
- Ne pas toucher au dossier d'un autre jeu. Jamais d'envoi forcé.

## Erreurs à ne pas refaire
(aucune pour l'instant : une ligne par erreur, sa cause, le contrôle qui la trouve, la date)
