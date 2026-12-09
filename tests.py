from logique import calculer_moyenne, date_commentaire, par_note, par_annee, par_titre, par_votes, etoiles, valider_oeuvre
from Connexion import hash_password

assert calculer_moyenne({'Alex': 4, 'Sam': 2}) == 3
assert calculer_moyenne({}) is None
assert par_note({'moy_note': '3.5'}) == 3.5
assert par_annee({'annee': '2020'}) == 2020
assert par_titre({'titre': 'BLEACH'}) == 'bleach'
assert par_votes({'nb_notes': '12'}) == 12
assert date_commentaire({'date': '2026-01-01'}) == '2026-01-01'
assert etoiles(3.8) == '★★★★☆'
assert valider_oeuvre('Test', '2020', 'Action', 'Auteur')
assert not valider_oeuvre('Test', 'abc', 'Action', 'Auteur')
assert hash_password('test') == hash_password('test')
print('11 assertions réussies.')
