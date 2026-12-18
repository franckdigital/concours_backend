"""Anglais : vocabulaire, grammaire et phrases construites."""
from .base import associations, avec, cle, depuis, infini, maj, melange, qcm, vf
from .donnees_anglais import (
    COMPARATIFS, CONTRAIRES, IRREGULIERS, NATIONALITES, PARTICULES, PLURIELS, PREPOSITIONS, SYNONYMES, USAGES, VOCABULAIRE,
)

ELLES, ILS = ['Awa', 'Mariam', 'My sister', 'The teacher', 'Nadia', 'Her mother'], ['Koffi', 'Yao', 'My brother', 'The manager', 'Issa', 'His father']
PLUSIEURS = ['The students', 'My parents', 'The workers', 'Koffi and Awa', 'The children', 'Our neighbours']


# --- Vocabulaire ------------------------------------------------------------------------------------------------

def vers_francais(alea, m, liste):
    return qcm(alea, f'Que signifie en français « {m[0]} » ?', m[1], [x[1] for x in liste if x[2] == m[2]], f'« {m[0]} » : {m[1]}.')


def vers_anglais(alea, m, liste):
    return qcm(alea, f'Comment dit-on en anglais « {m[1]} » ?', m[0], [x[0] for x in liste if x[2] == m[2]], f'« {m[1]} » : {m[0]}.')


def traduction_vf(alea, m, liste):
    vrai = alea.random() < 0.5
    dit = m[1] if vrai else alea.choice([x[1] for x in liste if x[2] == m[2] and x[1] != m[1]])
    return vf(f'Le mot anglais « {m[0]} » se traduit par « {dit} ».', vrai, f'« {m[0]} » : {m[1]}.')


def themes_vocabulaire(*noms):
    mots = [m for m in VOCABULAIRE if m[2] in noms]
    return avec(depuis(mots, vers_francais, vers_anglais, traduction_vf),
                melange(*[associations('Vocabulaire anglais', [(m[0], m[1]) for m in mots if m[2] == n]) for n in noms]), 5)


def contraire(alea, m, liste):
    return qcm(alea, f'What is the opposite of "{m[0]}"?', m[1], [x for p in liste for x in p if x != m[0]], f'"{maj(m[0])}" is the opposite of "{m[1]}".')


def contraire_inverse(alea, m, liste):
    return qcm(alea, f'Choose the opposite of "{m[1]}":', m[0], [x for p in liste for x in p if x != m[1]], f'"{maj(m[1])}" is the opposite of "{m[0]}".')


def synonyme(alea, m, liste):
    return qcm(alea, f'Which word is closest in meaning to "{m[0]}"?', m[1], [x[1] for x in liste if not {x[0], x[1]} & {m[0], m[1]}], f'"{maj(m[0])}" and "{m[1]}" have a similar meaning.')


def particule(alea, m, liste):
    return qcm(alea, f'Que signifie le verbe « {m[0]} » ?', m[1], [x[1] for x in liste], f'« {m[0]} » : {m[1]}.')


def particule_inverse(alea, m, liste):
    return qcm(alea, f'Quel verbe anglais à particule signifie « {m[1]} » ?', m[0], [x[0] for x in liste], f'« {m[0]} » : {m[1]}.')


# --- Verbes -----------------------------------------------------------------------------------------------------

REGULIERS_FAUX = {'cut': 'cutted', 'put': 'putted', 'cost': 'costed', 'read': 'readed'}


def _faux(v):
    """Formes plausibles mais fausses : « breaked », « broked »"""
    b = v[0]
    return [*v[:5], REGULIERS_FAUX.get(b, b + ('d' if b.endswith('e') else 'ed'))]


def preterit(alea, v, _):
    if v[0] == 'be':
        return None
    return qcm(alea, f'What is the past simple of "to {v[0]}"?', v[1], _faux(v), f'{v[0]}, {v[1]}, {v[2]} : {v[5]}.')


def participe(alea, v, _):
    return qcm(alea, f'What is the past participle of "to {v[0]}"?', v[2], _faux(v), f'{v[0]}, {v[1]}, {v[2]} : {v[5]}.')


def sens_verbe(alea, v, liste):
    return qcm(alea, f'Quel est le sens du verbe irrégulier « {v[0]}, {v[1]}, {v[2]} » ?', maj(v[5]), [maj(x[5]) for x in liste], f'To {v[0]} : {v[5]}.')


