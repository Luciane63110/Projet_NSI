import csv
import hashlib
from pathlib import Path
from datetime import date

# On cherche le CSV dans le même dossier que ce fichier Python.
FICHIER = Path(__file__).parent / 'utilisateurs_anime.csv'

# On garde ta fonction qui transforme le mot de passe en une empreinte.
def hash_password(mot_de_passe):
    return hashlib.sha256(mot_de_passe.encode()).hexdigest()


def connexion(pseudo, mot_de_passe):
    # On parcourt tous les comptes jusqu'à trouver le bon pseudo.
    with open(FICHIER, encoding='utf-8-sig', newline='') as f:
        for utilisateur in csv.DictReader(f, delimiter=';'):
            if utilisateur['pseudo'] == pseudo:
                if utilisateur['mot_de_passe'] == hash_password(mot_de_passe):
                    return True, 'Connexion réussie !'
                return False, 'Mot de passe incorrect.'
    return False, 'Pseudo incorrect.'


def inscription(pseudo, mot_de_passe):
    # On vérifie les informations avant de créer le compte.
    if not pseudo or len(mot_de_passe) < 8:
        return False, 'Pseudo obligatoire et mot de passe de 8 caractères minimum.'
    with open(FICHIER, encoding='utf-8-sig', newline='') as f:
        lecteur = csv.DictReader(f, delimiter=';')
        colonnes = lecteur.fieldnames
        for utilisateur in lecteur:
            if utilisateur['pseudo'] == pseudo:
                return False, 'Ce pseudo existe déjà.'
    # Le mode a ajoute une ligne sans effacer les anciens comptes.
    with open(FICHIER, 'a', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=colonnes, delimiter=';')
        writer.writerow({'pseudo': pseudo, 'mot_de_passe': hash_password(mot_de_passe),
                         'admin': 'non', 'activite': 'nouveau',
                         'date_inscription': date.today().isoformat(),
                         'nb_notes': 0, 'nb_commentaires': 0})
    return True, 'Compte créé !'
