"""Logique d'organisation : calendriers, codes, classements, déductions. Presque tous les thèmes sont sans fin."""
from datetime import date, timedelta
from itertools import permutations

from .base import PRENOMS, SERVICES, infini, maj, melange, proches, qcm, vf

JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
MOTS = '''ABIDJAN BOUAKE KORHOGO DALOA GAGNOA ODIENNE SASSANDRA MAIRIE DOSSIER SERVICE CONCOURS CANDIDAT MINISTRE PREFET DOUANE
TRESOR JUSTICE ECOLE ARCHIVE CONTROLE BUDGET DECRET CITOYEN NATION REGION COMMUNE DISTRICT VILLAGE MARCHE ROUTE PROJET RAPPORT
AGENDA BUREAU CLIENT FORMATION GESTION LETTRE MISSION NUMERO ORDRE PLANNING QUESTION REUNION SEMAINE TABLEAU URGENCE VALEUR
SAVOIR TRAVAIL PUBLIC REFORME COLLEGE PATRIE UNION CACAO COTON FORET LAGUNE PLAGE SAVANE SOLEIL TAMBOUR PIROGUE'''.split()
RIEN = 'On ne peut rien conclure'

heure = lambda m: f'{m // 60 % 24} h {m % 60:02d}'
liste = lambda mots: ', '.join(mots[:-1]) + ' et ' + mots[-1]
capitales = lambda mots: [maj(m) for m in mots]


@infini
def jours_semaine(alea):
    i, n, avant = alea.randrange(7), alea.randint(5, 120), alea.random() < 0.4
    texte = f'Nous sommes un {JOURS[i]}. ' + (f'Quel jour était-ce il y a {n} jours ?' if avant else f'Quel jour serons-nous dans {n} jours ?')
    return qcm(alea, texte, maj(JOURS[(i - n if avant else i + n) % 7]), capitales(JOURS),
               f'{n} jours = {n // 7} semaines et {n % 7} jour{"s" if n % 7 > 1 else ""}.')


@infini
def jours_relatifs(alea):
    noms = {-3: 'il y a trois jours', -2: 'avant-hier', -1: 'hier', 1: 'demain', 2: 'après-demain', 3: 'dans trois jours'}
    i, decal, cible = alea.randrange(7), alea.choice(list(noms)), alea.choice([-3, -2, -1, *range(4, 60)])
    if decal == cible:
        return None
    aujourdhui = (i - decal) % 7
    question = f'Quel jour était-ce {noms[cible]} ?' if cible < 0 else f'Quel jour serons-nous dans {cible} jours ?'
    return qcm(alea, f"{maj(noms[decal])}, {'c’était' if decal < 0 else 'ce sera'} un {JOURS[i]}. {question}",
               maj(JOURS[(aujourdhui + cible) % 7]), capitales(JOURS), f'Aujourd\'hui est un {JOURS[aujourdhui]}.')


def _jour_mois(d):
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]}"


@infini
def dates(alea):
    d, n = date(2025, 1, 1) + timedelta(days=alea.randrange(365)), alea.choice([10, 15, 20, 21, 28, 30, 35, 40, 45, 50, 60, 75, 90])
    quoi = alea.choice(['Un délai', 'Un congé', 'Un chantier', 'Un stage', 'Un appel d\'offres'])
    fin = d + timedelta(days=n)
    return qcm(alea, f'{quoi} commence le {_jour_mois(d)} (année non bissextile). Quelle date obtient-on en ajoutant {n} jours ?', _jour_mois(fin),
               [_jour_mois(fin + timedelta(days=e)) for e in (-2, -1, 1, 2, 7, -7)],
               f'{n} jours après le {_jour_mois(d)}, en tenant compte de la longueur des mois, on arrive au {_jour_mois(fin)}.')


