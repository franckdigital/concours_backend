"""Aptitude verbale : lexique et conjugaison."""
from .base import associations, avec, cle, depuis, infini, maj, melange, qcm, vf
from .donnees_francais import (
    CATEGORIES, CONSTRUCTIONS, DEFINITIONS, EXPRESSIONS, FEMININS, HOMOPHONES, NATURES, ORTHOGRAPHE, PLURIELS,
    PROVERBES, RACINES, SENS,
)

# --- Synonymes et antonymes -------------------------------------------------------------------------------------

VERBES_RE = {'accroître', 'admettre', 'contraindre', 'convaincre', 'construire', 'défendre', 'joindre', 'nuire',
             'prédire', 'réduire', 'restreindre'}
NOMS = set('''accord adepte allégresse apathie certitude coutume croissance déclin défaite désordre discorde ébauche égalité éloge
ennui erreur fléau fureur hâte hausse indigence labeur litige mélancolie mensonge obstacle pénurie préjudice probité profit
prospérité querelle ruse solidarité succès vacarme vice zèle'''.split())


def _classe(mot):
    if mot in VERBES_RE or (mot.endswith(('er', 'ir')) and mot not in ('étranger', 'léger', 'singulier')):
        return 'verbe'
    return 'nom' if mot in NOMS else 'adjectif'


_famille = {}


def _racine(mot):
    mot = cle(mot)
    while _famille.get(mot, mot) != mot:
        mot = _famille[mot]
    return mot


for _mot, _synonyme, _ in SENS:
    _famille[_racine(_mot)] = _racine(_synonyme)


# Mots trop proches pour figurer dans une même question, au-delà des synonymes de la table
for _proches in '''litige querelle discorde|hausse croissance prospérité|profit prospérité|énorme immense considérable ample|bref concis laconique|exact franc véridique
clair limpide explicite manifeste transparent|calme tranquille pacifique|obscur confus énigmatique clandestin sombre trouble|sage prudent|courageux audacieux
célèbre fameux|triste mélancolie découragé morose|rapide agile|habituel quotidien commun ordinaire banal|rare exceptionnel singulier|robuste puissant solide
méticuleux diligent zélé assidu|fidèle franc|honnête équitable|fragile précaire chétif|détester mépriser|créer construire instaurer|abolir prohiber interdire
réduire restreindre atténuer affaiblir abréger|accroître intensifier accélérer grandir|interrompre achever|négliger oublier|louer admirer honorer approuver|approuver accepter autoriser
encourager inciter|irriter entraver oppresser affliger nuire|séparer disperser|cacher dissimuler taire|faible fragile|essentiel indispensable important principal
minuscule infime|néfaste dangereux insalubre|insensé fou|joie gaieté|tristesse misère|lent lourd|défaite échec perte|hostile malveillant|aimable amical bienveillant poli
abondant nombreux|rebelle hostile|arrogant insolent|ancien vétuste|éphémère variable instable versatile temporaire|durable constant stable perpétuel|détruire anéantir
simple facile aisé|pénible difficile compliqué ardu|faux erroné mensonger imaginaire|vrai réel authentique|doute incertain|avare économe|fatigué exténué las'''.replace('\n', '|').split('|'):
    _premier, *_autres = _proches.split()
    for _mot in _autres:
        if _racine(_mot) != _racine(_premier):
            _famille[_racine(_mot)] = _racine(_premier)


def synonymes(a, b):
    """Vrai si les deux mots sont reliés dans la table, même indirectement"""
    return _racine(a) == _racine(b)


ANTONYMES = {cle(m): a for m, s, a in SENS if a}
CLASSES = {c: [m for m in SENS if _classe(m[0]) == c] for c in ('verbe', 'nom', 'adjectif')}


def contraires(a, b):
    return bool(ANTONYMES.get(cle(a))) and synonymes(ANTONYMES[cle(a)], b)


def _memes(m):
    return CLASSES[_classe(m[0])]


def synonyme(alea, m, _):
    return qcm(alea, f'Quel mot a le sens le plus proche de « {m[0]} » ?', maj(m[1]),
               [maj(x[1]) for x in _memes(m) if not synonymes(x[1], m[0])], f'« {maj(m[0])} » et « {m[1]} » sont synonymes.')


