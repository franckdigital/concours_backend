"""
Compose les lots de questions et les écrit dans des classeurs Excel prêts à importer.

Un lot d'une semaine, pour une matière et un type (quiz ou évaluation) : 7 jours x 200 questions = 1 400 questions,
soit 28 leçons de 50 questions. Chaque texte est unique : dans le lot, dans les lots précédents et dans la base.
"""
import random
import zlib
from collections import Counter
from datetime import timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from . import anglais, culture, numerique, organisation, verbale
from .base import cle, elider
from .hierarchie import MATIERE as CULTURE_GENERALE, ranger
from .thematiques import regrouper

JOURS_PAR_SEMAINE = 7
QUESTIONS_PAR_LECON = 50

# code du fichier, nom de la matière dans la base, thèmes
MATIERES = [
    ('culture_generale', 'Culture Générale', culture.THEMES),
    ('aptitude_verbale', 'Aptitude Verbale', verbale.THEMES),
    ('anglais', 'Anglais', anglais.THEMES),
    ('logique_numerique', 'Logique Numérique', numerique.THEMES),
    ('logique_organisation', "Logique d'Organisation", organisation.THEMES),
]
# épreuve de l'examen national, code des matières qui la composent
EXAMENS = [
    ('culture_aptitude', ['culture_generale', 'aptitude_verbale']),
    ('logique_combinee', ['logique_numerique', 'logique_organisation']),
    ('anglais', ['anglais']),
]
DOSSIERS = {'quiz': 'quiz', 'evaluation': 'evaluations', 'examen': 'examens'}

COLONNES = ['type_question', 'matiere_nom', 'categorie_nom', 'sous_categorie_nom', 'domaine_nom', 'lecon_nom', 'choix_a', 'choix_b',
            'choix_c', 'choix_d', 'bonne_reponse', 'explication', 'reponse_attendue', 'image_base64', 'jour', 'date_generation']
COLONNES_EXAMEN = ['texte', 'type_question', 'matiere_combinee', 'theme', 'choix_a', 'choix_b', 'choix_c', 'choix_d', 'bonne_reponse',
                   'explication', 'reponse_attendue', 'correction_mode', 'difficulte', 'temps_limite_secondes', 'active', 'validee',
                   'image_base64', 'date_generation']


class Epuise(Exception):
    """Plus assez de questions nouvelles"""


def textes_des_classeurs(dossier):
    """Clés des questions déjà présentes dans les classeurs d'un dossier et de ses sous-dossiers"""
    cles = set()
    for chemin in Path(dossier).rglob('*.xlsx'):
        if chemin.name.startswith('~$'):
            continue
        classeur = load_workbook(chemin, read_only=True)
        for feuille in classeur:
            lignes = feuille.iter_rows(values_only=True)
            entetes = next(lignes, None) or ()
            colonne = next((i for i, nom in enumerate(entetes) if nom in ('texte', 'texte_question')), None)
            if colonne is not None:
                cles.update(cle(ligne[colonne]) for ligne in lignes if len(ligne) > colonne and ligne[colonne])
        classeur.close()
    return cles


def _tirer(theme, alea, combien, deja_vus, essais=20000):
    """`combien` questions nouvelles du thème, ou None s'il en manque ; chaque texte retenu est ajouté à `deja_vus`"""
    retenues, manques = [], 0
    for question in theme(alea):
        manques += 1
        if question is not None:
            texte = elider(question['texte'])
            if cle(texte) not in deja_vus:
                deja_vus.add(cle(texte))
                choix = [elider(c) for c in question['choix']]
                retenues.append({**question, 'texte': texte, 'choix': choix, 'explication': elider(question['explication'])})
                manques = 0
        if len(retenues) == combien or manques > essais:
            break
    if len(retenues) < combien:
        return None
    alea.shuffle(retenues)
    return retenues


