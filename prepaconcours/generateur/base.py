"""
Socle du générateur de questions.

Un thème est une fonction qui reçoit un tirage au sort (random.Random) et produit des questions, sans fin
(calculs, plannings) ou jusqu'à épuisement de ses données (capitales, auteurs). Une question est un dictionnaire :
texte, type, choix, bonnes (positions des bonnes réponses), reponse (réponse libre ou VRAI/FAUX), explication.
"""
import re
import unicodedata


def cle(texte):
    """Deux textes de même clé sont identiques pour la base : MySQL ignore la casse et les accents"""
    sans_accent = ''.join(c for c in unicodedata.normalize('NFD', str(texte)) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', sans_accent.replace('’', "'").replace('œ', 'oe').replace('æ', 'ae')).strip().lower()


def distincts(valeurs, exclus=()):
    vus, retenus = {cle(x) for x in exclus}, []
    for valeur in valeurs:
        if cle(valeur) not in vus:
            vus.add(cle(valeur))
            retenus.append(valeur)
    return retenus


def qcm(alea, texte, bonne, mauvaises, explication, nombre=4):
    """Choix unique. Renvoie None s'il n'y a pas assez de mauvaises réponses différentes."""
    bonne = str(bonne)
    mauvaises = distincts([str(m) for m in mauvaises], [bonne])
    if len(mauvaises) < nombre - 1:
        return None
    choix = [bonne, *alea.sample(mauvaises, nombre - 1)]
    alea.shuffle(choix)
    return {'texte': texte, 'type': 'choix_unique', 'choix': choix, 'bonnes': [choix.index(bonne)],
            'explication': explication}


def multiple(alea, texte, bonnes, mauvaises, explication):
    """Choix multiple : deux ou trois bonnes réponses, quatre choix au total"""
    bonnes = distincts(bonnes)
    mauvaises = distincts(mauvaises, bonnes)
    if not 2 <= len(bonnes) <= 3 or len(mauvaises) < 4 - len(bonnes):
        return None
    choix = [*bonnes, *alea.sample(mauvaises, 4 - len(bonnes))]
    alea.shuffle(choix)
    return {'texte': texte, 'type': 'choix_multiple', 'choix': choix,
            'bonnes': sorted(choix.index(b) for b in bonnes), 'explication': explication}


def vf(texte, vrai, explication):
    return {'texte': texte, 'type': 'vrai_faux', 'choix': [], 'bonnes': [], 'reponse': 'VRAI' if vrai else 'FAUX',
            'explication': explication}


def court(texte, reponse, explication):
    """Réponse libre, comparée à l'identique (sans tenir compte des majuscules)"""
    return {'texte': texte, 'type': 'texte_court', 'choix': [], 'bonnes': [], 'reponse': str(reponse),
            'explication': explication}


def melange(*themes):
    """Thème qui alterne entre plusieurs autres, et continue tant que l'un d'eux a des questions"""
    def theme(alea):
        en_cours = [t(alea) for t in themes]
        while en_cours:
            for producteur in list(en_cours):
                try:
                    yield next(producteur)
                except StopIteration:
                    en_cours.remove(producteur)
    return theme


def infini(fabrique):
    """Thème sans fin : `fabrique(alea)` renvoie une question à chaque appel"""
    def theme(alea):
        while True:
            yield fabrique(alea)
    return theme


def depuis(donnees, *fabriques):
    """Thème fini : chaque fabrique est appelée une fois par donnée, `fabrique(alea, donnee, donnees)`, dans le désordre"""
    def theme(alea):
        paires = [(f, d) for f in fabriques for d in donnees]
        alea.shuffle(paires)
        for fabrique, donnee in paires:
            yield fabrique(alea, donnee, donnees)
    return theme


def avec(principal, appoint, part=4):
    """Thème principal, avec une question d'appoint (sans fin) toutes les `part`, et elle seule une fois le principal épuisé"""
    def theme(alea):
        a, b = principal(alea), appoint(alea)
        while True:
            for _ in range(part - 1):
                question = next(a, False)
                if question is False:
                    break
                yield question
            yield next(b)
    return theme


def associations(sujet, table, entre=' – ', valable=None, explication='Associations exactes : ', questions=('laquelle de ces associations est exacte ?', 'laquelle de ces associations est fausse ?')):
    """Thème sans fin tiré d'une table de paires : repérer la seule association exacte, ou la seule fausse.
    `valable(a, b)` dit si une paire est juste, quand la table ne suffit pas (synonymes de synonymes)."""
    table = [(a, b) for a, b in table if a and b]
    justes = {(cle(a), cle(b)) for a, b in table}
    valable = valable or (lambda a, b: (cle(a), cle(b)) in justes)

    def fabrique(alea):
        quatre = alea.sample(table, 4)
        if len({cle(b) for _, b in quatre}) < 4 or len({cle(a) for a, _ in quatre}) < 4:
            return None
        exacte = alea.random() < 0.6
        gauche, droite = [a for a, _ in quatre], [b for _, b in quatre]
        if exacte:  # la première paire est juste, les trois autres sont permutées
            droite = [droite[0], droite[2], droite[3], droite[1]]
        else:  # seule la première paire est fausse
            droite[0] = alea.choice([b for _, b in table if cle(b) not in {cle(x) for x in droite}])
        paires = [f'{a}{entre}{b}' for a, b in zip(gauche, droite)]
        verdicts = [valable(a, b) for a, b in zip(gauche, droite)]
        if verdicts != [exacte] + [not exacte] * 3:
            return None
        ordre = alea.sample(paires, 4)
        return qcm(alea, f"{sujet} : {questions[0 if exacte else 1]} {' ; '.join(ordre)}.", paires[0], paires[1:],
                   explication + ' ; '.join(f'{a}{entre}{b}' for a, b in quatre) + '.')
    return infini(fabrique)


def nb(n):
    """12500 -> « 12 500 » ; 2.5 -> « 2,5 »"""
    if isinstance(n, float) and not n.is_integer():
        entier, decimales = f'{n:.2f}'.rstrip('0').split('.')
        return f'{int(entier):,}'.replace(',', ' ') + ',' + decimales
    return f'{int(n):,}'.replace(',', ' ')


def proches(n, ecarts, minimum=0):
    """Mauvaises réponses plausibles autour d'un nombre entier"""
    return [v for v in sorted({n + s * e for e in ecarts for s in (1, -1)} - {n}) if v >= minimum]


def maj(texte):
    return texte[:1].upper() + texte[1:]


def lignes(texte):
    """Table écrite une ligne par élément, colonnes séparées par « | »"""
    return [[c.strip() for c in ligne.split('|')] for ligne in texte.strip().splitlines() if ligne.strip()]


PRENOMS = [
    'Aya', 'Koffi', 'Awa', 'Yao', 'Fatou', 'Moussa', 'Adjoua', 'Kouamé', 'Mariam', 'Issa', 'Akissi', 'Ibrahim',
    'Nadia', 'Serge', 'Aminata', 'Konan', 'Salimata', 'Jean', 'Rokia', 'Olivier', 'Affoué', 'Drissa', 'Clarisse',
    'Bakary', 'Estelle', 'Lassina', 'Grâce', 'Souleymane', 'Prisca', 'Marc',
]
SERVICES = [
    'mairie', 'préfecture', 'trésorerie', 'direction des impôts', 'direction des douanes', 'sous-préfecture',
    'direction régionale de la santé', 'inspection primaire', 'bibliothèque municipale', 'caisse de retraite',
]

_ELISION = re.compile(r"\b([Qq]u|[Dd])e (?=(?:%s)\b)" % '|'.join(p for p in PRENOMS if p[0] in 'AEIO'))


def elider(texte):
    """« que Awa » -> « qu'Awa », « de Issa » -> « d'Issa »"""
    return _ELISION.sub(r"\1'", texte)