@infini
def frequences(alea):
    a, b = alea.sample([2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20], 2)
    m = next(x for x in range(max(a, b), a * b + 1) if x % a == 0 and x % b == 0)
    p1, p2 = alea.sample(PRENOMS, 2)
    return qcm(alea, f'{p1} passe au bureau tous les {a} jours et {p2} tous les {b} jours. Leurs visites tombent aujourd\'hui le même jour. Dans combien de jours cela se reproduira-t-il ?',
               f'{m} jours', [f'{x} jours' for x in (a * b, a + b, m * 2, m + a, m + b, abs(a - b)) if x > 1], f'{m} est le plus petit multiple commun de {a} et {b}.')


@infini
def horaires(alea):
    debut, pause = alea.randint(28, 60) * 15, alea.choice([10, 15, 20, 30])
    points = [alea.randint(2, 24) * 5 for _ in range(alea.randint(2, 3))]
    total = sum(points) + pause
    detail = liste([f'{p} min' for p in points])
    if alea.random() < 0.35:
        return qcm(alea, f'Les points d\'une réunion durent {detail}, avec une pause de {pause} min. Pour finir à {heure(debut + total)}, à quelle heure faut-il commencer ?',
                   heure(debut), [heure(debut + e) for e in (-10, 10, -15, 15, 30, 60)], f'Le total est de {total} minutes, soit {heure(total)}.')
    return qcm(alea, f'Une réunion commence à {heure(debut)}. Ses points durent {detail}, avec une pause de {pause} min. À quelle heure finit-elle ?',
               heure(debut + total), [heure(debut + total + e) for e in (-pause, 10, -5, 5, 30, 60)], f'Le total est de {total} minutes, soit {heure(total)}.')


@infini
def horloges(alea):
    if alea.random() < 0.15:
        h, m = alea.randint(1, 12), alea.choice([0, 20, 30, 40])
        angle = abs((h % 12) * 30 + m / 2 - 6 * m)
        angle = int(min(angle, 360 - angle))
        return qcm(alea, f'Quel est le plus petit angle formé par les aiguilles d\'une horloge à {h} h {m:02d} ?', f'{angle}°',
                   [f'{x}°' for x in (angle + 10, angle + 30, angle + 20, abs(angle - 25))], f'La grande aiguille est à {6 * m}° et la petite à {int((h % 12) * 30 + m / 2)}°.')
    derive, heures, d, avance = alea.randint(2, 12), alea.randint(3, 24), alea.randint(6, 12) * 60, alea.random() < 0.5
    s = 1 if avance else -1
    vraie = d + heures * 60
    return qcm(alea, f"Une montre mise à l'heure à {heure(d)} {'avance' if avance else 'retarde'} de {derive} minutes par heure. Quelle heure indique-t-elle {heures} heures plus tard ?",
               heure(vraie + s * derive * heures), [heure(vraie + e) for e in (0, s * derive, -s * derive * heures, s * derive * heures + 10, s * derive * heures - 5)],
               f"{'L’avance' if avance else 'Le retard'} atteint {derive} × {heures} = {derive * heures} minutes.")


@infini
def planning(alea):
    noms, jours = alea.sample(PRENOMS, 3), JOURS[:5]
    absences = {n: sorted(alea.sample(range(5), alea.randint(1, 2))) for n in noms}
    libres = [j for j in range(5) if all(j not in a for a in absences.values())]
    if len(libres) != 1:
        return None
    textes = [f"{n} n'est pas disponible le {' ni le '.join(jours[j] for j in a)}" for n, a in absences.items()]
    return qcm(alea, f"{'. '.join(textes)}. Du lundi au vendredi, quel jour ces trois personnes peuvent-elles se réunir ?", maj(jours[libres[0]]),
               capitales(jours), f"Tous les autres jours sont exclus : {', '.join(jours[j] for j in range(5) if j not in libres)}.")