def synonyme_inverse(alea, m, _):
    return qcm(alea, f'Par quel mot peut-on remplacer « {m[1]} » sans changer le sens ?', maj(m[0]),
               [maj(x[0]) for x in _memes(m) if not synonymes(x[0], m[1])], f'« {maj(m[1])} » et « {m[0]} » sont synonymes.')


def antonyme(alea, m, _):
    if not m[2]:
        return None
    return qcm(alea, f'Quel est le contraire de « {m[0]} » ?', maj(m[2]),
               [maj(x[2]) for x in _memes(m) if x[2] and not synonymes(x[2], m[2])], f'« {maj(m[0])} » s\'oppose à « {m[2]} ».')


def antonyme_inverse(alea, m, _):
    if not m[2]:
        return None
    return qcm(alea, f'À quel mot « {m[2]} » s\'oppose-t-il ?', maj(m[0]),
               [maj(x[0]) for x in _memes(m) if x[2] and not synonymes(x[2], m[2]) and not synonymes(x[0], m[0])], f'« {maj(m[2])} » est le contraire de « {m[0]} ».')


def antonyme_vf(alea, m, _):
    if not m[2]:
        return None
    return vf(f'« {maj(m[0])} » et « {m[1]} » sont des mots de sens contraire.', False, 'Ces deux mots sont synonymes.') if alea.random() < 0.5 \
        else vf(f'« {maj(m[0])} » et « {m[2]} » sont des mots de sens contraire.', True, 'Ces deux mots sont antonymes.')


def par_classe(sujet, colonne, valable):
    return melange(*[associations(sujet, [(m[0], m[colonne]) for m in CLASSES[c]], ' / ', valable, 'Paires exactes : ',
                                  ('quelle est la seule paire correcte ?', 'quelle paire est incorrecte ?')) for c in CLASSES])


# --- Conjugaison ------------------------------------------------------------------------------------------------

PRONOMS = ['je', 'tu', 'il', 'nous', 'vous', 'ils']
PERSONNES = ['1re personne du singulier', '2e personne du singulier', '3e personne du singulier',
             '1re personne du pluriel', '2e personne du pluriel', '3e personne du pluriel']
IMPARFAIT = ['ais', 'ais', 'ait', 'ions', 'iez', 'aient']
FUTUR = ['ai', 'as', 'a', 'ons', 'ez', 'ont']
SUBJONCTIF = ['e', 'es', 'e', 'ions', 'iez', 'ent']
PASSE = {'a': ['ai', 'as', 'a', 'âmes', 'âtes', 'èrent'], 'i': ['is', 'is', 'it', 'îmes', 'îtes', 'irent'],
         'u': ['us', 'us', 'ut', 'ûmes', 'ûtes', 'urent'], 'in': ['ins', 'ins', 'int', 'înmes', 'întes', 'inrent']}
AVOIR = ['ai', 'as', 'a', 'avons', 'avez', 'ont']
ETRE = ['suis', 'es', 'est', 'sommes', 'êtes', 'sont']

PREMIER = '''accepter accorder adopter aider aimer apporter assister calculer casser compter conseiller consulter continuer contrôler couper
créer danser décider demander dessiner discuter donner écouter étudier expliquer fermer former gagner garder habiter inviter laver
marcher montrer observer organiser oublier parler participer passer penser poser préparer présenter prouver raconter refuser regarder
respecter signer tourner travailler traverser trouver utiliser voter voyager manger nager partager ranger corriger placer commencer avancer
annoncer remplacer lancer'''.split()
DEUXIEME = '''finir choisir réussir grandir obéir remplir bâtir réfléchir punir saisir établir fournir garantir définir réunir unir agir
élargir investir applaudir accomplir enrichir nourrir vieillir ralentir'''.split()