@infini
def trois_formes(alea):
    """Repérer la seule série de formes correcte"""
    quatre = alea.sample([v for v in IRREGULIERS if v[0] != 'be'], 4)
    justes = [f'{v[0]}, {v[1]}, {v[2]}' for v in quatre]
    fausses = []
    for v in quatre:
        f = _faux(v)[-1]
        fausses.append(f'{v[0]}, ' + alea.choice([f'{f}, {f}', f'{v[1]}, {f}', f'{f}, {v[2]}']))
    if alea.random() < 0.5:
        series, question = [justes[0], *fausses[1:]], 'Which list of verb forms is correct'
    else:
        series, question = [fausses[0], *justes[1:]], 'Which list of verb forms is incorrect'
    return qcm(alea, f"{question}? {' / '.join(alea.sample(series, 4))}", series[0], series[1:], f"Correct forms: {' / '.join(justes)}.")


# verbe (dans IRREGULIERS ou régulier) et compléments qui vont avec
ACTIONS = {
    'write': ['a letter', 'a long report', 'an email to the mayor'], 'read': ['the newspaper', 'a novel', 'the instructions'], 'buy': ['vegetables', 'a new phone', 'some bread'],
    'sell': ['fruit at the market', 'old books', 'second-hand cars'], 'eat': ['rice', 'fish and attiéké', 'breakfast at home'], 'drink': ['coffee', 'a glass of water', 'orange juice'],
    'drive': ['to work', 'a red car', 'to Yamoussoukro'], 'take': ['the bus', 'an umbrella', 'a photo of the bridge'], 'teach': ['English', 'mathematics', 'history at a high school'],
    'send': ['a message', 'the documents', 'a parcel to Bouaké'], 'see': ['a film', 'the doctor', 'an elephant'], 'sing': ['a song', 'in the choir', 'the national anthem'],
    'speak': ['to the director', 'English', 'at the meeting'], 'make': ['a cake', 'a mistake', 'an important decision'], 'give': ['a lesson', 'some advice', 'money to the poor'],
    'meet': ['the manager', 'some friends', 'the new mayor'], 'pay': ['the bill', 'the taxes', 'the rent'], 'build': ['a house', 'a wall', 'a school'],
    'wear': ['a uniform', 'a white shirt', 'a traditional dress'], 'find': ['a solution', 'a key', 'some money'], 'leave': ['the office', 'home', 'the meeting'],
    'catch': ['the train', 'a fish', 'a cold'], 'choose': ['a book', 'a subject', 'the best candidate'], 'draw': ['a map', 'a picture', 'a plan of the house'],
    'play': ['football', 'the guitar', 'tennis'], 'watch': ['television', 'a match', 'the news'], 'clean': ['the kitchen', 'the office', 'the car'],
    'open': ['the door', 'a shop', 'the window'], 'visit': ['a museum', 'the village', 'some relatives'], 'finish': ['the homework', 'the report', 'the work'],
    'prepare': ['the meeting', 'dinner', 'the budget'], 'sign': ['the contract', 'a letter', 'the agreement'], 'check': ['the list', 'the accounts', 'the results'],
    'help': ['the neighbours', 'the new colleague', 'the children'], 'repair': ['the roof', 'a bicycle', 'the computer'], 'wash': ['the clothes', 'the dishes', 'the car'],
}
FORMES = {v[0]: v[:5] for v in IRREGULIERS}
for _v, _es, _ed, _ing in [('play', 'plays', 'played', 'playing'), ('watch', 'watches', 'watched', 'watching'), ('clean', 'cleans', 'cleaned', 'cleaning'), ('open', 'opens', 'opened', 'opening'),
                           ('visit', 'visits', 'visited', 'visiting'), ('finish', 'finishes', 'finished', 'finishing'), ('prepare', 'prepares', 'prepared', 'preparing'), ('sign', 'signs', 'signed', 'signing'),
                           ('check', 'checks', 'checked', 'checking'), ('help', 'helps', 'helped', 'helping'), ('repair', 'repairs', 'repaired', 'repairing'), ('wash', 'washes', 'washed', 'washing')]:
    FORMES[_v] = [_v, _ed, _ed, _es, _ing]


def _sujet(alea):
    """Sujet, singulier ?, pronom repris, possessif"""
    quoi = alea.randrange(3)
    if quoi == 0:
        return alea.choice(ELLES), True, 'she'
    if quoi == 1:
        return alea.choice(ILS), True, 'he'
    return alea.choice(PLUSIEURS), False, 'they'