@infini
def affectations(alea):
    agents, par = alea.randint(3, 15), alea.randint(4, 30)
    reste = alea.randint(1, agents - 1)
    total, s = agents * par + reste, alea.choice(SERVICES)
    if alea.random() < 0.5:
        return qcm(alea, f'Service : {s}. On répartit {total} dossiers à parts égales entre {agents} agents. Combien de dossiers restent non attribués ?', reste,
                   [reste + 1, reste + 2, reste + 3, par, 0], f'{total} = {agents} × {par} + {reste}.')
    return qcm(alea, f'Service : {s}. On range {total} dossiers dans des boîtes de {agents}. Combien de boîtes faut-il au minimum ?', par + 1,
               [par, par - 1, par + 2, par + 3], f'{par} boîtes pleines contiennent {agents * par} dossiers ; il en faut une de plus pour les {total - agents * par} restants.')


CRITERES = [('arrive avant', 'l\'ordre d\'arrivée'), ('mesure plus que', 'la taille, de la plus grande à la plus petite'),
            ('a plus d\'ancienneté que', 'l\'ancienneté, de la plus longue à la plus courte'), ('a une meilleure note que', 'la note, de la meilleure à la moins bonne'),
            ('court plus vite que', 'la vitesse, de la plus grande à la plus faible')]


@infini
def classements(alea):
    noms, (verbe, ordre) = alea.sample(PRENOMS, alea.choice([4, 5])), alea.choice(CRITERES)
    indices = [f'{noms[i]} {verbe} {noms[i + 1]}' for i in range(len(noms) - 1)]
    alea.shuffle(indices)
    rang = alea.randrange(len(noms))
    return qcm(alea, f"{'. '.join(indices)}. Selon {ordre}, qui occupe le {['premier', 'deuxième', 'troisième', 'quatrième', 'cinquième'][rang]} rang ?",
               noms[rang], noms, f"L'ordre est : {', '.join(noms)}.")


@infini
def classements_vf(alea):
    noms, (verbe, _) = alea.sample(PRENOMS, 4), alea.choice(CRITERES)
    indices = [f'{noms[i]} {verbe} {noms[i + 1]}' for i in range(3)]
    alea.shuffle(indices)
    i, j = sorted(alea.sample(range(4), 2))
    vrai = alea.random() < 0.5
    x, y = (noms[i], noms[j]) if vrai else (noms[j], noms[i])
    return vf(f"{'. '.join(indices)}. On peut en déduire que {x} {verbe} {y}.", vrai, f"L'ordre est : {', '.join(noms)}.")


@infini
def rangs(alea):
    avant, apres, p = alea.randint(2, 45), alea.randint(2, 45), alea.choice(PRENOMS)
    total = avant + apres - 1
    return qcm(alea, f'Dans une file, {p} occupe la {avant}e place en partant du début et la {apres}e en partant de la fin. Combien de personnes compte la file ?', total,
               [avant + apres, total - 1, total + 2, total - 2, total + 3], f'{avant} + {apres} - 1 = {total} : sans le « - 1 », {p} compterait deux fois.')


@infini
def rangees(alea):
    noms = alea.sample(PRENOMS, 5)
    indices = [f'{noms[2]} est au milieu', f'{noms[0]} est à l\'extrémité gauche', f'{noms[1]} est immédiatement à gauche de {noms[2]}', f'{noms[4]} est à droite de {noms[3]}']
    alea.shuffle(indices)
    cible = alea.choice([1, 3, 4])
    endroit = {3: 'immédiatement à droite du milieu', 4: 'à l\'extrémité droite', 1: 'entre l\'extrémité gauche et le milieu'}[cible]
    return qcm(alea, f"{liste(sorted(noms))} occupent cinq sièges en ligne. {'. '.join(indices)}. Qui est {endroit} ?",
               noms[cible], noms, f"De gauche à droite : {', '.join(noms)}.")