# infinitif : présent | radical imparfait | radical futur | type et radical du passé simple | subjonctif (radical, radical nous/vous) | participe | auxiliaire
IRREGULIERS = {
    'être': ('suis es est sommes êtes sont', 'ét', 'ser', ('u', 'f'), 'sois sois soit soyons soyez soient', 'été', 'a'),
    'avoir': ('ai as a avons avez ont', 'av', 'aur', ('u', 'e'), 'aie aies ait ayons ayez aient', 'eu', 'a'),
    'aller': ('vais vas va allons allez vont', 'all', 'ir', ('a', 'all'), 'aille ailles aille allions alliez aillent', 'allé', 'e'),
    'faire': ('fais fais fait faisons faites font', 'fais', 'fer', ('i', 'f'), 'fasse fasses fasse fassions fassiez fassent', 'fait', 'a'),
    'dire': ('dis dis dit disons dites disent', 'dis', 'dir', ('i', 'd'), ('dis', 'dis'), 'dit', 'a'),
    'pouvoir': ('peux peux peut pouvons pouvez peuvent', 'pouv', 'pourr', ('u', 'p'), 'puisse puisses puisse puissions puissiez puissent', 'pu', 'a'),
    'vouloir': ('veux veux veut voulons voulez veulent', 'voul', 'voudr', ('u', 'voul'), 'veuille veuilles veuille voulions vouliez veuillent', 'voulu', 'a'),
    'devoir': ('dois dois doit devons devez doivent', 'dev', 'devr', ('u', 'd'), ('doiv', 'dev'), 'dû', 'a'),
    'savoir': ('sais sais sait savons savez savent', 'sav', 'saur', ('u', 's'), ('sach', 'sach'), 'su', 'a'),
    'voir': ('vois vois voit voyons voyez voient', 'voy', 'verr', ('i', 'v'), ('voi', 'voy'), 'vu', 'a'),
    'venir': ('viens viens vient venons venez viennent', 'ven', 'viendr', ('in', 'v'), ('vienn', 'ven'), 'venu', 'e'),
    'prendre': ('prends prends prend prenons prenez prennent', 'pren', 'prendr', ('i', 'pr'), ('prenn', 'pren'), 'pris', 'a'),
    'mettre': ('mets mets met mettons mettez mettent', 'mett', 'mettr', ('i', 'm'), ('mett', 'mett'), 'mis', 'a'),
    'partir': ('pars pars part partons partez partent', 'part', 'partir', ('i', 'part'), ('part', 'part'), 'parti', 'e'),
    'écrire': ('écris écris écrit écrivons écrivez écrivent', 'écriv', 'écrir', ('i', 'écriv'), ('écriv', 'écriv'), 'écrit', 'a'),
    'lire': ('lis lis lit lisons lisez lisent', 'lis', 'lir', ('u', 'l'), ('lis', 'lis'), 'lu', 'a'),
    'recevoir': ('reçois reçois reçoit recevons recevez reçoivent', 'recev', 'recevr', ('u', 'reç'), ('reçoiv', 'recev'), 'reçu', 'a'),
    'connaître': ('connais connais connaît connaissons connaissez connaissent', 'connaiss', 'connaîtr', ('u', 'conn'), ('connaiss', 'connaiss'), 'connu', 'a'),
    'vivre': ('vis vis vit vivons vivez vivent', 'viv', 'vivr', ('u', 'véc'), ('viv', 'viv'), 'vécu', 'a'),
    'suivre': ('suis suis suit suivons suivez suivent', 'suiv', 'suivr', ('i', 'suiv'), ('suiv', 'suiv'), 'suivi', 'a'),
    'croire': ('crois crois croit croyons croyez croient', 'croy', 'croir', ('u', 'cr'), ('croi', 'croy'), 'cru', 'a'),
    'boire': ('bois bois boit buvons buvez boivent', 'buv', 'boir', ('u', 'b'), ('boiv', 'buv'), 'bu', 'a'),
    'rendre': ('rends rends rend rendons rendez rendent', 'rend', 'rendr', ('i', 'rend'), ('rend', 'rend'), 'rendu', 'a'),
}
DERIVES = {  # dérivé : (modèle, partie remplacée du modèle, nouvelle partie, auxiliaire)
    'apprendre': ('prendre', 'pr', 'appr', 'a'), 'comprendre': ('prendre', 'pr', 'compr', 'a'), 'surprendre': ('prendre', 'pr', 'surpr', 'a'),
    'permettre': ('mettre', 'm', 'perm', 'a'), 'promettre': ('mettre', 'm', 'prom', 'a'), 'soumettre': ('mettre', 'm', 'soum', 'a'),
    'transmettre': ('mettre', 'm', 'transm', 'a'), 'obtenir': ('venir', 'v', 'obt', 'a'), 'tenir': ('venir', 'v', 't', 'a'),
    'maintenir': ('venir', 'v', 'maint', 'a'), 'soutenir': ('venir', 'v', 'sout', 'a'), 'devenir': ('venir', 'v', 'dev', 'e'),
    'revenir': ('venir', 'v', 'rev', 'e'), 'vendre': ('rendre', 'r', 'v', 'a'), 'attendre': ('rendre', 'r', 'att', 'a'),
    'entendre': ('rendre', 'r', 'ent', 'a'), 'descendre': ('rendre', 'r', 'desc', 'e'), 'défendre': ('rendre', 'r', 'déf', 'a'),
    'décrire': ('écrire', 'é', 'dé', 'a'), 'inscrire': ('écrire', 'é', 'ins', 'a'), 'relire': ('lire', 'l', 'rel', 'a'),
    'élire': ('lire', 'l', 'él', 'a'), 'poursuivre': ('suivre', 's', 'pours', 'a'), 'survivre': ('vivre', 'v', 'surv', 'a'),
    'reconnaître': ('connaître', 'c', 'rec', 'a'),
}


