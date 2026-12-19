"""
Classement national de la composition ENA.

Les épreuves n'ont pas le même nombre de questions : elles sont comparées par leur note sur 20, jamais par leurs points.
Sans épreuve choisie, la note est la moyenne des trois, pondérée par les coefficients ; une épreuve non passée compte 0.
"""
from .models import SessionComposition, Utilisateur

# Les mêmes que dans l'application mobile (lib/epreuves.ts)
COEFFICIENTS = {'culture_aptitude': 2, 'anglais': 1, 'logique_combinee': 2}
POINTS_PAR_QUESTION = 0.5  # voir SessionComposition.calculer_score
PREMIERS = 10
VOISINS = 2


def note_sur_20(points, questions):
    maximum = questions * POINTS_PAR_QUESTION
    return (points or 0) / maximum * 20 if maximum else 0


def _meilleures(matiere):
    """{candidat: {épreuve: sa meilleure composition}} ; à note égale, celle rendue la première"""
    sessions = SessionComposition.objects.filter(est_terminee=True, type_session='composition')  # pas les entraînements
    if matiere:
        sessions = sessions.filter(matiere_combinee=matiere)
    candidats = {}
    for session in sessions.order_by('date_fin', 'id').values(
            'id', 'utilisateur_id', 'matiere_combinee', 'score_final', 'nombre_bonnes_reponses', 'nombre_total_questions', 'date_fin'):
        session['note'] = note_sur_20(session['score_final'], session['nombre_total_questions'])
        epreuves = candidats.setdefault(session['utilisateur_id'], {})
        retenue = epreuves.get(session['matiere_combinee'])
        if not retenue or session['note'] > retenue['note']:
            epreuves[session['matiere_combinee']] = session
    return candidats


def classer(matiere=None):
    """Tous les candidats, du meilleur au moins bon. À égalité, celui qui a fini le premier passe devant."""
    lignes = []
    for utilisateur, epreuves in _meilleures(matiere).items():
        sessions = list(epreuves.values())
        if matiere:
            note = sessions[0]['note']
        else:
            note = sum(COEFFICIENTS.get(code, 0) * s['note'] for code, s in epreuves.items()) / sum(COEFFICIENTS.values())
        fin = max((s['date_fin'] for s in sessions if s['date_fin']), default=None)
        lignes.append({
            'id': max(s['id'] for s in sessions),
            'utilisateur_id': utilisateur,
            'score': round(note, 2),
            'bonnes_reponses': sum(s['nombre_bonnes_reponses'] for s in sessions),
            'total_questions': sum(s['nombre_total_questions'] for s in sessions),
            'epreuves': len(sessions),
            'date_composition': fin.isoformat() if fin else None,
            'ordre': (-round(note, 2), fin.timestamp() if fin else float('inf'), utilisateur),
        })
    lignes.sort(key=lambda ligne: ligne.pop('ordre'))
    for rang, ligne in enumerate(lignes, 1):
        ligne['rang'] = rang
    return lignes


def classement_pour(utilisateur, matiere=None):
    """Les premiers, puis les voisins du candidat quand il est plus loin. Le reste n'est pas envoyé."""
    lignes = classer(matiere)
    rang = next((ligne['rang'] for ligne in lignes if ligne['utilisateur_id'] == utilisateur.id), None)
    premiers = lignes[:PREMIERS]
    autour = [ligne for ligne in lignes[PREMIERS:] if abs(ligne['rang'] - rang) <= VOISINS] if rang else []
    noms = dict(Utilisateur.objects.filter(
        id__in=[ligne['utilisateur_id'] for ligne in premiers + autour]).values_list('id', 'nom_complet'))
    for ligne in premiers + autour:
        identifiant = ligne.pop('utilisateur_id')
        # Jamais l'email : le classement est visible de tous les candidats
        ligne['utilisateur'] = {'id': identifiant, 'nom_complet': noms.get(identifiant) or 'Candidat'}
        ligne['is_current_user'] = identifiant == utilisateur.id
    return {'classement': premiers, 'autour': autour, 'total_participants': len(lignes), 'user_position': rang}


def derniere_epreuve(utilisateur):
    """La dernière épreuve rendue par le candidat, sa note, et le classement de cette épreuve.

    Le classement retient la meilleure note : elle peut être au-dessus de la dernière.
    """
    session = SessionComposition.objects.filter(
        utilisateur=utilisateur, est_terminee=True, type_session='composition',
    ).order_by('-date_fin', '-id').first()
    if not session:
        return {**classement_pour(utilisateur), 'derniere': None}
    return {**classement_pour(utilisateur, session.matiere_combinee), 'derniere': {
        'matiere': session.matiere_combinee,
        'nom': session.get_matiere_combinee_display(),
        'note': round(note_sur_20(session.score_final, session.nombre_total_questions), 2),
    }}
