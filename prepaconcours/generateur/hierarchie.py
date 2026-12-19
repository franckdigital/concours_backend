"""
Place de chaque question de quiz de culture générale dans la hiérarchie de l'administration :
Catégorie (continent) > Sous-catégorie (pays) > Domaine > Leçon.

Le classement part du texte de la question : il vaut pour les questions qui viennent d'être générées
comme pour celles déjà enregistrées dans la base.
"""
import re

from .culture import PAYS, THEMES, du, le
from .donnees_monde import CIVISME, EVENEMENTS, GEO_SPORT, LIEUX, PERSONNES

MATIERE = 'Culture Générale'
IVOIRE = "Côte d'Ivoire"
GENERAL = 'Thèmes généraux'

# Pays qui ont leur propre entrée, comme dans seeds/seed_culture_generale.xlsx ; les autres vont dans « Toute l'Afrique »...
PAYS_DE_LA_HIERARCHIE = {
    'Afrique du Sud', 'Burkina Faso', 'Cameroun', IVOIRE, 'Égypte', 'Ghana', 'Mali', 'Maroc', 'Nigeria', 'Sénégal',
    'Brésil', 'Canada', 'États-Unis', 'Haïti', 'Chine', 'Inde', 'Japon', 'Allemagne', 'Espagne', 'France', 'Italie',
    'Royaume-Uni', 'Australie', 'Nouvelle-Zélande',
}
HISTOIRE_GEO, SOCIETE, POLITIQUE = 'Histoire et géographie', 'Culture et société', 'Politique et économie'
CONTINENT_DE = {p['nom']: p['continent'] for p in PAYS}
THEMES_GENERES = {nom for nom, _ in THEMES}

# début d'un événement ou nom d'une personne : pays concerné. Les faits absents d'ici vont dans les thèmes généraux.
PAYS_DES_FAITS = {
    "L'édit de Nantes": 'France', 'La prise de la Bastille': 'France', 'Le sacre de Napoléon Ier': 'France',
    'Le débarquement de Normandie': 'France', "La déclaration d'indépendance des États-Unis": 'États-Unis',
    "L'assassinat du président Kennedy": 'États-Unis', 'Le discours « I have a dream »': 'États-Unis',
    "L'élection de Barack Obama": 'États-Unis', 'Les attentats du World Trade Center': 'États-Unis',
    'Le krach boursier de Wall Street': 'États-Unis', "L'abolition de l'esclavage au Brésil": 'Brésil',
    "L'ouverture du canal de Suez": 'Égypte', "L'arrivée d'Hitler au pouvoir": 'Allemagne',
    'La construction du mur de Berlin': 'Allemagne', 'La chute du mur de Berlin': 'Allemagne',
    "Le bombardement atomique d'Hiroshima": 'Japon', 'La proclamation de la République populaire de Chine': 'Chine',
    'La mort de Mao Zedong': 'Chine', "L'assassinat de Thomas Sankara": 'Burkina Faso',
    'La libération de Nelson Mandela': 'Afrique du Sud', "L'élection de Nelson Mandela": 'Afrique du Sud',
    'Le séisme de Port-au-Prince': 'Haïti', 'La mort de la reine Élisabeth II': 'Royaume-Uni',
    'Félix Houphouët-Boigny': IVOIRE, 'Léopold Sédar Senghor': 'Sénégal', 'Kwame Nkrumah': 'Ghana', 'Modibo Keïta': 'Mali',
    'Maurice Yaméogo': 'Burkina Faso', 'Ahmadou Ahidjo': 'Cameroun', 'Nelson Mandela': 'Afrique du Sud',
    'George Washington': 'États-Unis', 'Charles de Gaulle': 'France', 'Kofi Annan': 'Ghana', 'Boutros Boutros-Ghali': 'Égypte',
    'Mahatma Gandhi': 'Inde', 'Martin Luther King': 'États-Unis', 'Toussaint Louverture': 'Haïti', 'Soundiata Keïta': 'Mali',
}
EVENEMENTS_IVOIRIENS = re.compile(
    r"Côte d'Ivoire|ivoirien|Abidjan|Houphouët|Robert Gueï|accord politique de Ouagadougou")
MUSICIENS = {'Ernesto Djédjé': IVOIRE, 'Alpha Blondy': IVOIRE, 'Miriam Makeba': 'Afrique du Sud', 'Fela Kuti': 'Nigeria'}
SPORTIFS = {'Gabriel Tiacoh': IVOIRE, 'Cheick Sallah Cissé': IVOIRE}