def _conjuguer(verbe):
    """Toutes les formes d'un verbe : {temps: [six formes]}"""
    if verbe in DERIVES:
        modele, ancien, nouveau, auxiliaire = DERIVES[verbe]
        p, imp, fut, (type_ps, ps), subj, part, _ = IRREGULIERS[modele]
        n = len(ancien)

        def change(x):
            return nouveau + x[n:] if x.startswith(ancien) else x
        p, imp, fut, part = ' '.join(map(change, p.split())), change(imp), change(fut), change(part)
        ps, subj = change(ps), tuple(map(change, subj))
    elif verbe in IRREGULIERS:
        p, imp, fut, (type_ps, ps), subj, part, auxiliaire = IRREGULIERS[verbe]
    else:
        auxiliaire, radical, fut = 'a', verbe[:-2], verbe
        if verbe in DEUXIEME:
            p = ' '.join(radical + x for x in ['is', 'is', 'it', 'issons', 'issez', 'issent'])
            imp, type_ps, ps, subj, part = radical + 'iss', 'i', radical, (radical + 'iss',) * 2, radical + 'i'
        else:
            doux = {'g': radical + 'e', 'c': radical[:-1] + 'ç'}.get(radical[-1], radical)  # nous mangeons, nous plaçons
            p = ' '.join([radical + 'e', radical + 'es', radical + 'e', doux + 'ons', radical + 'ez', radical + 'ent'])
            imp, type_ps, ps, subj, part = doux, 'a', doux, (radical,) * 2, radical + 'é'

    def devant_i(r):  # nous mangions, nous placions ; mais je mangeais, je plaçais
        return verbe[:-2] if verbe in PREMIER else r
    if verbe == 'nourrir':
        fut = 'nourrir'
    subjonctif = subj.split() if isinstance(subj, str) else [(subj[1] if i in (3, 4) else subj[0]) + t for i, t in enumerate(SUBJONCTIF)]
    accord = part if auxiliaire == 'a' else part + 's'
    aux = AVOIR if auxiliaire == 'a' else ETRE
    return {
        'au présent de l\'indicatif': p.split(),
        'à l\'imparfait': [(devant_i(imp) if i in (3, 4) else imp) + t for i, t in enumerate(IMPARFAIT)],
        'au futur simple': [fut + t for t in FUTUR],
        'au conditionnel présent': [fut + t for t in IMPARFAIT],
        'au passé simple': [(verbe[:-2] if verbe in PREMIER and t == 'èrent' else ps) + t for t in PASSE[type_ps]],
        'au subjonctif présent': subjonctif,
        'au passé composé': [f'{aux[i]} {part if i < 3 else accord}' for i in range(6)],
    }


FORMES = {v: _conjuguer(v) for v in [*PREMIER, *DEUXIEME, *IRREGULIERS, *DERIVES]}


def _avec_pronom(personne, forme):
    if personne == 0 and cle(forme)[0] in 'aeiouh':
        return "j'" + forme
    return f'{PRONOMS[personne]} {forme}'