def _dedans(sujet):
    """Le sujet en milieu de phrase : « The manager » -> « the manager », « Awa » inchangé"""
    return sujet[0].lower() + sujet[1:] if sujet.split()[0] in ('The', 'My', 'Our', 'His', 'Her') else sujet


def _action(alea):
    verbe = alea.choice(list(ACTIONS))
    return (*FORMES[verbe], alea.choice(ACTIONS[verbe]))


@infini
def temps_present(alea):
    (sujet, un, _), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    if alea.random() < 0.5:
        bonne = es if un else base
        quand = alea.choice(['every day', 'every morning', 'every week', 'on Fridays'])
        return qcm(alea, f'Complete: "{sujet} ... {objet} {quand}."', bonne, [base if un else es, ing, f"{'is' if un else 'are'} {ing}", f"{'are' if un else 'is'} {ing}"],
                   f'Habitude : présent simple{", avec -s à la troisième personne du singulier" if un else ", sans -s au pluriel"}.')
    quand = alea.choice(['at the moment', 'right now', 'now'])
    etre = 'is' if un else 'are'
    return qcm(alea, f'Complete: "Look! {sujet} ... {objet} {quand}."', f'{etre} {ing}', [es, base, f"{'are' if un else 'is'} {ing}", ing, f'{etre} {base}'],
               'Action en cours : présent en be + -ing.')


@infini
def temps_passe(alea):
    (sujet, un, _), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    forme = alea.randrange(3)
    if forme == 0:
        quand = alea.choice(['yesterday', 'last week', 'two days ago', 'last month', 'in 2015'])
        return qcm(alea, f'Complete: "{sujet} ... {objet} {quand}."', passe, [x for x in (base, es, f"{'has' if un else 'have'} {pp}", ing, f'will {base}') if x != passe], 'Moment passé précis : prétérit.')
    if forme == 1:
        a, quand = ('has' if un else 'have'), alea.choice(['already', 'just', 'never'])
        return qcm(alea, f'Complete: "{sujet} ... {quand} ... {objet}."', f'{a} ... {pp}', [f"{'have' if un else 'has'} ... {pp}", f'{a} ... {ing}', f"{'is' if un else 'are'} ... {pp}", *([f'{a} ... {passe}'] if passe != pp else []), *([f'{a} ... {base}'] if base != pp else [])],
                   'Present perfect : have ou has + participe passé.')
    etait = 'was' if un else 'were'
    return qcm(alea, f'Complete: "{sujet} ... {objet} when the phone rang."', f'{etait} {ing}', [f"{'were' if un else 'was'} {ing}", f"{'is' if un else 'are'} {ing}", es if un else base, f"{'has' if un else 'have'} {pp}"],
               'Action en cours dans le passé : was ou were + -ing.')


@infini
def futur_conditions(alea):
    (sujet, un, pronom), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    forme = alea.randrange(4)
    if forme == 0:
        quand = alea.choice(['tomorrow', 'next week', 'next month', 'next year'])
        return qcm(alea, f'Complete: "{sujet} ... {objet} {quand}."', f'will {base}', [f'will {ing}', f'will {es}', f"{'has' if un else 'have'} {pp}", *([passe] if passe != base else [])], 'Futur : will + base verbale.')
    si, (base2, passe2, pp2, es2, ing2, objet2) = alea.choice(['there is enough time', 'the weather is good', 'the bus is late', 'the director agrees']), _action(alea)
    if forme == 1:
        return qcm(alea, f'Complete: "If {si}, {_dedans(sujet)} ... {objet}."', f'will {base}',
                   [f'would {base}', f'would have {pp}', f'will {ing}', f'will {es}'], 'Condition au présent, conséquence avec will.')
    if forme == 2:
        si = alea.choice(['there were enough time', 'the weather were good', 'the director agreed', 'it were possible'])
        return qcm(alea, f'Complete: "If {si}, {pronom} ... {objet}."', f'would {base}', [f'will {base}', f'would have {pp}', f'would {ing}', f'would {es}'], 'Condition irréelle du présent : prétérit, puis would + base verbale.')
    si = alea.choice(['there had been enough time', 'the weather had been good', 'the director had agreed', 'it had been possible'])
    return qcm(alea, f'Complete: "If {si}, {pronom} ... {objet}."', f'would have {pp}', [f'will {base}', f'would {base}', f'would had {pp}', f'will have {ing}'], 'Condition irréelle du passé : past perfect, puis would have + participe passé.')