# CIVISME mélange la Côte d'Ivoire et la citoyenneté en général
CIVISME_IVOIRIEN = [
    (r'genre musical', SOCIETE, 'Musique'),
    (r'plat ivoirien|danse de masques|masque zaouli|fête traditionnelle|carnaval|reine est liée|groupe ethnolinguistique', SOCIETE, 'Culture'),
    (r'indépendance de la Côte|premier chef-lieu', HISTOIRE_GEO, 'Histoire'),
    (r'premier producteur', POLITIQUE, 'Économie'),
    (r'capitale économique|grand port|fleuve ivoirien|barrage|ville ivoirienne|borde la Côte|superficie|culminant', HISTOIRE_GEO, 'Géographie'),
    (r"ivoirien|Côte d'Ivoire", POLITIQUE, 'Institutions'),
]
SPORT = re.compile(r'football|olympique|joueurs|marathon|sport', re.I)
# En cas de faits au texte proche, le plus long d'abord
PAYS_PAR_LONGUEUR = sorted(PAYS, key=lambda p: -len(p['nom']))


# Leçons des classeurs de seeds/ fournis avant la hiérarchie
LECONS_DE_DEPART = {
    'Évaluation de culture générale': (GENERAL, 'Culture générale', 'Connaissances générales', 'Évaluation de culture générale'),
    "Histoire de la Côte d'Ivoire": ('Afrique', IVOIRE, HISTOIRE_GEO, 'Histoire'),
    "Géographie de l'Afrique": ('Afrique', "Toute l'Afrique", HISTOIRE_GEO, 'Géographie'),
}


def _general(sous_categorie, lecon):
    return GENERAL, sous_categorie, 'Connaissances générales', lecon


def _pays(nom, domaine, lecon):
    return CONTINENT_DE[nom], nom, domaine, lecon


def _continent(continent, domaine, lecon):
    tout = "Toute l'" + continent
    return continent, tout, domaine, lecon


def _pays_cite(avant, texte, forme, apres=r'(?= est\b| date\b| \?| :|\.$| »)'):
    """Pays qui suit `avant` dans le texte : « capitale du Mali », « avec le Mali »"""
    for p in PAYS_PAR_LONGUEUR:
        if re.search(f'(?:{avant}) {re.escape(forme(p))}{apres}', texte):
            return p['nom']
    return None


def _fait(texte, table):
    """Ligne de la table dont le premier élément est cité, sans tenir compte de la majuscule du début"""
    trouves = [ligne for ligne in table if ligne[0][1:] in texte]
    return max(trouves, key=lambda ligne: len(ligne[0])) if trouves else None