def conjugaison(*temps):
    def fabrique(alea):
        verbe, t, i = alea.choice(list(FORMES)), alea.choice(temps), alea.randrange(6)
        formes = FORMES[verbe]
        bonne = _avec_pronom(i, formes[t][i])
        autres = [_avec_pronom(i, formes[x][i]) for x in formes if x != t]
        return qcm(alea, f'Comment se conjugue « {verbe} » {t}, à la {PERSONNES[i]} ?', bonne, autres, f'{maj(t)} : {", ".join(_avec_pronom(k, f) for k, f in enumerate(formes[t]))}.')
    return infini(fabrique)


NOMS_TEMPS = {t: maj(t[2:] if t.startswith("à l'") else 'le ' + t[3:]) for t in FORMES['finir']}


@infini
def reconnaitre_temps(alea):
    verbe, t, i = alea.choice(list(FORMES)), alea.choice(list(NOMS_TEMPS)), alea.randrange(6)
    formes = FORMES[verbe]
    if any(cle(f) == cle(formes[t][i]) for x in formes if x != t for f in [formes[x][i]]):
        return None  # même forme à deux temps : « je finis »
    return qcm(alea, f'À quel temps est conjugué « {verbe} » dans « {_avec_pronom(i, formes[t][i])} » ?', NOMS_TEMPS[t], list(NOMS_TEMPS.values()), f'C\'est la {PERSONNES[i]} : {NOMS_TEMPS[t].lower()}.')


ORIGINES = {}
for _v, _formes in FORMES.items():
    for _f in _formes.values():
        for _x in _f:
            ORIGINES.setdefault(cle(_x), set()).add(_v)


@infini
def infinitif(alea):
    verbe, t, i = alea.choice([*IRREGULIERS, *DERIVES]), alea.choice(list(NOMS_TEMPS)), alea.randrange(6)
    forme = FORMES[verbe][t][i]
    if len(ORIGINES[cle(forme)]) > 1:
        return None  # « je suis » : être ou suivre
    return qcm(alea, f'De quel verbe vient la forme « {_avec_pronom(i, forme)} » ?', maj(verbe), [maj(v) for v in [*IRREGULIERS, *DERIVES]], f'« {maj(verbe)} » {t}, {PERSONNES[i]}.')


# --- Formes et accords ------------------------------------------------------------------------------------------

def _faux_pluriels(mot):
    racine = mot.split(' (')[0]
    return [racine + 's', racine + 'x', racine, racine + 'es', racine[:-1] + 'ux', racine[:-2] + 'aux', racine[:-1] + 'aux']


def pluriel(alea, m, liste):
    return qcm(alea, f'Quel est le pluriel de « {m[0]} » ?', m[1], [x for x in _faux_pluriels(m[0]) if x != m[1]][:5] if ' ' not in m[0].split(' (')[0] and '-' not in m[0]
               else _faux_composes(m), f'Singulier : {m[0]} ; pluriel : {m[1]}.')


def _faux_composes(m):
    sep = '-' if '-' in m[0] else ' '
    mots = m[0].split(sep)
    return [x for x in (m[0], m[0] + 's', sep.join([mots[0] + 's', *mots[1:]]), sep.join(x + 's' for x in mots), sep.join([mots[0] + 'x', *mots[1:]])) if x != m[1]]


def feminin(alea, m, liste):
    r = m[0].split(' (')[0]
    faux = [r + 'e', r + 'esse', r[:-1] + 'se', r[:-3] + 'trice' if r.endswith('eur') else r + 'te', r[:-1] + 'sse', r[:-1] + 've', r + 'ne', r + 'le']
    connus = [x[1] for x in liste]
    return qcm(alea, f'Quel est le féminin de « {m[0]} » ?', m[1], [f for f in faux if f not in connus], f'« {m[0]} » devient « {m[1]} ».')


SUJETS = [(a, g, n) for g, n, noms in [
    ('m', 's', 'Le dossier;Le rapport;Le projet;Le courrier;Le contrat;Le devis;Le texte;Le formulaire;Le document;Le compte rendu'),
    ('f', 's', 'La lettre;La décision;La demande;La mesure;La liste;La convention;La proposition;La facture;La requête;La note'),
    ('m', 'p', 'Les dossiers;Les rapports;Les projets;Les courriers;Les contrats;Les formulaires;Les textes;Les documents;Les résultats;Les comptes rendus'),
    ('f', 'p', 'Les lettres;Les décisions;Les demandes;Les mesures;Les listes;Les conventions;Les propositions;Les factures;Les requêtes;Les notes')]
    for a in noms.split(';')]
