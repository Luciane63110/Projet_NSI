import csv
from pathlib import Path

# Un troisième CSV garde les listes personnelles sans modifier les anciens comptes.
FICHIER = Path(__file__).parent / 'listes.csv'
COLONNES = ['pseudo', 'id_anime', 'liste']


def lire_lignes():
    """Charge les lignes du CSV des listes."""
    if not FICHIER.exists():
        return []
    with open(FICHIER, encoding='utf-8-sig', newline='') as fichier:
        return list(csv.DictReader(fichier, delimiter=';'))


def lire_listes(pseudo):
    """Retourne les listes du pseudo demandé."""
    # Chaque compte possède ses propres listes d'identifiants d'animes.
    listes = {'favoris': [], 'a_voir': [], 'vus': []}
    if pseudo:
        for ligne in lire_lignes():
            if ligne['pseudo'] == pseudo:
                listes[ligne['liste']].append(ligne['id_anime'])
    return listes


def modifier_liste(pseudo, id_anime, liste):
    """Ajoute ou retire une œuvre dans une liste."""
    lignes = lire_lignes()
    nouvelles_lignes = []
    existe = False
    for ligne in lignes:
        if ligne['pseudo'] == pseudo and ligne['id_anime'] == id_anime and ligne['liste'] == liste:
            # Si l'anime est déjà dans cette liste, le bouton le retire.
            existe = True
        else:
            nouvelles_lignes.append(ligne)
    if not existe:
        # Un anime ne peut pas être à voir et vu en même temps.
        autre_liste = ''
        if liste == 'a_voir':
            autre_liste = 'vus'
        elif liste == 'vus':
            autre_liste = 'a_voir'
        resultat = []
        for ligne in nouvelles_lignes:
            if ligne['pseudo'] == pseudo and ligne['id_anime'] == id_anime and ligne['liste'] == autre_liste:
                continue
            resultat.append(ligne)
        nouvelles_lignes = resultat
        nouvelles_lignes.append({'pseudo': pseudo, 'id_anime': id_anime, 'liste': liste})
    # On sauvegarde toutes les listes, y compris celles des autres comptes.
    with open(FICHIER, 'w', encoding='utf-8-sig', newline='') as fichier:
        writer = csv.DictWriter(fichier, fieldnames=COLONNES, delimiter=';')
        writer.writeheader()
        for ligne in nouvelles_lignes:
            writer.writerow(ligne)

def supprimer_anime_listes(id_anime):
    """Retire une œuvre supprimée de toutes les listes personnelles."""
    lignes = [ligne for ligne in lire_lignes() if ligne['id_anime'] != id_anime]
    with open(FICHIER, 'w', encoding='utf-8-sig', newline='') as fichier:
        writer = csv.DictWriter(fichier, fieldnames=COLONNES, delimiter=';')
        writer.writeheader()
        writer.writerows(lignes)
