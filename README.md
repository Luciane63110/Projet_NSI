# Rukato — Projet NSI

## Lancement
Installer Python 3, puis `python -m pip install -r requirements.txt` et `python main.py`. Ouvrir http://127.0.0.1:5000. Tests : `python tests.py`.

## Fonctionnalités
Catalogue, recherche et filtres, tris, pagination, inscription/connexion/déconnexion, notes uniques modifiables, moyennes et étoiles, commentaires datés, listes personnelles, modération et gestion du catalogue par administrateur. Pour créer un compte de démonstration administrateur, s’inscrire puis arrêter le serveur et passer uniquement sa colonne `admin` à `oui` dans le CSV des comptes.

## Structure
- main.py : routes Flask et sauvegarde du catalogue.
- logique.py : fonctions de calcul, tri et validation.
- Connexion.py : comptes et droits.
- Listes.py : favoris, à voir et vus.
- templates/ : pages HTML ; static/ : CSS.
- catalogue_anime.csv : id unique, informations, notes (dictionnaire JSON par pseudo), commentaires (liste JSON).
- utilisateurs_anime.csv : pseudo unique, empreinte du mot de passe, droits, compteurs.
- listes.csv : pseudo, id_anime, liste ; relie les comptes et les œuvres.

## Travail en binôme
Lucas : le main, le test, logique et une partie des templates

Alexande : l'autre partie des templates, le css, la connexion, la liste