PARTICIPES = '''présenté accepté refusé annoncé contrôlé préparé choisi retenu perdu attendu modifié oublié examiné évalué signalé
écarté vérifié reçu'''.split()
COMPLEMENTS = ['hier', 'ce matin', 'par la commission', 'par le directeur', 'avant midi', 'lundi dernier', 'sans difficulté', 'par erreur']


@infini
def accord_participe(alea):
    sujet, g, n = alea.choice(SUJETS)
    p, c = alea.choice(PARTICIPES), alea.choice(COMPLEMENTS)
    formes = {'ms': p, 'fs': p + 'e', 'mp': p + 's', 'fp': p + 'es'}
    aux = alea.choice(['a été', 'sera', 'avait été', 'fut'] if n == 's' else ['ont été', 'seront', 'avaient été', 'furent'])
    if aux in ('sera', 'seront'):
        c = alea.choice(['demain', 'par la commission', 'par le directeur', 'avant midi', 'lundi prochain', 'sans difficulté'])
    return qcm(alea, f'Complétez : « {sujet} {aux} ... {c}. »', formes[g + n], [f for k, f in formes.items() if k != g + n],
               f'Avec « être », le participe passé s\'accorde avec le sujet, ici {"féminin" if g == "f" else "masculin"} {"pluriel" if n == "p" else "singulier"}.')


@infini
def accord_cod(alea):
    sujet, g, n = alea.choice(SUJETS)
    nom = sujet[0].lower() + sujet[1:]
    p = alea.choice(['présenté', 'accepté', 'refusé', 'annoncé', 'contrôlé', 'préparé', 'choisi', 'retenu', 'attendu', 'oublié', 'examiné', 'évalué', 'vérifié'])
    qui = alea.choice(['nous avons', 'ils ont', 'le jury a', 'la directrice a', 'vous avez', 'les agents ont'])
    formes = {'ms': p, 'fs': p + 'e', 'mp': p + 's', 'fp': p + 'es'}
    if alea.random() < 0.6:
        que = "qu'" if qui.startswith('ils') else 'que '
        return qcm(alea, f'Complétez : « Voici {nom} {que}{qui} ... »', formes[g + n], [f for k, f in formes.items() if k != g + n],
                   'Avec « avoir », le participe s\'accorde avec le complément d\'objet direct placé avant lui.')
    return qcm(alea, f'Complétez : « {maj(qui)} ... {nom}. »', p, [f for f in formes.values() if f != p],
               'Avec « avoir », le participe reste invariable si le complément d\'objet direct est placé après lui.')


# --- Choix du mot juste -----------------------------------------------------------------------------------------

def phrase(alea, h, _):
    return qcm(alea, f'Quel mot complète correctement cette phrase : « {h[0].replace("___", "...")} »', h[1], h[2].split(' ; '), f'Phrase correcte : « {h[0].replace("___", h[1].split(" (")[0]).replace("' ", "'")} »')


def nature(alea, m, liste):
    return qcm(alea, f'Quelle est la nature grammaticale de « {m[0]} » ?', maj(m[1]), sorted({maj(x[1]) for x in liste}), f'« {m[0]} » : {m[1]}.')


@infini
def trouver_nature(alea):
    bon = alea.choice(NATURES)
    autres = alea.sample([m for m in NATURES if m[1] != bon[1]], 3)
    tous = alea.sample([bon, *autres], 4)
    return qcm(alea, f"Lequel de ces mots est {'une' if bon[1].split()[0] in ('préposition', 'conjonction', 'interjection') else 'un'} {bon[1]} : {', '.join(f'« {m[0]} »' for m in tous)} ?",
               bon[0], [m[0] for m in autres], ' ; '.join(f'{m[0]} : {m[1]}' for m in tous) + '.')


FAUTES = [(m[0], f) for m in ORTHOGRAPHE for f in m[1].split(' ; ')]


