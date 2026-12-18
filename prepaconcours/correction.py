"""
Règles de correction communes aux quiz, évaluations, examens et compositions.
Les lettres se comparent sans tenir compte de l'ordre ni du séparateur : « A,C », « CA » et « ac » sont identiques.
"""
import re

TYPES_TEXTE = ('texte_court', 'texte_long')
TYPES_CHOIX = ('choix_unique', 'choix_multiple', 'vrai_faux')


def secondes(valeur):
    """Temps de réponse annoncé par l'application, ramené à un entier positif"""
    try:
        return min(max(0, int(valeur)), 86400)
    except (TypeError, ValueError):
        return 0


def lettres(valeur):
    """« c, A » -> « AC »"""
    return ''.join(sorted(set(re.sub(r'[^A-Z]', '', str(valeur or '').upper()))))


def vrai_faux(valeur):
    """VRAI, FAUX, ou '' si la valeur n'est ni l'un ni l'autre"""
    valeur = str(valeur or '').strip().upper()
    if valeur in ('VRAI', 'V', 'TRUE', 'A'):
        return 'VRAI'
    if valeur in ('FAUX', 'F', 'FALSE', 'B'):
        return 'FAUX'
    return ''


def texte_juste(attendue, donnee, mode):
    """Corrige un texte libre : égalité, expression régulière, ou présence d'un des mots-clés"""
    attendue = str(attendue or '').strip()
    donnee = str(donnee or '').strip()
    if not attendue or not donnee:
        return False
    if mode == 'exacte':
        return donnee.lower() == attendue.lower()
    if mode == 'regex':
        try:
            return re.search(attendue, donnee, re.IGNORECASE) is not None
        except re.error:
            return False
    mots = [mot.strip().lower() for mot in attendue.split(',')]
    return any(mot in donnee.lower() for mot in mots if mot)


# --- Questions dont les choix sont dans des colonnes (QuestionExamen, QuestionFP) ---

def bonne_reponse(question):
    """Réponse à montrer au candidat : « AC », « VRAI » ou le texte attendu"""
    if question.type_question in TYPES_TEXTE:
        return question.reponse_attendue or ''
    if question.type_question == 'vrai_faux':
        return vrai_faux(question.bonne_reponse)
    return lettres(question.bonne_reponse)


def reponse_juste(question, donnee, mode):
    if question.type_question in TYPES_TEXTE:
        return texte_juste(question.reponse_attendue, donnee, mode)
    normaliser = vrai_faux if question.type_question == 'vrai_faux' else lettres
    attendue = normaliser(question.bonne_reponse)
    return attendue != '' and attendue == normaliser(donnee)


# --- Questions ENA, dont les choix sont des objets Choix lettrés A, B, C... par identifiant ---

def choix_ordonnes(question):
    return sorted(question.choix.all(), key=lambda choix: choix.id)


def bonne_reponse_ena(question, choix):
    if question.type_question in TYPES_TEXTE:
        return question.reponse_attendue or ''
    if not choix:  # vrai/faux enregistré sans ses deux choix
        return vrai_faux(question.reponse_attendue)
    return ''.join(chr(65 + i) for i, c in enumerate(choix) if c.est_correct)


def texte_juste_ena(question, donnee):
    """Comme texte_juste, mais plusieurs réponses séparées par des virgules sont acceptées"""
    mode = question.correction_mode or 'exacte'
    if mode == 'mot_cle':
        return texte_juste(question.reponse_attendue, donnee, mode)
    return any(texte_juste(attendue, donnee, mode) for attendue in (question.reponse_attendue or '').split(','))