OBJETS = ['letter', 'report', 'house', 'school', 'contract', 'document', 'song', 'book', 'car', 'decision', 'list', 'map', 'cake', 'bill', 'window', 'door', 'office', 'computer', 'roof', 'message']
PASSIFS = {'letter': 'write send sign read', 'report': 'write send read prepare finish sign check', 'house': 'build sell buy clean visit', 'school': 'build clean visit open', 'contract': 'sign read prepare send check',
           'document': 'sign read prepare send check find', 'song': 'write sing choose', 'book': 'write read buy sell choose find', 'car': 'sell buy repair wash clean find', 'decision': 'make',
           'list': 'write prepare check send read', 'map': 'draw find buy', 'cake': 'make eat buy', 'bill': 'pay send check', 'window': 'open clean repair', 'door': 'open repair clean', 'office': 'clean open visit build',
           'computer': 'repair buy sell clean', 'roof': 'repair build clean', 'message': 'send write read'}
PAR = ['by the manager', 'by the students', 'by our team', 'by the workers', 'by a young man', 'by the secretary']


@infini
def passif(alea):
    objet = alea.choice(OBJETS)
    base, passe, pp, es, ing = FORMES[alea.choice(PASSIFS[objet].split())]
    pluriel = alea.random() < 0.5
    sujet = f"The {objet}{'s' if pluriel else ''}"
    etait, est = ('were', 'are') if pluriel else ('was', 'is')
    agent = alea.choice(PAR)
    if alea.random() < 0.5:
        quand, bonne, aide = alea.choice(['yesterday', 'last week', 'last month', 'two days ago']), f'{etait} {pp}', 'Passif au prétérit : was ou were + participe passé.'
        faux = [f'{etait} {ing}', f"{'was' if pluriel else 'were'} {pp}", f"{'have' if pluriel else 'has'} {pp}", f'will {base}', f'will be {pp}']
    else:
        quand, bonne, aide = alea.choice(['tomorrow', 'next week', 'next month']), f'will be {pp}', 'Passif au futur : will be + participe passé.'
        faux = [f'will be {ing}', f'will {base}', f'{etait} {pp}', f'will {pp}' if pp != base else f'{est} {ing}', f'will been {pp}']
    return qcm(alea, f'Choose the correct passive form: "{sujet} ... {agent} {quand}."', bonne, faux, aide)


@infini
def questions_et_negations(alea):
    (sujet, un, pronom), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    dedans = _dedans(sujet)
    present = alea.random() < 0.5
    quand = alea.choice(['every day', 'every week', 'on Mondays']) if present else alea.choice(['yesterday', 'last week', 'last night'])
    aux = ('does' if un else 'do') if present else 'did'
    forme = alea.randrange(3)
    if forme == 0:
        return qcm(alea, f'Complete the question: "... {dedans} {base} {objet} {quand}?"', maj(aux), [x for x in ('Do', 'Does', 'Is', 'Are', 'Has') if x != maj(aux)],
                   f'Question au {"présent simple" if present else "prétérit"} : {aux} + sujet + base verbale.')
    if forme == 1:
        autres = [f"{x}n't {base}" for x in ('do', 'does') if x != aux] + [f"{aux}n't {es}", f"{'isn' if un else 'aren'}'t {base}", f"{'hasn' if un else 'haven'}'t {base}"]
        return qcm(alea, f'Complete the negative sentence: "{sujet} ... {objet} {quand}."', f"{aux}n't {base}", autres, f"Négation : {aux} not + base verbale.")
    affirme = (es if un else base) if present else passe
    return qcm(alea, f'Choose the right question tag: "{sujet} {affirme} {objet} {quand}, ...?"', f"{aux}n't {pronom}", [f'{aux} {pronom}', f"{'isn' if un else 'aren'}'t {pronom}", f"{'did' if present else 'do'}n't {pronom}", f"{'hasn' if un else 'haven'}'t {pronom}"],
               'Phrase affirmative : la reprise est négative, avec le même auxiliaire.')