@infini
def orthographe(alea):
    quatre = alea.sample(ORTHOGRAPHE, 4)
    fautes = [alea.choice(m[1].split(' ; ')) for m in quatre]
    if alea.random() < 0.5:
        mots = [quatre[0][0], *fautes[1:]]
        question = 'Quel mot est correctement orthographié'
    else:
        mots = [fautes[0], *(m[0] for m in quatre[1:])]
        question = 'Quel mot est mal orthographié'
    return qcm(alea, f"{question} : {', '.join(alea.sample(mots, 4))} ?", mots[0], mots[1:], f"Orthographe correcte : {', '.join(m[0] for m in quatre)}.")


def graphie(alea, m, _):
    return qcm(alea, f'Quelle est la bonne orthographe : {", ".join(sorted([m[0], *m[1].split(" ; ")]))} ?', m[0], m[1].split(' ; '), f'On écrit « {m[0]} ».')


# --- Sens des mots et des expressions ---------------------------------------------------------------------------

def definition(alea, m, liste):
    return qcm(alea, f'Que signifie « {m[0]} » ?', m[1], [x[1] for x in liste], f'« {maj(m[0])} » : {m[1][0].lower() + m[1][1:]}.')


def mot_defini(alea, m, liste):
    return qcm(alea, f'Quel mot correspond à cette définition : « {m[1]} » ?', maj(m[0]), [maj(x[0]) for x in liste], f'« {maj(m[0])} » : {m[1][0].lower() + m[1][1:]}.')


def expression(alea, m, liste):
    return qcm(alea, f'Que veut dire l\'expression « {m[0]} » ?', m[1], [x[1] for x in liste], f'« {m[0]} » : {m[1][0].lower() + m[1][1:]}.')


def expression_inverse(alea, m, liste):
    return qcm(alea, f'Quelle expression a ce sens : « {m[1]} » ?', m[0], [x[0] for x in liste], f'« {m[0]} » : {m[1][0].lower() + m[1][1:]}.')


def proverbe(alea, m, liste):
    return qcm(alea, f'Complétez le proverbe : « {m[0]} ... »', m[1], [x[1] for x in liste], f'« {m[0]} {m[1]}. »')


def sens_proverbe(alea, m, liste):
    return qcm(alea, f'Quel est le sens du proverbe « {m[0]} {m[1]} » ?', m[2], [x[2] for x in liste], f'{m[2]}.')


def racine(alea, m, liste):
    quoi = 'suffixe' if m[0].startswith('-') else 'préfixe ou premier élément'
    return qcm(alea, f'Que signifie l\'élément « {m[0]} », comme dans « {m[2]} » ?', maj(m[1]), [maj(x[1]) for x in liste], f'{maj(quoi)} « {m[0]} » : {m[1]}.')


def racine_inverse(alea, m, liste):
    meme = [x for x in liste if x[0].startswith('-') == m[0].startswith('-')]
    return qcm(alea, f'Quel élément de formation des mots porte le sens « {m[1]} » ?', m[0], [x[0] for x in meme if x[1] != m[1]], f'« {m[0]} » : {m[1]}, comme dans « {m[2]} ».')


# --- Intrus et analogies ----------------------------------------------------------------------------------------

GROUPES = [(c[0], c[1].split(', ')) for c in CATEGORIES]


@infini
def intrus(alea):
    (nom, mots), (_, ailleurs) = alea.sample(GROUPES, 2)
    trois = alea.sample(mots, 3)
    faux = alea.choice(ailleurs)
    if faux in mots or {nom.split()[-1], _.split()[-1]} <= {'fruits', 'arbres', 'légumes', 'céréales'} and alea.random() < 0.7:
        return None
    quatre = alea.sample([faux, *trois], 4)
    question = alea.choice([f"Trouvez l'intrus : {', '.join(quatre)}.", f"Quel mot n'appartient pas à la même famille que les autres : {', '.join(quatre)} ?"])
    return qcm(alea, question, faux, trois, f'Les trois autres mots désignent {nom}.')