def plan_des_lecons(themes, par_jour, jours):
    """Leçons à remplir : (nom, numéro du thème, jour). Chaque passage sur un thème en donne une leçon de plus."""
    par_jour_lecons = par_jour // QUESTIONS_PAR_LECON
    return [(f'{themes[i % len(themes)][0]} {i // len(themes) + 1}', i % len(themes), i // par_jour_lecons + 1)
            for i in range(par_jour_lecons * jours)]


def _tirer_matiere(code, themes, date, deja_vus, par_jour, jours, pour_examen):
    """(plan des leçons, questions d'examen par thème, questions tirées par thème)"""
    plan = plan_des_lecons(themes, par_jour, jours)
    besoins = [0] * len(themes)
    for _, numero, _ in plan:
        besoins[numero] += 2 * QUESTIONS_PAR_LECON  # quiz et évaluation
    parts = [pour_examen // len(themes) + (i < pour_examen % len(themes)) for i in range(len(themes))]
    lots = []
    for numero, (nom_theme, theme) in enumerate(themes):
        graine = zlib.crc32(f'{date.isoformat()}|{code}|{nom_theme}|{len(deja_vus)}'.encode())
        lots.append(_tirer(theme, random.Random(graine), besoins[numero] + parts[numero], deja_vus))
        if lots[-1] is None:
            raise Epuise(numero)
    return plan, parts, lots


def produire(date, deja_vus, par_jour=200, jours=JOURS_PAR_SEMAINE, examen=1000, avertir=lambda message: None):
    """
    Renvoie (quiz, evaluations, examens, lecons).
    Un thème qui n'a plus assez de questions nouvelles est écarté du lot : les autres thèmes de la matière donnent plus de leçons.
    quiz et evaluations : {matière: lignes} ; examens : {épreuve: lignes} ; lecons : lignes du plan.
    """
    sources = {'quiz': {}, 'evaluation': {}}
    reserves, lecons = {}, []
    for code, nom, themes in MATIERES:
        composants = next(c for _, c in EXAMENS if code in c)
        themes = list(themes)
        while True:
            if not themes:
                raise Epuise(f'{nom} : plus aucun thème n\'a assez de questions nouvelles')
            vus = set(deja_vus)
            try:
                plan, parts, lots = _tirer_matiere(code, themes, date, vus, par_jour, jours, examen // len(composants))
                break
            except Epuise as erreur:
                epuise = erreur.args[0]
                avertir(f'{nom} : « {themes[epuise][0]} » n\'a plus assez de questions nouvelles, les autres thèmes le remplacent')
                del themes[epuise]
        deja_vus |= vus
        reserves[code] = [(nom_theme, q) for (nom_theme, _), lot, part in zip(themes, lots, parts) for q in (lot.pop() for _ in range(part))]

        for type_source in sources:
            lignes = sources[type_source].setdefault(code, [])
            for ordre, (nom_lecon, numero, jour) in enumerate(plan, start=1):
                questions = [lots[numero].pop() for _ in range(QUESTIONS_PAR_LECON)]
                jour_prevu = date + timedelta(days=jour - 1)
                nouvelles = [_ligne(q, matiere_nom=nom, lecon_nom=nom_lecon, jour=jour, date_generation=date) for q in questions]
                lignes += nouvelles
                branche = {}
                if type_source == 'quiz':
                    for ligne in nouvelles:
                        placer(ligne)
                    if nom == CULTURE_GENERALE:
                        continue  # plan établi plus bas : les questions de cette leçon sont parties dans plusieurs autres
                    branche = {colonne: nouvelles[0][colonne] for colonne in HIERARCHIE[:3]}
                lecons.append({
                    **branche,
                    'nom': nom_lecon, 'matiere_nom': nom, 'type_lecon': type_source, 'ordre': 100 + ordre,
                    'description': f'{QUESTIONS_PAR_LECON} questions : {themes[numero][0].lower()}',
                    'nombre_questions': len(questions), 'jour': jour, 'date_prevue': jour_prevu, 'date_generation': date,
                })

            if type_source == 'quiz' and nom == CULTURE_GENERALE:
                lecons += lecons_de_la_hierarchie(lignes, date)

    examens = {}
    for epreuve, composants in EXAMENS:
        noms = {code: nom for code, nom, _ in MATIERES}
        questions = [(f'{noms[c]} : {theme}', q) for c in composants for theme, q in reserves[c]]
        random.Random(date.toordinal()).shuffle(questions)
        examens[epreuve] = [_ligne(
            q, matiere_combinee=epreuve, theme=theme, difficulte='moyen', temps_limite_secondes=90 if q['type'] != 'choix_multiple' else 120,
            active='OUI', validee='OUI', date_generation=date) for theme, q in questions]
    return sources['quiz'], sources['evaluation'], examens, lecons


HIERARCHIE = ('categorie_nom', 'sous_categorie_nom', 'domaine_nom', 'lecon_nom')


def placer(ligne):
    """Donne à une question de quiz sa place dans la hiérarchie ; en culture générale, la leçon change aussi"""
    if ligne['matiere_nom'] == CULTURE_GENERALE:
        place = ranger(ligne['texte'], ligne['explication'], ligne['lecon_nom'])
    else:
        place = regrouper(ligne['matiere_nom'], ligne['lecon_nom'])
    ligne.update(zip(HIERARCHIE, place))


def lecons_de_la_hierarchie(lignes, date):
    """Plan de la culture générale : une ligne par leçon, avec le nombre de questions ajoutées cette semaine"""
    comptes = Counter(tuple(ligne[colonne] for colonne in HIERARCHIE) for ligne in lignes)
    return [{**dict(zip(HIERARCHIE, place)), 'nom': place[-1], 'matiere_nom': CULTURE_GENERALE, 'type_lecon': 'quiz', 'ordre': 100 + ordre,
             'description': f'{place[1]} : {place[-1].lower()}', 'nombre_questions': nombre, 'date_generation': date}
            for ordre, (place, nombre) in enumerate(sorted(comptes.items()), start=1)]


def _ligne(question, **autres):
    lettres = 'abcd'
    ligne = {'texte': question['texte'], 'type_question': question['type'], 'explication': question['explication'], **autres}
    ligne.update({f'choix_{lettres[i]}': c for i, c in enumerate(question['choix'])})
    if question['type'] == 'vrai_faux':
        ligne['bonne_reponse'] = question['reponse']
    elif question['choix']:
        ligne['bonne_reponse'] = ','.join(lettres[i].upper() for i in question['bonnes'])
    else:
        ligne['reponse_attendue'] = question['reponse']
        ligne['correction_mode'] = 'exacte'
    return ligne


# --- Écriture ---------------------------------------------------------------------------------------------------

ENTETE = PatternFill('solid', fgColor='1E3A8A')
LARGEURS = {'texte': 80, 'texte_question': 80, 'explication': 55, 'lecon_nom': 38, 'nom': 42, 'description': 55, 'theme': 45}


def ecrire_feuille(feuille, colonnes, lignes):
    feuille.append(colonnes)
    for ligne in lignes:
        feuille.append([ligne.get(colonne) for colonne in colonnes])
    for cellule in feuille[1]:
        cellule.font, cellule.fill = Font(bold=True, color='FFFFFF'), ENTETE
        cellule.alignment = Alignment(horizontal='center')
    # Un texte qui commence par « = » n'est pas une formule
    for rangee in feuille.iter_rows(min_row=2):
        for cellule in rangee:
            if isinstance(cellule.value, str):
                cellule.data_type = 's'
            elif hasattr(cellule.value, 'isoformat'):
                cellule.number_format = 'YYYY-MM-DD'
    for numero, colonne in enumerate(colonnes, start=1):
        feuille.column_dimensions[get_column_letter(numero)].width = LARGEURS.get(colonne, 18)
    feuille.freeze_panes = 'A2'
    feuille.auto_filter.ref = feuille.dimensions


def ecrire_notes(classeur, titre, notes):
    feuille = classeur.create_sheet(titre)
    for note in notes:
        feuille.append([note] if isinstance(note, str) else list(note))
    feuille['A1'].font = Font(bold=True, size=13)
    feuille.column_dimensions['A'].width = 60
    for lettre in 'BCDEF':
        feuille.column_dimensions[lettre].width = 18


def ecrire_lot(dossier, date, lots, par_jour, jours):
    """Écrit les classeurs de questions et renvoie [(chemin, nombre de questions)]"""
    quiz, evaluations, examens, _ = lots
    noms = {code: nom for code, nom, _ in MATIERES}
    ecrits = []
    for type_source, contenus, libelle in (('quiz', quiz, 'Questions de quiz'), ('evaluation', evaluations, "Questions d'évaluation"),
                                           ('examen', examens, "Questions d'examen national")):
        for code, lignes in contenus.items():
            chemin = Path(dossier) / DOSSIERS[type_source] / f'{type_source}_{code}_{date.isoformat()}.xlsx'
            chemin.parent.mkdir(parents=True, exist_ok=True)
            classeur = Workbook()
            feuille = classeur.active
            feuille.title = 'Questions'
            if type_source == 'examen':
                colonnes = COLONNES_EXAMEN
            elif type_source == 'quiz':
                colonnes = ['texte_question', *COLONNES]
                lignes = [{**ligne, 'texte_question': ligne['texte']} for ligne in lignes]
            else:
                colonnes = ['texte', *COLONNES]
            ecrire_feuille(feuille, colonnes, lignes)
            ecrire_notes(classeur, 'Instructions', [
                f'{libelle} : {noms.get(code, code)}',
                ('Date de génération', date.strftime('%d/%m/%Y')),
                ('Nombre de questions', len(lignes)),
                *([] if type_source == 'examen' else [
                    ('Par jour', par_jour), ('Nombre de jours', jours),
                    ('Semaine couverte', f"{date.strftime('%d/%m/%Y')} au {(date + timedelta(days=jours - 1)).strftime('%d/%m/%Y')}")]),
                '',
                'Import : administration > page des questions > « Importer Excel », ou commande seed_questions --dossier.',
                'Une question déjà présente dans la même leçon (ou, pour les examens, dans la même épreuve) est ignorée.',
                'Les leçons absentes sont créées pendant l\'import.',
            ])
            classeur.save(chemin)
            ecrits.append((chemin, len(lignes)))
    return ecrits


def ecrire_lecons(dossier, date, lots, par_jour, jours):
    """Plan des leçons : importable (feuille « Lecons ») et calcul du nombre de leçons par matière"""
    lecons = lots[3]
    classeur = Workbook()
    feuille = classeur.active
    feuille.title = 'Lecons'
    ecrire_feuille(feuille, ['nom', 'matiere_nom', 'type_lecon', 'categorie_nom', 'sous_categorie_nom', 'domaine_nom', 'description', 'ordre', 'nombre_questions', 'jour', 'date_prevue', 'date_generation'], lecons)

    calcul = classeur.create_sheet('Calcul')
    ecrire_feuille(calcul, ['matiere_nom', 'type_lecon', 'questions_par_jour', 'jours', 'questions_par_semaine', 'questions_par_lecon',
                            'lecons_necessaires', 'lecons_par_jour', 'date_generation'], [
        {'matiere_nom': nom, 'type_lecon': type_lecon, 'questions_par_jour': par_jour, 'jours': jours, 'questions_par_semaine': par_jour * jours,
         'questions_par_lecon': QUESTIONS_PAR_LECON, 'lecons_necessaires': par_jour * jours // QUESTIONS_PAR_LECON,
         'lecons_par_jour': par_jour // QUESTIONS_PAR_LECON, 'date_generation': date}
        for _, nom, _ in MATIERES for type_lecon in ('quiz', 'evaluation')])
    ecrire_notes(classeur, 'Instructions', [
        'Leçons nécessaires pour ranger les questions de la semaine',
        ('Date de génération', date.strftime('%d/%m/%Y')),
        ('Leçons au total', len(lecons)),
        '',
        f'Une leçon contient {QUESTIONS_PAR_LECON} questions, le maximum d\'une tentative.',
        f'{par_jour} questions par jour = {par_jour // QUESTIONS_PAR_LECON} leçons par jour, pour chaque matière et chaque type.',
        'Quiz de culture générale : les questions sont réparties par pays et par domaine, les leçons sont donc de taille variable.',
        'Import facultatif : administration > Import Excel > « Jeu de données complet ».',
        'L\'import des questions crée lui-même les leçons manquantes.',
    ])
    chemin = Path(dossier) / f'plan_lecons_{date.isoformat()}.xlsx'
    chemin.parent.mkdir(parents=True, exist_ok=True)
    classeur.save(chemin)
    return chemin