def ranger(texte, explication, lecon):
    """
    (catégorie, sous-catégorie, domaine, leçon) d'une question générée, ou None si sa leçon n'est pas un thème du générateur.
    `lecon` : nom donné par le générateur, « Capitales d'Afrique 1 ».
    """
    if lecon.strip() in LECONS_DE_DEPART:
        return LECONS_DE_DEPART[lecon.strip()]
    trouve = re.fullmatch(r'(.+) (\d+)', lecon.strip())
    if not trouve or trouve[1] not in THEMES_GENERES:
        return None
    theme, numero = trouve.groups()
    explication = explication or ''
    association = 'de ces associations est' in texte

    if theme in ("Capitales d'Afrique", 'Capitales du monde', 'Monnaies et habitants', 'Pays et continents', 'Indépendances',
                 'Afrique : frontières et villes'):
        nom, sujet = None, 'Pays et continents'
        for avant, forme, titre in (
                ('capitale', du, 'Capitales'), ('monnaie officielle', du, 'Monnaies'), ('un habitant', du, 'Habitants'),
                ("indépendance", du, 'Indépendances'), ("se trouve", le, 'Pays et continents'),
                ('avec', le, 'Frontières')):
            if not association:
                nom = _pays_cite(avant, texte, forme)
            if nom:
                sujet = titre
                break
        if not nom and not association:
            if 'extension internet' in texte:
                nom, sujet = _pays_cite('nationale', explication, du), 'Extensions internet'
            elif 'est-elle la capitale' in texte:
                nom, sujet = _pays_cite('capitale', explication, du), 'Capitales'
        if nom in PAYS_DE_LA_HIERARCHIE:
            domaine, titre = {'Monnaies': (POLITIQUE, 'Économie'), 'Indépendances': (HISTOIRE_GEO, 'Histoire')}.get(
                sujet, (HISTOIRE_GEO, 'Géographie'))
            return _pays(nom, domaine, titre)
        if nom is None:  # plusieurs pays dans la même question
            sujet = {"Capitales d'Afrique": 'Capitales', 'Capitales du monde': 'Capitales', 'Monnaies et habitants': 'Monnaies',
                     'Indépendances': 'Indépendances', 'Afrique : frontières et villes': 'Frontières et villes'}.get(theme, sujet)
        continent = CONTINENT_DE.get(nom) if nom else ('Afrique' if 'Afrique' in theme or theme == 'Indépendances' else None)
        domaine = POLITIQUE if sujet == 'Monnaies' else HISTOIRE_GEO
        sujet = {'Frontières': 'Frontières et villes', 'Habitants': 'Pays et continents', 'Extensions internet': 'Pays et continents'}.get(sujet, sujet)
        return _continent(continent, domaine, sujet) if continent else _general('Géographie du monde', sujet)

    if theme == "Côte d'Ivoire : régions et citoyenneté":
        question = _fait(texte, CIVISME)
        if not question:
            return _pays(IVOIRE, HISTOIRE_GEO, 'Régions et chefs-lieux')
        for motif, domaine, titre in CIVISME_IVOIRIEN:
            if re.search(motif, question[0]):
                return _pays(IVOIRE, domaine, titre)
        return _general('Citoyenneté et économie', 'Citoyenneté et économie')

    if theme == 'Histoire : les grandes dates' and not association:
        fait = (_fait(texte, EVENEMENTS) or [''])[0]
        if EVENEMENTS_IVOIRIENS.search(fait):
            return _pays(IVOIRE, *((SOCIETE, 'Sport') if 'CAN' in fait else (HISTOIRE_GEO, 'Histoire')))
        pays = next((p for debut, p in PAYS_DES_FAITS.items() if fait.startswith(debut)), None)
        return _pays(pays, HISTOIRE_GEO, 'Histoire') if pays else _general('Histoire du monde', f'Grandes dates {numero}')
    if theme.startswith('Histoire'):
        return _general('Histoire du monde', f"{'Grandes dates' if association else 'Chronologie'} {numero}")

    if theme == 'Personnages et inventions':
        if association:
            return _general('Personnages et inventions', f"{'Personnages célèbres' if texte.startswith('Personnages') else 'Inventions'} {numero}")
        personne = None
        if 'description' in texte:
            # L'explication commence par le nom ; le texte, lui, peut citer d'autres personnes dans ses descriptions
            personne = next((p[0] for p in PERSONNES if explication.startswith(f'{p[0]} :')), None)
        if personne in MUSICIENS:
            return _pays(MUSICIENS[personne], SOCIETE, 'Musique')
        if personne in SPORTIFS:
            return _pays(SPORTIFS[personne], SOCIETE, 'Sport')
        if personne in PAYS_DES_FAITS:
            return _pays(PAYS_DES_FAITS[personne], HISTOIRE_GEO, 'Histoire')
        return _general('Personnages et inventions', f"{'Personnages célèbres' if 'description' in texte else 'Inventions'} {numero}")

    if theme == 'Monuments, arts et sports':
        if association:
            return _general('Littérature et arts' if 'artistes' in texte else 'Géographie du monde',
                            'Arts' if 'artistes' in texte else 'Lieux célèbres')
        if 'ieu célèbre' in texte:
            pays = (_fait(texte, LIEUX) or (None, None))[1]
            if pays in PAYS_DE_LA_HIERARCHIE:
                return _pays(pays, SOCIETE, 'Culture')
            return _continent(CONTINENT_DE[pays], SOCIETE, 'Lieux célèbres') if CONTINENT_DE.get(pays) else _general('Géographie du monde', 'Lieux célèbres')
        if 'artiste' in texte:
            return _general('Littérature et arts', 'Arts')
        question = (_fait(texte, GEO_SPORT) or [texte])[0]
        return _general('Sports', 'Sports') if SPORT.search(question) else _general('Géographie du monde', 'Fleuves, reliefs et océans')

    return _general({'Littérature': 'Littérature et arts', 'Organisations et sigles': 'Organisations internationales',
                     'Sciences': 'Sciences'}[theme], lecon.strip())
