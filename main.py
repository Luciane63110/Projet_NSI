import csv
import json
import secrets
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, session, redirect, url_for, abort
from Connexion import connexion, inscription, modifier_compteur, est_admin, hash_password
from Listes import lire_listes, modifier_liste, supprimer_anime_listes
from logique import calculer_moyenne, date_commentaire, par_note, par_annee, par_titre, par_votes, etoiles, valider_oeuvre

app = Flask(__name__)
# La clé protège la session qui retient le pseudo du compte connecté.
app.secret_key = secrets.token_hex(32)
FICHIER = Path(__file__).parent / 'catalogue_anime.csv'

# On lit toutes les lignes du CSV sous forme de dictionnaires.
with open(FICHIER, 'r', encoding='utf-8-sig', newline='') as fichier:
    lecteur_csv = csv.DictReader(fichier, delimiter=';')
    colonnes = lecteur_csv.fieldnames
    lecteur = list(lecteur_csv)


def sauvegarder_catalogue():
    """Enregistre le catalogue complet dans le CSV."""
    # Le mode w remplace le fichier par le catalogue entier mis à jour.
    # On conserve toutes les lignes et toutes les colonnes.
    with open(FICHIER, 'w', encoding='utf-8-sig', newline='') as fichier:
        writer = csv.DictWriter(fichier, fieldnames=colonnes, delimiter=';')
        writer.writeheader()
        for anime in lecteur:
            writer.writerow(anime)


@app.route('/')
def accueil():
    """Filtre, trie et affiche une page de résultats."""
    # On récupère tous les filtres choisis dans le formulaire HTML.
    recherche = request.args.get('recherche', '').strip()
    genre = request.args.get('genre', '')
    statut = request.args.get('statut', '')
    annee = request.args.get('annee', '')
    source = request.args.get('source', '')
    note_min = request.args.get('note_min', 0, type=int)
    tri = request.args.get('tri', '')
    genres = []
    annees = []
    sources = []
    resultats = []
    for anime in lecteur:
        # On construit les choix des menus à partir du CSV, sans doublons.
        genres_anime = anime['genre'].split(',')
        for g in genres_anime:
            if g and g not in genres:
                genres.append(g)
        if anime['annee'] and anime['annee'] not in annees:
            annees.append(anime['annee'])
        if anime['source_originale'] not in sources:
            sources.append(anime['source_originale'])

        # Si un filtre ne correspond pas, on passe directement à l'anime suivant.
        if recherche.lower() not in anime['titre'].lower():
            continue
        if genre and genre not in genres_anime:
            continue
        if statut and statut != anime['statut']:
            continue
        if annee and annee != anime['annee']:
            continue
        if source and source != anime['source_originale']:
            continue
        if par_note(anime) < note_min:
            continue
        resultats.append(anime)

    if tri == 'note':
        resultats.sort(key=par_note, reverse=True)
    elif tri == 'annee':
        resultats.sort(key=par_annee, reverse=True)
    elif tri == 'titre':
        resultats.sort(key=par_titre)
    elif tri == 'votes':
        resultats.sort(key=par_votes, reverse=True)
    genres.sort()
    annees.sort(reverse=True)
    sources.sort()

    # On calcule le nombre de pages, en arrondissant au nombre entier supérieur.
    total = len(resultats)
    nb_pages = (total + 29) // 30
    if nb_pages == 0:
        nb_pages = 1
    page = request.args.get('page', 1, type=int)
    page = max(1, min(page, nb_pages))
    debut = (page - 1) * 30
    # Ce dictionnaire permet de garder tous les filtres dans les liens de pagination.
    filtres = {'recherche': recherche, 'genre': genre, 'statut': statut,
               'annee': annee, 'source': source, 'note_min': note_min, 'tri': tri}
    return render_template('accueil.html', animes=resultats[debut:debut+30],
                           filtres=filtres, genres=genres, annees=annees, sources=sources,
                           page=page, total=total, nb_pages=nb_pages,
                           moins_dix=max(1, page-10), plus_dix=min(nb_pages, page+10))