@infini
def tables_rondes(alea):
    n = alea.choice([6, 8])
    noms, i = alea.sample(PRENOMS, n), alea.randrange(n)
    p = alea.choice([n // 2, 2, 3])
    ou = 'en face' if p == n // 2 else f'à la {p}e place à droite'
    return qcm(alea, f"{n} personnes sont autour d'une table ronde, dans cet ordre en tournant vers la droite : {', '.join(noms)}. Qui est {ou} de {noms[i]} ?",
               noms[(i + p) % n], [x for x in noms if x != noms[i]], f'On avance de {p} places dans la liste, en revenant au début si nécessaire.')


@infini
def suites_lettres(alea):
    pas, sens = alea.randint(1, 5), alea.choice([1, -1])
    debut = alea.randrange(26)
    fin = debut + sens * pas * 4
    if not 0 <= fin < 26:
        return None
    sens_dit = f"{'avance' if sens > 0 else 'recule'} de {pas} rang{'s' if pas > 1 else ''}"
    lettres = [ALPHABET[debut + sens * pas * i] for i in range(5)]
    if alea.random() < 0.3:
        return qcm(alea, f"Quelle lettre complète la suite : {', '.join(lettres[:-1])}, ... ?", lettres[-1],
                   [ALPHABET[(fin + e) % 26] for e in (-2, -1, 1, 2, 3)], f'À chaque fois, on {sens_dit} dans l\'alphabet.')
    p, d = alea.randint(1, 6), alea.randint(1, 30)
    termes = [f'{x}{d + p * i}' for i, x in enumerate(lettres)]
    return qcm(alea, f"Quel élément complète la suite : {', '.join(termes[:-1])}, ... ?", termes[-1],
               [f'{ALPHABET[(fin + 1) % 26]}{d + p * 4}', f'{lettres[-1]}{d + p * 4 + 1}', f'{ALPHABET[(fin - 1) % 26]}{d + p * 4}', f'{lettres[-1]}{d + p * 5}'],
               f'La lettre {sens_dit} et le nombre augmente de {p}.')


coder = lambda mot, k: ''.join(ALPHABET[(ALPHABET.index(c) + k) % 26] for c in mot)


@infini
def codes_decales(alea):
    k, (exemple, mot) = alea.choice([-3, -2, -1, 1, 2, 3, 4, 5]), alea.sample(MOTS, 2)
    sens = f"de {abs(k)} rang{'s' if abs(k) > 1 else ''}"
    if alea.random() < 0.6:
        return qcm(alea, f'Dans un code, {exemple} s\'écrit {coder(exemple, k)}. Comment s\'écrit {mot} ?', coder(mot, k),
                   [coder(mot, e) for e in (k + 1, k - 1, -k, k + 2) if e % 26], f"Chaque lettre {'avance' if k > 0 else 'recule'} {sens} dans l'alphabet.")
    return qcm(alea, f'Dans un code, {exemple} s\'écrit {coder(exemple, k)}. Quel mot se cache derrière {coder(mot, k)} ?', mot,
               [m for m in MOTS if m != mot and len(m) == len(mot)], f"On {'recule' if k > 0 else 'avance'} chaque lettre du code {sens}.")


@infini
def codes_nombres(alea):
    mot, k = alea.choice(MOTS), alea.randint(0, 12)
    valeurs = [ALPHABET.index(c) + 1 + k for c in mot]
    return qcm(alea, f'Si A = {k + 1}, B = {k + 2}, C = {k + 3}, et ainsi de suite, quelle est la somme des lettres du mot {mot} ?', sum(valeurs),
               proches(sum(valeurs), [1, 2, 5, 10]), f"{' + '.join(map(str, valeurs))} = {sum(valeurs)}.")


GROUPES = [('agents', 'un badge'), ('inspecteurs', 'un véhicule de service'), ('stagiaires', 'un tuteur'), ('chefs de service', 'un bureau fermé'),
           ('comptables', 'un code d\'accès'), ('candidats admis', 'une convocation'), ('membres du club', 'une carte bleue'), ('enseignants', 'un casier'),
           ('chauffeurs', 'un carnet de bord'), ('abonnés', 'un numéro de dossier'), ('délégués', 'un tee-shirt blanc'), ('archivistes', 'une clé du dépôt')]


@infini
def deductions(alea):
    (groupe, chose), p, cas = alea.choice(GROUPES), alea.choice(PRENOMS), alea.randint(0, 3)
    sans = "n'a pas " + chose.replace('une ', 'de ', 1).replace('un ', 'de ', 1)
    dedans, dehors, seuls = f'{p} fait partie des {groupe}', f'{p} ne fait pas partie des {groupe}', f'Seuls les {groupe} ont {chose}'
    if cas == 0:
        return qcm(alea, f'Tous les {groupe} ont {chose}. {dedans}. Que peut-on conclure ?', f'{p} a {chose}', [f'{p} {sans}', RIEN, seuls],
                   f'La règle vaut pour tous les {groupe}, donc pour {p}.')
    if cas == 1:
        return qcm(alea, f'Tous les {groupe} ont {chose}. {p} {sans}. Que peut-on conclure ?', dehors, [dedans, RIEN, seuls], f'En faisant partie des {groupe}, {p} aurait {chose}.')
    if cas == 2:
        return qcm(alea, f'Tous les {groupe} ont {chose}. {p} a {chose}. Que peut-on conclure ?', RIEN, [dedans, dehors, seuls],
                   'D\'autres personnes peuvent aussi en avoir : la règle ne fonctionne que dans un sens.')
    return qcm(alea, f'Parmi les {groupe}, personne n\'a {chose}. {p} a {chose}. Que peut-on conclure ?', dehors, [dedans, RIEN, f'Tous les {groupe} ont {chose}'],
               f'En faisant partie des {groupe}, {p} n\'en aurait pas.')


REGLES = [  # condition, sa négation, conséquence, sa négation
    ('il pleut', 'il ne pleut pas', 'la cérémonie est reportée', 'la cérémonie n\'est pas reportée'),
    ('le dossier est incomplet', 'le dossier est complet', 'la demande est rejetée', 'la demande n\'est pas rejetée'),
    ('l\'alarme sonne', 'l\'alarme ne sonne pas', 'le bâtiment est évacué', 'le bâtiment n\'est pas évacué'),
    ('le quorum est atteint', 'le quorum n\'est pas atteint', 'le vote a lieu', 'le vote n\'a pas lieu'),
    ('le courant est coupé', 'le courant n\'est pas coupé', 'le groupe électrogène démarre', 'le groupe électrogène ne démarre pas'),
    ('la facture est validée', 'la facture n\'est pas validée', 'le paiement est lancé', 'le paiement n\'est pas lancé'),
    ('le stock est vide', 'le stock n\'est pas vide', 'une commande est passée', 'aucune commande n\'est passée'),
    ('le pont est fermé', 'le pont n\'est pas fermé', 'le car change de route', 'le car ne change pas de route'),
    ('le directeur est absent', 'le directeur est présent', 'la réunion est annulée', 'la réunion n\'est pas annulée'),
    ('la caisse est pleine', 'la caisse n\'est pas pleine', 'l\'argent est déposé à la banque', 'l\'argent n\'est pas déposé à la banque'),
    ('le budget est voté', 'le budget n\'est pas voté', 'les travaux commencent', 'les travaux ne commencent pas'),
    ('la route est inondée', 'la route n\'est pas inondée', 'l\'école ferme', 'l\'école ne ferme pas'),
]


@infini
def conditions(alea):
    (a, non_a, b, non_b), cas = alea.choice(REGLES), alea.randint(0, 3)
    fait, bonne, explication = [
        (a, maj(b), 'La condition est remplie, la conséquence suit.'),
        (non_b, maj(non_a), 'Si la condition était remplie, la conséquence se serait produite.'),
        (b, RIEN, 'La conséquence peut avoir une autre cause.'),
        (non_a, RIEN, 'La règle ne dit rien du cas où la condition n\'est pas remplie.')][cas]
    si = f's\'{a}' if a.startswith('il ') else f'si {a}'
    return qcm(alea, f'Règle : {si}, {b}. Constat : {fait}. Que peut-on conclure avec certitude ?', bonne,
               [x for x in (RIEN, maj(a), maj(b), maj(non_a), maj(non_b)) if x not in (bonne, maj(fait))], explication)


@infini
def attributions(alea):
    noms = alea.sample(PRENOMS, 3)
    quoi, valeurs, oui, non = alea.choice([
        ('vivent dans des villes différentes', ['Abidjan', 'Bouaké', 'Korhogo', 'Daloa', 'Man', 'Gagnoa', 'San-Pédro', 'Divo', 'Odienné'], 'vit à', 'ne vit pas à'),
        ('assurent chacun leur jour de permanence', JOURS[:5], 'est de permanence le', 'n\'est pas de permanence le'),
        ('travaillent dans des bureaux différents', [f'bureau {i}' for i in range(1, 8)], 'travaille au', 'ne travaille pas au'),
        ('suivent des cours différents', ['français', 'sport', 'dessin', 'droit', 'chant'], 'suit le cours de', 'ne suit pas le cours de')])
    quoi = quoi.replace('assurent chacun leur jour de permanence', 'ont des jours de permanence différents')
    v, cible = alea.sample(valeurs, 3), alea.randrange(3)
    indices = [f'{noms[0]} {non} {v[1]}', f'{noms[0]} {non} {v[2]}', f'{noms[1]} {non} {v[2]}']
    alea.shuffle(indices)
    return qcm(alea, f"{liste(sorted(noms))} {quoi} : {', '.join(sorted(v))}. {'. '.join(indices)}. Que peut-on affirmer ?",
               f'{noms[cible]} {oui} {v[cible]}', [f'{noms[cible]} {oui} {x}' for x in v if x != v[cible]] + [f'{noms[(cible + 1) % 3]} {oui} {v[cible]}'],
               f'{noms[0]} {oui} {v[0]}, {noms[1]} {oui} {v[1]} et {noms[2]} {oui} {v[2]}.')


PARENTE = [
    ('le frère de ma mère', 'son oncle'), ('la sœur de mon père', 'sa tante'), ('le père de mon père', 'son grand-père'), ('la mère de ma mère', 'sa grand-mère'),
    ('le fils de ma sœur', 'son neveu'), ('la fille de mon frère', 'sa nièce'), ('le fils de mon oncle', 'son cousin'), ('la fille de ma tante', 'sa cousine'),
    ('la mère de mon conjoint', 'sa belle-mère'), ('le père de mon conjoint', 'son beau-père'), ('le frère de mon conjoint', 'son beau-frère'),
    ('la sœur de mon conjoint', 'sa belle-sœur'), ('l\'épouse de mon fils', 'sa belle-fille'), ('le mari de ma fille', 'son gendre'), ('le fils de mon fils', 'son petit-fils'),
    ('la fille de ma fille', 'sa petite-fille'), ('le père de mon grand-père', 'son arrière-grand-père'), ('la mère de ma grand-mère', 'son arrière-grand-mère'),
]


@infini
def parentes(alea):
    lien, bonne = alea.choice(PARENTE)
    p = alea.choice(PRENOMS)
    memes = [x for _, x in PARENTE if x[:3] == bonne[:3]]
    return qcm(alea, f'{p} déclare : « Je vous présente {lien}. » Quel est le lien de cette personne avec {p} ?', maj(bonne), capitales(memes), f'{maj(lien)} est {bonne}, du point de vue de {p}.')


@infini
def familles(alea):
    p, a, b = alea.choice(PRENOMS), alea.randint(2, 9), alea.randint(2, 9)
    cas = alea.randint(0, 2)
    if cas == 0:
        return qcm(alea, f'La famille de {p} compte {a} garçons. Chacun d\'eux a {b} sœurs. Combien d\'enfants y a-t-il en tout ?', a + b, [a * b + a, a + b + 1, a + b - 1, a + 2 * b],
                   f'Les {b} sœurs sont les mêmes pour tous : {a} + {b} = {a + b}.')
    if cas == 1:
        return qcm(alea, f'{p} a {a} enfants, qui ont chacun {b} enfants. Combien de petits-enfants cela fait-il ?', a * b, [a + b + 1, a * b + a, a * b + 1, a * b + b], f'{a} × {b} = {a * b}.')
    return qcm(alea, f'{p} a {a} frères et {b} sœurs. Combien d\'enfants compte la famille, y compris {p} ?', a + b + 1, [a + b, a * b + 1, a + b + 2, a + b - 1],
               f'{a} + {b} + 1 = {a + b + 1}.')


POINTS = ['Nord', 'Est', 'Sud', 'Ouest']
VERS = ['le nord', 'l\'est', 'le sud', 'l\'ouest']
VIRAGES = {'tourne à droite': 1, 'tourne à gauche': -1, 'fait demi-tour': 2}


@infini
def orientation(alea):
    d, virages = alea.randrange(4), [alea.choice(list(VIRAGES)) for _ in range(alea.randint(2, 4))]
    etapes = [d]
    for v in virages:
        etapes.append((etapes[-1] + VIRAGES[v]) % 4)
    return qcm(alea, f"{alea.choice(PRENOMS)} marche vers {VERS[d]}, puis {', '.join(virages[:-1])} et enfin {virages[-1]}. Vers où se dirige alors cette personne ?",
               POINTS[etapes[-1]], POINTS, f"Directions successives : {', '.join(POINTS[e].lower() for e in etapes)}.")


@infini
def deplacements(alea):
    n, s, e, o = (alea.randint(2, 15) for _ in range(4))
    if n == s or e == o:
        return None
    ou = lambda v, h, nord, est: f"{v} pas au {'nord' if nord else 'sud'} et {h} pas à {'l’est' if est else 'l’ouest'}"
    v, h, nord, est = abs(n - s), abs(e - o), n > s, e > o
    return qcm(alea, f'On fait {n} pas vers le nord, {e} vers l\'est, {s} vers le sud, puis {o} vers l\'ouest. Où se trouve-t-on par rapport au départ ?', ou(v, h, nord, est),
               [ou(v, h, not nord, est), ou(v, h, nord, not est), ou(n + s, e + o, nord, est), ou(h, v, nord, est)], f'Nord-sud : écart de {v} ; est-ouest : écart de {h}.')


ETAPES = [
    ['Recueillir la demande', 'Instruire le dossier', 'Prendre la décision', 'Notifier la décision', 'Archiver le dossier'],
    ['Fixer l\'ordre du jour', 'Envoyer les convocations', 'Tenir la réunion', 'Rédiger le compte rendu', 'Diffuser le compte rendu'],
    ['Identifier le besoin', 'Publier l\'appel d\'offres', 'Analyser les offres', 'Attribuer le marché', 'Réceptionner les travaux'],
    ['Publier l\'avis de concours', 'Enregistrer les inscriptions', 'Organiser les épreuves', 'Corriger les copies', 'Proclamer les résultats'],
    ['Préparer le budget', 'Voter le budget', 'Engager la dépense', 'Payer la dépense', 'Contrôler les comptes'],
    ['Observer le problème', 'Analyser les causes', 'Proposer des solutions', 'Appliquer la solution', 'Évaluer le résultat'],
    ['Recevoir le courrier', 'Enregistrer le courrier', 'Distribuer le courrier', 'Traiter le courrier', 'Classer le courrier'],
    ['Choisir le terrain', 'Dresser les plans', 'Poser les fondations', 'Élever les murs', 'Poser la toiture'],
]


@infini
def ordonnancement(alea):
    etapes, n = alea.choice(ETAPES), alea.choice([3, 4])
    ordre = sorted(alea.sample(range(5), n))
    affiche = alea.sample(ordre, n)
    if affiche == ordre:
        return None
    code = lambda suite: '-'.join('ABCD'[affiche.index(x)] for x in suite)
    enonce = ' ; '.join(f"{'ABCD'[i]}. {etapes[x]}" for i, x in enumerate(affiche))
    return qcm(alea, f'Dans quel ordre logique se déroulent ces étapes ? {enonce}.', code(ordre), [code(p) for p in permutations(ordre) if list(p) != ordre],
               f"L'ordre logique est : {' ; '.join(etapes[x] for x in ordre)}.")


@infini
def ensembles(alea):
    deux, ni = alea.randint(2, 20), alea.randint(0, 15)
    a, b = deux + alea.randint(3, 40), deux + alea.randint(3, 40)
    total = a + b - deux + ni
    x, y = alea.sample(['français', 'dioula', 'baoulé', 'bété', 'sénoufo'], 2)
    if alea.random() < 0.5:
        return qcm(alea, f'Sur {total} agents, {a} parlent le {x}, {b} le {y} et {deux} parlent les deux. Combien ne parlent aucune de ces deux langues ?', ni,
                   [ni + deux, ni + 1, ni + 3, total - a], f'{a} + {b} - {deux} = {a + b - deux} agents parlent au moins une langue ; {total} - {a + b - deux} = {ni}.')
    return qcm(alea, f'Sur {total} agents, {a} parlent le {x}, {b} le {y} et {ni} ne parlent aucune de ces deux langues. Combien parlent les deux ?', deux,
               [deux + 1, deux + 2, deux + 5, deux - 1], f'{a} + {b} + {ni} - {total} = {deux}.')


@infini
def intrus_nombres(alea):
    regle = alea.randint(0, 2)
    if regle == 0:
        d = alea.choice([4, 6, 7, 8, 9, 11, 12])
        bons, faux, dit = [d * x for x in alea.sample(range(2, 25), 3)], d * alea.randint(3, 20) + 1, f'multiples de {d}'
    elif regle == 1:
        bons, faux, dit = [x * x for x in alea.sample(range(4, 25), 3)], alea.randint(4, 24) ** 2 + alea.choice([2, 3]), 'carrés parfaits'
    else:
        bons = alea.sample([11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97], 3)
        faux, dit = alea.choice([21, 27, 33, 39, 49, 51, 57, 63, 69, 77, 81, 87, 91, 93]), 'nombres premiers'
    tous = alea.sample([*bons, faux], 4)
    question = {0: f'Lequel n\'est pas un multiple de {dit.split()[-1]}', 1: 'Lequel n\'est pas un carré parfait', 2: 'Lequel n\'est pas un nombre premier'}[regle]
    return qcm(alea, f"{question} : {', '.join(map(str, tous))} ?", faux, bons, f'Les trois autres sont des {dit}.')


@infini
def relations_nombres(alea):
    a, b, c = alea.sample(range(2, 30), 3)
    k, forme = alea.randint(2, 9), alea.randint(0, 3)
    f, dit = [(lambda x: x * k, f'On multiplie par {k}'), (lambda x: x + 3 * k, f'On ajoute {3 * k}'), (lambda x: x * x, 'On multiplie le nombre par lui-même'),
              (lambda x: x * k + 1, f'On multiplie par {k}, puis on ajoute 1')][forme]
    return qcm(alea, f'La même règle relie ces paires : {a} donne {f(a)} et {b} donne {f(b)}. Que donne {c} ?', f(c), proches(f(c), [1, 2, 3, 10], 1), f'{dit} : {c} donne {f(c)}.')


THEMES = [
    ('Jours et calendrier', melange(jours_semaine, jours_relatifs)),
    ('Dates et délais', melange(dates, frequences)),
    ('Horaires et réunions', melange(horaires, horloges)),
    ('Plannings et répartitions', melange(planning, affectations)),
    ('Classements', melange(classements, classements_vf, rangs)),
    ('Places et positions', melange(rangees, tables_rondes)),
    ('Suites de lettres', suites_lettres),
    ('Codes secrets', melange(codes_decales, codes_nombres)),
    ('Déductions logiques', melange(deductions, conditions)),
    ('Qui fait quoi ?', attributions),
    ('Liens de parenté', melange(parentes, familles)),
    ('Orientation et déplacements', melange(orientation, deplacements)),
    ('Étapes et ensembles', melange(ordonnancement, ensembles)),
    ('Intrus et règles cachées', melange(intrus_nombres, relations_nombres)),
]
