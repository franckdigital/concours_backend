"""
Regroupement par thématique des leçons de quiz des matières autres que la Culture Générale :
Catégorie (thématique) > Sous-catégorie (thème) > Domaine > Leçon, par exemple
Vocabulaire > Synonymes > Exercices > Synonymes 1.

Un thème ajouté au générateur doit être ajouté ici (un test le vérifie).
"""
import re

DOMAINE = 'Exercices'
THEMATIQUES = {
    'Aptitude Verbale': {
        'Vocabulaire': ['Synonymes', 'Antonymes', 'Sens des mots', 'Expressions et proverbes', 'Racines grecques et latines',
                        'Synonymes et antonymes'],
        'Conjugaison': ['Conjugaison : présent et futur', 'Conjugaison : passé et subjonctif', 'Reconnaître les verbes et les temps'],
        'Orthographe et grammaire': ['Orthographe', 'Pluriels et féminins', 'Accords du participe passé', 'Homophones et nature des mots',
                                     'Orthographe et grammaire'],
        'Raisonnement verbal': ['Intrus', 'Analogies', 'Analogies et intrus'],
    },
    'Anglais': {
        'Vocabulaire': ['Vocabulaire : travail et société', 'Vocabulaire : famille et quotidien', 'Vocabulaire : nature et voyages',
                        'Vocabulaire : adjectifs et verbes', 'Contraires et synonymes', 'Vocabulary', 'Institutions and public life'],
        'Temps et conjugaison': ['Verbes irréguliers', 'Le présent', 'Le passé', 'Futur et conditions', 'Tenses'],
        'Grammaire': ['Voix passive', 'Questions et négations', 'Discours indirect et ordre des mots', 'Comparatifs et pluriels',
                      'Prépositions, particules et nombres', 'Grammar'],
    },
    'Logique Numérique': {
        'Suites de nombres': ['Suites de nombres régulières', 'Suites à règle variable', 'Suites de nombres'],
        'Pourcentages et proportions': ['Pourcentages', 'Prix, remises et bénéfices', 'Proportions et partages', 'Fractions',
                                        'Pourcentages et proportions'],
        'Calculs et problèmes': ['Calculs et priorités', 'Équations et énigmes', 'Moyennes et âges', 'Intérêts, chances et dénombrements',
                                 'Problèmes et opérations'],
        'Mesures, vitesses et durées': ['Vitesses et distances', 'Travail et durées', "Conversions d'unités", 'Aires et volumes',
                                        'Mesures et conversions'],
    },
    "Logique d'Organisation": {
        'Calendrier et plannings': ['Jours et calendrier', 'Dates et délais', 'Horaires et réunions', 'Plannings et répartitions',
                                    'Plannings et calendrier'],
        'Classements et positions': ['Classements', 'Places et positions', 'Orientation et déplacements', 'Classements et positions'],
        'Codes et suites': ['Suites de lettres', 'Codes secrets', 'Intrus et règles cachées', 'Codes et relations'],
        'Déductions et relations': ['Déductions logiques', 'Qui fait quoi ?', 'Liens de parenté', 'Étapes et ensembles'],
    },
}
_THEMATIQUE_DE = {(matiere, theme): nom for matiere, groupes in THEMATIQUES.items() for nom, themes in groupes.items() for theme in themes}


def regrouper(matiere, lecon):
    """(catégorie, sous-catégorie, domaine) de la leçon « Synonymes 1 », ou None si elle ne vient ni du générateur ni de seeds/"""
    theme = re.sub(r' \d+$', '', lecon.strip())
    thematique = _THEMATIQUE_DE.get((matiere, theme))
    return (thematique, theme, DOMAINE) if thematique else None