@infini
def discours_indirect(alea):
    (sujet, un, pronom), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    objet = objet.replace('my ', 'the ')
    moi = 'I' if un else 'We'
    forme = alea.randrange(3)
    if forme == 0:
        dit, bonne = f'{moi} {base} {objet}', f'{pronom} {passe} {objet}'
        faux = [f'{pronom} {es if un else base} {objet}', f'{pronom} will {base} {objet}', f"{pronom} {'has' if un else 'have'} {pp} {objet}", f'{moi} {base} {objet}']
    elif forme == 1:
        dit, bonne = f'{moi} will {base} {objet}', f'{pronom} would {base} {objet}'
        faux = [f'{pronom} will {base} {objet}', f'{pronom} would {ing} {objet}', f'{moi} will {base} {objet}', f'{pronom} {passe} {objet}']
    else:
        dit, bonne = f"{moi} {'am' if un else 'are'} {ing} {objet}", f"{pronom} {'was' if un else 'were'} {ing} {objet}"
        faux = [f"{pronom} {'is' if un else 'are'} {ing} {objet}", f"{moi} {'am' if un else 'are'} {ing} {objet}", f"{pronom} {'were' if un else 'was'} {ing} {objet}", f'{pronom} will {base} {objet}']
    return qcm(alea, f'Reported speech. {sujet}: "{dit}." {sujet} said that...', bonne, faux, 'Au discours indirect au passé, le verbe recule d\'un temps et le pronom change.')


PERSONNELS = 'big small tall short old young fast slow strong weak rich poor thin happy busy lucky beautiful intelligent careful popular'.split()


@infini
def comparaisons(alea):
    adj, comp, sup = alea.choice([c for c in COMPARATIFS if c[0] in PERSONNELS])
    (a, un, _), b = _sujet(alea), alea.choice(ELLES + ILS)
    if not un or a == b:
        return None
    b2 = _dedans(b)
    court = comp.split()[0] != 'more'
    autre_comp = f'more {adj}' if court else adj + 'er'
    forme = alea.randrange(3)
    if forme == 0:
        return qcm(alea, f'Complete with the adjective "{adj}": "{a} is ... than {b2}."', comp, [autre_comp, sup, adj, f'as {adj}'], f'{adj} : {comp}, {sup}.')
    if forme == 1:
        ou = alea.choice(['in the family', 'in the office', 'in the village', 'of all', 'in the class'])
        return qcm(alea, f'Complete with the adjective "{adj}": "{a} is ... {ou}."', sup, [comp, f'the {comp}', f'most {adj}' if court else f'the {adj}est', f'the {adj}'], f'{adj} : {comp}, {sup}.')
    return qcm(alea, f'Complete with the adjective "{adj}": "{a} is as ... {b2}."', f'{adj} as', [f'{comp} as', f'{adj} than', f'{comp} than', f'{adj} that'], 'Égalité : as + adjectif + as.')


def comparatif(alea, c, _):
    court = not c[1].startswith('more')
    return qcm(alea, f'What is the comparative of "{c[0]}"?', c[1], [f'more {c[0]}' if court else c[0] + 'er', c[2], f'more {c[1]}' if court else f'the {c[1]}', f'most {c[0]}'], f'{c[0]}, {c[1]}, {c[2]}.')


def superlatif(alea, c, _):
    court = not c[1].startswith('more')
    return qcm(alea, f'What is the superlative of "{c[0]}"?', c[2], [f'the most {c[0]}' if court else f'the {c[0]}est', c[1], f'the {c[1]}', f'the more {c[0]}'], f'{c[0]}, {c[1]}, {c[2]}.')


# --- Formes, nombres et phrases à compléter ---------------------------------------------------------------------

def pluriel(alea, m, _):
    s = m[0]
    return qcm(alea, f'What is the plural of "{s}"?', m[1], [s + 's', s + 'es', s[:-1] + 'ies', s[:-1] + 'ves', s[:-1] + 'en', s], f'One {s}, two {m[1]}.')


def nationalite(alea, m, liste):
    return qcm(alea, f'What is the nationality of a person from {m[0]}?', m[1], [x[1] for x in liste], f'{maj(m[0])}: {m[1]}.')


def a_completer(alea, p, _):
    return qcm(alea, f'Complete: "{p[0].replace("___", "...")}"', p[1], p[2].split(' ; '), f'"{p[0].replace("___", p[1])}"')