ANALOGIES = [
    *[('contraire', [(m[0], m[2]) for m in CLASSES[c] if m[2]]) for c in CLASSES],
    ('féminin', [(a.split(' (')[0], b) for a, b in FEMININS]),
    ('pluriel', [(a.split(' (')[0], b) for a, b in PLURIELS if a != b]),
    ('lieu de travail', [('enseignant', 'école'), ('médecin', 'hôpital'), ('magistrat', 'tribunal'), ('ouvrier', 'usine'), ('agriculteur', 'champ'), ('maire', 'mairie'),
                         ('préfet', 'préfecture'), ('pharmacien', 'pharmacie'), ('boulanger', 'boulangerie'), ('comédien', 'théâtre'), ('marin', 'navire'), ('libraire', 'librairie'),
                         ('mineur', 'mine'), ('député', 'assemblée'), ('garagiste', 'garage'), ('coiffeur', 'salon de coiffure')]),
    ('petit', [('vache', 'veau'), ('jument', 'poulain'), ('brebis', 'agneau'), ('chèvre', 'chevreau'), ('poule', 'poussin'), ('chatte', 'chaton'), ('lionne', 'lionceau'),
               ('chienne', 'chiot'), ('cane', 'caneton'), ('laie', 'marcassin'), ('biche', 'faon'), ('ourse', 'ourson'), ('éléphante', 'éléphanteau'), ('lapine', 'lapereau')]),
    ('cri', [('chien', 'aboyer'), ('chat', 'miauler'), ('lion', 'rugir'), ('mouton', 'bêler'), ('cheval', 'hennir'), ('loup', 'hurler'), ('éléphant', 'barrir'), ('grenouille', 'coasser'),
             ('corbeau', 'croasser'), ('âne', 'braire'), ('vache', 'meugler'), ('canard', 'cancaner'), ('abeille', 'bourdonner'), ('cochon', 'grogner'), ('pigeon', 'roucouler')]),
]


@infini
def analogie(alea):
    relation, paires = alea.choice(ANALOGIES)
    (a, b), (c, d), *autres = alea.sample(paires, 6)
    if relation == 'contraire' and any(synonymes(d, y) for _, y in autres):
        return None
    return qcm(alea, f'« {maj(a)} » est à « {b} » ce que « {c} » est à...', maj(d), [maj(y) for _, y in autres], f'Même relation ({relation}) : {a} / {b}, {c} / {d}.')


def deux(table):
    return [(x[0], x[1]) for x in table]


THEMES = [
    ('Synonymes', avec(depuis(SENS, synonyme, synonyme_inverse), par_classe('Synonymes', 1, synonymes))),
    ('Antonymes', avec(depuis(SENS, antonyme, antonyme_inverse, antonyme_vf), par_classe('Antonymes', 2, contraires))),
    ('Conjugaison : présent et futur', conjugaison('au présent de l\'indicatif', 'au futur simple', 'au conditionnel présent')),
    ('Conjugaison : passé et subjonctif', conjugaison('à l\'imparfait', 'au passé simple', 'au subjonctif présent', 'au passé composé')),
    ('Reconnaître les verbes et les temps', melange(reconnaitre_temps, infinitif)),
    ('Pluriels et féminins', avec(melange(depuis(PLURIELS, pluriel), depuis(FEMININS, feminin)),
                                  melange(associations('Pluriels', deux(PLURIELS), ' / '), associations('Féminins', deux(FEMININS), ' / ')), 3)),
    ('Accords du participe passé', melange(accord_participe, accord_cod)),
    ('Homophones et nature des mots', avec(melange(depuis([*HOMOPHONES, *CONSTRUCTIONS], phrase), depuis(NATURES, nature)), trouver_nature, 3)),
    ('Orthographe', avec(depuis(ORTHOGRAPHE, graphie), orthographe, 2)),
    ('Sens des mots', avec(depuis(DEFINITIONS, definition, mot_defini), associations('Mots et définitions', deux(DEFINITIONS)), 5)),
    ('Expressions et proverbes', avec(melange(depuis(EXPRESSIONS, expression, expression_inverse), depuis(PROVERBES, proverbe, sens_proverbe)),
                                      associations('Expressions et sens', deux(EXPRESSIONS)), 5)),
    ('Racines grecques et latines', avec(depuis(RACINES, racine, racine_inverse), associations('Éléments de formation des mots', deux(RACINES)), 3)),
    ('Intrus', intrus),
    ('Analogies', analogie),
]