@app.route('/mes-listes')
def mes_listes():
    """Affiche les listes du compte connecté."""
    pseudo = session.get('pseudo')
    if not pseudo:
        return redirect(url_for('compte'))
    listes = lire_listes(pseudo)
    favoris = []
    a_voir = []
    vus = []
    for anime in lecteur:
        if anime['id'] in listes['favoris']:
            favoris.append(anime)
        if anime['id'] in listes['a_voir']:
            a_voir.append(anime)
        if anime['id'] in listes['vus']:
            vus.append(anime)
    return render_template('listes.html', favoris=favoris, a_voir=a_voir, vus=vus)


# Une empreinte permet de vérifier que le commentaire choisi n'a pas changé.
def identifiant_commentaire(commentaire):
    """Calcule une empreinte stable du commentaire."""
    return hash_password(json.dumps(commentaire, sort_keys=True, ensure_ascii=False))


@app.route('/anime/<int:id_anime>', methods=['GET', 'POST'])
def fiche(id_anime):
    """Affiche une œuvre et traite les actions sur sa fiche."""
    # On cherche l'anime correspondant au numéro dans l'adresse.
    anime = None
    for element in lecteur:
        if element['id'] == str(id_anime):
            anime = element
            break
    if anime is None:
        abort(404)

    # JSON transforme le texte du CSV en listes et dictionnaires Python.
    commentaires = json.loads(anime['commentaires'])
    notes = json.loads(anime['notes'])
    saisons = json.loads(anime['saisons'])
    pseudo = session.get('pseudo')
    message = ''
    admin = est_admin(pseudo)
    listes = lire_listes(pseudo)
    # On trie avant de traiter une suppression pour que les numéros correspondent au HTML.
    commentaires.sort(key=date_commentaire, reverse=True)

    # POST signifie que la personne a envoyé un formulaire.
    if request.method == 'POST':
        # Même si quelqu'un contourne le HTML, Python interdit l'envoi sans compte.
        if not pseudo:
            return redirect(url_for('compte'))

        action = request.form.get('action')
        modification = False
        ajout_note = 0
        ajout_commentaire = 0

        if action in ['favoris', 'a_voir', 'vus']:
            modifier_liste(pseudo, str(id_anime), action)
            return redirect(url_for('fiche', id_anime=id_anime))

        if action == 'supprimer_commentaire':
            # Python vérifie les droits, même si un utilisateur fabrique son propre formulaire.
            if not admin:
                abort(403)
            numero = request.form.get('numero', type=int)
            if numero is None or numero < 0 or numero >= len(commentaires):
                abort(400)
            # On vérifie le contenu pour éviter de supprimer le mauvais commentaire
            # si un autre commentaire a été publié depuis l'ouverture de la page.
            cible = commentaires[numero]
            if identifiant_commentaire(cible) != request.form.get('identifiant'):
                abort(409)
            auteur = cible['pseudo']
            commentaires.pop(numero)
            anime['nb_commentaires'] = str(len(commentaires))
            anime['commentaires'] = json.dumps(commentaires, ensure_ascii=False)
            sauvegarder_catalogue()
            modifier_compteur(auteur, 0, -1)
            return redirect(url_for('fiche', id_anime=id_anime))

        if action == 'note':
            note = request.form.get('note', type=int)
            if note in [1, 2, 3, 4, 5]:
                # Une seule note par compte et par anime. On peut la changer.
                if pseudo not in notes:
                    ajout_note = 1
                notes[pseudo] = note
                modification = True
            else:
                message = 'Choisis une note entre 1 et 5.'

        elif action == 'commentaire':
            texte = request.form.get('texte', '').strip()
            if 1 <= len(texte) <= 1000:
                # Le pseudo vient de la session, pas du formulaire.
                nouveau = {'pseudo': pseudo,
                           'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                           'texte': texte}
                commentaires.insert(0, nouveau)
                ajout_commentaire = 1
                modification = True
            else:
                message = 'Le commentaire doit contenir entre 1 et 1000 caractères.'
        else:
            message = 'Action inconnue.'

        if modification:
            # On recalcule les statistiques au lieu de faire confiance aux anciennes valeurs.
            anime['nb_notes'] = str(len(notes))
            anime['nb_commentaires'] = str(len(commentaires))
            moyenne = calculer_moyenne(notes)
            if moyenne is None:
                anime['moy_note'] = ''
            else:
                anime['moy_note'] = str(moyenne)
            # JSON fait l'inverse de loads : il transforme les objets en texte pour le CSV.
            commentaires.sort(key=date_commentaire, reverse=True)
            anime['notes'] = json.dumps(notes, ensure_ascii=False)
            anime['commentaires'] = json.dumps(commentaires, ensure_ascii=False)
            sauvegarder_catalogue()
            modifier_compteur(pseudo, ajout_note, ajout_commentaire)
            # On revient sur la fiche en GET : F5 ne renvoie pas le commentaire.
            return redirect(url_for('fiche', id_anime=id_anime))

    # reverse=True place les dates les plus récentes en premier.
    commentaires.sort(key=date_commentaire, reverse=True)
    ma_note = None
    if pseudo in notes:
        ma_note = notes[pseudo]
    identifiants = []
    for commentaire in commentaires:
        identifiants.append(identifiant_commentaire(commentaire))
    return render_template('anime.html', anime=anime, commentaires=commentaires,
                           saisons=saisons, moyenne=calculer_moyenne(notes),
                           nb_notes=len(notes), nb_commentaires=len(commentaires),
                           ma_note=ma_note, message=message, admin=admin, listes=listes, identifiants=identifiants)


@app.route('/compte', methods=['GET', 'POST'])
def compte():
    """Traite la connexion ou la création de compte."""
    message = ''
    if request.method == 'POST':
        pseudo = request.form.get('pseudo', '').strip()
        mot_de_passe = request.form.get('mot_de_passe', '')
        if request.form.get('action') == 'inscription':
            succes, message = inscription(pseudo, mot_de_passe)
        else:
            succes, message = connexion(pseudo, mot_de_passe)
        if succes:
            session['pseudo'] = pseudo
            return redirect(url_for('accueil'))
    return render_template('compte.html', message=message)


@app.route('/deconnexion', methods=['POST'])
def deconnexion():
    """Efface la session du compte connecté."""
    session.clear()
    return redirect(url_for('accueil'))



@app.context_processor
def outils_interface():
    """Rend les étoiles et le droit admin accessibles aux modèles HTML."""
    return {'etoiles': etoiles, 'admin_catalogue': est_admin(session.get('pseudo'))}


@app.route('/catalogue/gerer', methods=['GET', 'POST'])
@app.route('/catalogue/gerer/<int:id_anime>', methods=['GET', 'POST'])
def gerer_catalogue(id_anime=None):
    """Permet uniquement à un administrateur de gérer les œuvres."""
    if not est_admin(session.get('pseudo')):
        abort(403)
    anime = None
    if id_anime is not None:
        for element in lecteur:
            if element['id'] == str(id_anime):
                anime = element
                break
        if anime is None:
            abort(404)
    message = ''
    valeurs = anime.copy() if anime else {}
    if request.method == 'POST':
        if request.form.get('action') == 'supprimer':
            if anime is None:
                abort(400)
            for pseudo in json.loads(anime['notes']):
                modifier_compteur(pseudo, -1, 0)
            for commentaire in json.loads(anime['commentaires']):
                modifier_compteur(commentaire['pseudo'], 0, -1)
            supprimer_anime_listes(anime['id'])
            lecteur.remove(anime)
            sauvegarder_catalogue()
            return redirect(url_for('accueil'))
        for champ in ['titre', 'annee', 'genre', 'auteur', 'statut', 'source_originale', 'affiche_url']:
            valeurs[champ] = request.form.get(champ, '').strip()
        if not valider_oeuvre(valeurs['titre'], valeurs['annee'], valeurs['genre'], valeurs['auteur']):
            message = 'Titre, genre, auteur et année valide obligatoires.'
        else:
            if anime is None:
                anime = dict.fromkeys(colonnes, '')
                anime.update({'id': str(max([int(a['id']) for a in lecteur], default=0)+1),
                              'notes': '{}', 'commentaires': '[]', 'saisons': '[]',
                              'nb_notes': '0', 'nb_commentaires': '0'})
                lecteur.append(anime)
            anime.update(valeurs)
            sauvegarder_catalogue()
            return redirect(url_for('fiche', id_anime=anime['id']))
    return render_template('gestion.html', anime=valeurs, id_anime=id_anime, message=message)


if __name__ == '__main__':
    # Un seul traitement à la fois pour éviter deux écritures CSV simultanées.
    app.run(threaded=False)