UNITES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
DIZAINES = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def en_lettres(n):
    if n < 20:
        return UNITES[n]
    if n < 100:
        return DIZAINES[n // 10] + (f'-{UNITES[n % 10]}' if n % 10 else '')
    if n < 1000:
        return f'{UNITES[n // 100]} hundred' + (f' and {en_lettres(n % 100)}' if n % 100 else '')
    return f'{en_lettres(n // 1000)} thousand' + (f' {"and " if n % 1000 < 100 else ""}{en_lettres(n % 1000)}' if n % 1000 else '')


@infini
def nombres(alea):
    n = alea.choice([alea.randint(13, 99), alea.randint(101, 999), alea.randint(1001, 9999)])
    faux = [n + e for e in (10, -10, 1, -1, 100, 20) if n + e > 12]
    if alea.random() < 0.5:
        return qcm(alea, f'How do you write {n} in words?', en_lettres(n), [en_lettres(x) for x in faux], f'{n}: {en_lettres(n)}.')
    return qcm(alea, f'Which number is "{en_lettres(n)}"?', n, faux, f'{maj(en_lettres(n))}: {n}.')


@infini
def heures(alea):
    h, m = alea.randint(1, 12), alea.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])

    def dire(h, m):
        h = (h - 1) % 12 + 1
        if m == 30:
            return f'half past {UNITES[h]}'
        if m < 30:
            return f"{'a quarter' if m == 15 else en_lettres(m)} past {UNITES[h]}"
        return f"{'a quarter' if m == 45 else en_lettres(60 - m)} to {UNITES[h % 12 + 1]}"
    return qcm(alea, f'What time is it when the clock shows {h}:{m:02d}?', f"It's {dire(h, m)}", [f"It's {dire(x, y)}" for x, y in ((h + 1, m), (h, 60 - m), (h + 11, m), (h + 1, 60 - m)) if y < 60], f'{h}:{m:02d} : {dire(h, m)}.')


@infini
def ordre_des_mots(alea):
    (sujet, un, _), (base, passe, pp, es, ing, objet) = _sujet(alea), _action(alea)
    adv = alea.choice(['always', 'often', 'never', 'usually', 'sometimes'])
    v = es if un else base
    autres = [f'{sujet} {v} {adv} {objet}.', f'{adv.capitalize()} {v} {_dedans(sujet)} {objet}.', f'{sujet} {objet} {adv} {v}.', f"{sujet} {adv} {base if un else es} {objet}."]
    return qcm(alea, f'Which sentence is correct? (subject: {sujet}; verb: to {base}; complement: {objet}; adverb: {adv})', f'{sujet} {adv} {v} {objet}.', autres,
               'L\'adverbe de fréquence se place entre le sujet et le verbe.')


def deux(table):
    return [(x[0], x[1]) for x in table]


def opposes(a, b):
    return any({cle(a), cle(b)} == {cle(x), cle(y)} for x, y in CONTRAIRES)


THEMES = [
    ('Vocabulaire : travail et société', themes_vocabulaire('travail et administration', 'économie et droit')),
    ('Vocabulaire : famille et quotidien', themes_vocabulaire('famille et corps', 'vie quotidienne')),
    ('Vocabulaire : nature et voyages', themes_vocabulaire('nature et animaux', 'ville, voyages et école')),
    ('Vocabulaire : adjectifs et verbes', themes_vocabulaire('adjectifs', 'verbes')),
    ('Contraires et synonymes', avec(melange(depuis(CONTRAIRES, contraire, contraire_inverse), depuis(SYNONYMES, synonyme)), associations('Opposites', deux(CONTRAIRES), ' / ', opposes, 'Correct pairs: ', (
        'which pair is correct?', 'which pair is NOT a pair of opposites?')), 4)),
    ('Verbes irréguliers', avec(depuis(IRREGULIERS, preterit, participe, sens_verbe), trois_formes, 4)),
    ('Le présent', temps_present),
    ('Le passé', temps_passe),
    ('Futur et conditions', futur_conditions),
    ('Voix passive', passif),
    ('Questions et négations', questions_et_negations),
    ('Discours indirect et ordre des mots', melange(discours_indirect, ordre_des_mots)),
    ('Comparatifs et pluriels', avec(melange(depuis(COMPARATIFS, comparatif, superlatif), depuis(PLURIELS, pluriel)), comparaisons, 3)),
    ('Prépositions, particules et nombres', avec(melange(depuis([*PREPOSITIONS, *USAGES], a_completer), depuis(PARTICULES, particule, particule_inverse), depuis(NATIONALITES, nationalite)),
                                                 melange(nombres, heures), 4)),
]
