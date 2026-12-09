import csv
import hashlib
from pathlib import Path
from datetime import date

# On cherche le CSV dans le même dossier que ce fichier Python.
FICHIER = Path(__file__).parent / 'utilisateurs_anime.csv'

# On garde ta fonction qui transforme le mot de passe en une empreinte.
def hash_password(mot_de_passe):
    """Calcule une empreinte SHA-256 du mot de passe."""
    return hashlib.sha256(mot_de_passe.encode()).hexdigest()


def connexion(pseudo, mot_de_passe):
    """Vérifie le pseudo et le mot de passe."""
    # On parcourt tous les comptes jusqu'à trouver le bon pseudo.
    with open(FICHIER, encoding='utf-8-sig', newline='') as f:
        for utilisateur in csv.DictReader(f, delimiter=';'):
            if utilisateur['pseudo'] == pseudo:
                if utilisateur['mot_de_passe'] == hash_password(mot_de_passe):
                    return True, 'Connexion réussie !'
                return False, 'Mot de passe incorrect.'
    return False, 'Pseudo incorrect.'


def inscription(pseudo, mot_de_passe):
    """Crée un compte après validation des informations."""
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


# On met à jour le nombre de notes et de commentaires du compte connecté.
def modifier_compteur(pseudo, ajout_note, ajout_commentaire):
    """Actualise les compteurs du compte."""
    # Une modification de note vaut 0, une nouvelle note vaut 1.
    if ajout_note == 0 and ajout_commentaire == 0:
        return
    with open(FICHIER, 'r', encoding='utf-8-sig', newline='') as fichier:
        lecteur = csv.DictReader(fichier, delimiter=';')
        colonnes = lecteur.fieldnames
        utilisateurs = list(lecteur)

    for utilisateur in utilisateurs:
        if utilisateur['pseudo'] == pseudo:
            utilisateur['nb_notes'] = max(0, int(utilisateur['nb_notes']) + ajout_note)
            utilisateur['nb_commentaires'] = max(0, int(utilisateur['nb_commentaires']) + ajout_commentaire)
            break

    # On réécrit tous les comptes pour ne perdre aucune ligne.
    with open(FICHIER, 'w', encoding='utf-8-sig', newline='') as fichier:
        writer = csv.DictWriter(fichier, fieldnames=colonnes, delimiter=';')
        writer.writeheader()
        for utilisateur in utilisateurs:
            writer.writerow(utilisateur)


# On lit le vrai droit administrateur dans le CSV, jamais dans le formulaire HTML.
def est_admin(pseudo):
    """Vérifie les droits du compte dans le CSV."""
    if not pseudo:
        return False
    with open(FICHIER, encoding='utf-8-sig', newline='') as fichier:
        for utilisateur in csv.DictReader(fichier, delimiter=';'):
            if utilisateur['pseudo'] == pseudo:
                return utilisateur['admin'] == 'oui'
    return False
