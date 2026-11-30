import csv
import json
import secrets
from pathlib import Path
from flask import Flask, render_template, request, session, redirect, url_for, abort
from Connexion import connexion, inscription

# Flask fait le lien entre le navigateur et Python.
app = Flask(__name__)
# Cette clé permet à Flask de retenir le compte connecté pendant la visite.
app.secret_key = secrets.token_hex(32)

# On charge le catalogue une seule fois au démarrage du site.
with open(Path(__file__).parent / 'catalogue_anime.csv', encoding='utf-8-sig', newline='') as fichier:
    lecteur = list(csv.DictReader(fichier, delimiter=';'))


# Quand on ouvre la page d'accueil, Flask lance cette fonction.
@app.route('/')
def accueil():
    # On récupère le texte écrit dans la barre de recherche.
    recherche = request.args.get('recherche', '').strip()
    resultats = []
    for anime in lecteur:
        if recherche.lower() in anime['titre'].lower():
            resultats.append(anime)
    # On affiche 30 résultats par page pour éviter de charger 1000 images à la fois.
    page = max(1, request.args.get('page', 1, type=int))
    total = len(resultats)
    return render_template('accueil.html', animes=resultats[(page-1)*30:page*30],
                           recherche=recherche, page=page, total=total)


@app.route('/anime/<int:id_anime>')
def fiche(id_anime):
    # On retrouve l'anime grâce à son numéro unique dans le CSV.
    for anime in lecteur:
        if anime['id'] == str(id_anime):
            # Dans le CSV, les commentaires et les notes sont du texte JSON.
            # json.loads les transforme en vraies listes et dictionnaires Python.
            commentaires = json.loads(anime['commentaires'])
            notes = json.loads(anime['notes'])
            saisons = json.loads(anime['saisons'])
            moyenne = round(sum(notes.values()) / len(notes), 2) if notes else None
            return render_template('anime.html', anime=anime, commentaires=commentaires,
                                   saisons=saisons, moyenne=moyenne, nb_notes=len(notes))
    abort(404)


@app.route('/compte', methods=['GET', 'POST'])
def compte():
    message = ''
    # GET affiche le formulaire. POST récupère les informations envoyées.
    if request.method == 'POST':
        pseudo = request.form.get('pseudo', '').strip()
        mot_de_passe = request.form.get('mot_de_passe', '')
        if request.form.get('action') == 'inscription':
            succes, message = inscription(pseudo, mot_de_passe)
        else:
            succes, message = connexion(pseudo, mot_de_passe)
        if succes:
            # La session retient le pseudo, pas le mot de passe.
            session['pseudo'] = pseudo
            return redirect(url_for('accueil'))
    return render_template('compte.html', message=message)


@app.route('/deconnexion', methods=['POST'])
def deconnexion():
    session.clear()
    return redirect(url_for('accueil'))


# Lance le serveur seulement quand on exécute directement main.py.
if __name__ == '__main__':
    app.run()
