def calculer_moyenne(notes):
    """Calcule la moyenne des notes ou None sans avis."""
    # On additionne les notes une par une puis on divise par leur nombre.
    if len(notes) == 0:
        return None
    total = 0
    for pseudo in notes:
        total = total + notes[pseudo]
    return round(total / len(notes), 2)


def date_commentaire(commentaire):
    """Retourne la date utilisée pour le tri."""
    # Les dates sont au format année-mois-jour heure:minute:seconde.
    # Ce format permet de les trier directement comme du texte.
    return commentaire['date']


# Ces fonctions donnent la valeur utilisée pour classer les animes.
def par_note(anime):
    """Retourne la note moyenne numérique."""
    return float(anime['moy_note'] or 0)


def par_annee(anime):
    """Retourne l’année numérique."""
    return int(anime['annee'] or 0)


def par_titre(anime):
    """Retourne le titre en minuscules."""
    return anime['titre'].lower()


def par_votes(anime):
    """Retourne le nombre de votes."""
    return int(anime['nb_notes'] or 0)


def etoiles(moyenne):
    """Arrondit la moyenne à l'étoile la plus proche."""
    nombre = 0 if moyenne is None else int(moyenne + 0.5)
    return '★' * nombre + '☆' * (5 - nombre)


def valider_oeuvre(titre, annee, genre, auteur):
    """Contrôle les quatre informations obligatoires du catalogue."""
    return bool(titre.strip() and genre.strip() and auteur.strip() and annee.isdigit() and 1900 <= int(annee) <= 2100)
