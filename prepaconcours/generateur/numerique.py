"""Logique numérique : tout est calculé, les thèmes sont donc sans fin."""
from fractions import Fraction
from math import gcd

from .base import PRENOMS, SERVICES, court, infini, melange, nb, proches, qcm, vf

ARTICLES = ['un sac de riz', 'un téléphone', 'un ventilateur', 'une chaise de bureau', 'un manuel', 'une imprimante',
            'un pagne', 'un vélo', 'une table', 'un cartable', 'une lampe solaire', 'un costume', 'un matelas',
            'un fer à repasser', 'une paire de chaussures']
pluriel = lambda n, mot: f"{n} {mot}{'s' if n > 1 else ''}"


def _suite(alea, question, termes, bonne, mauvaises, explication):
    liste = ', '.join(str(t) for t in termes)
    if alea.random() < 0.2:
        return court(f'{question} {liste}, ... ? (en chiffres)', bonne, explication)
    return qcm(alea, f'{question} {liste}, ... ?', bonne, [m for m in mauvaises if m >= 0], explication)


@infini
def suites_arithmetiques(alea):
    pas = alea.choice([-9, -7, -6, -4, -3, 3, 4, 6, 7, 8, 9, 11, 12, 13, 15, 17, 18])
    debut = alea.randint(2, 90) + (60 if pas < 0 else 0)
    termes = [debut + i * pas for i in range(alea.randint(5, 6))]
    signe = '+' if pas > 0 else '-'
    return _suite(alea, 'Quel nombre complète la suite :', termes[:-1], termes[-1], proches(termes[-1], [1, 2, abs(pas), 10]),
                  f"On {'ajoute' if pas > 0 else 'retire'} {abs(pas)} à chaque fois : {termes[-2]} {signe} {abs(pas)} = {termes[-1]}.")


@infini
def suites_geometriques(alea):
    raison = alea.choice([2, 3, 4, 5])
    debut = alea.randint(1, 60 if raison == 2 else 25)
    termes = [debut * raison ** i for i in range(5)]
    if alea.random() < 0.35:
        termes.reverse()
        fin = termes[-1]
        return _suite(alea, 'Quel nombre vient ensuite :', termes[:-1], fin, [fin + 1, fin + 2, fin * 2, fin * raison + 1, fin + 5],
                      f'On divise par {raison} à chaque fois : {termes[-2]} / {raison} = {fin}.')
    fin = termes[-1]
    return _suite(alea, 'Quel nombre vient ensuite :', termes[:-1], fin,
                  [fin + raison, fin - raison, termes[-2] + termes[-3], fin + termes[0] * 2, termes[-2] * (raison + 1)],
                  f'On multiplie par {raison} à chaque fois : {termes[-2]} × {raison} = {fin}.')


@infini
def suites_variables(alea):
    if alea.random() < 0.6:
        premier_pas, d = alea.randint(1, 9), alea.choice([1, 2, 3])
        pas = [premier_pas + i * d for i in range(5)]
        termes = [alea.randint(1, 70)]
        for p in pas:
            termes.append(termes[-1] + p)
        regle = f"On ajoute {', '.join(map(str, pas[:-1]))}, puis {pas[-1]} : {termes[-2]} + {pas[-1]} = {termes[-1]}."
    else:
        termes = [alea.randint(1, 15), alea.randint(1, 20)]
        while len(termes) < 6:
            termes.append(termes[-1] + termes[-2])
        regle = f'Chaque terme est la somme des deux précédents : {termes[-3]} + {termes[-2]} = {termes[-1]}.'
    return _suite(alea, 'Trouvez le terme suivant :', termes[:-1], termes[-1], proches(termes[-1], [1, 2, 3, 5]), regle)


@infini
def suites_alternees(alea):
    a, b, pa, pb = alea.randint(1, 40), alea.randint(41, 90), alea.randint(2, 9), alea.randint(2, 9)
    termes = [x for i in range(3) for x in (a + i * pa, b - i * pb)]
    bonne = a + 3 * pa
    return _suite(alea, 'Deux suites sont alternées. Quel nombre vient ensuite :', termes, bonne,
                  [b - 3 * pb, bonne + 1, bonne + pa, bonne - 1, termes[-1] + pa],
                  f'Un terme sur deux augmente de {pa} ({a}, {a + pa}, {a + 2 * pa}, {bonne}) ; les autres diminuent de {pb}.')


@infini
def pourcentage_valeur(alea):
    taux, total = alea.choice([5, 10, 12, 15, 20, 25, 30, 35, 40, 45, 60, 75, 80]), alea.randint(2, 120) * 100
    bonne = total * taux // 100
    texte = alea.choice([
        f'Combien font {taux} % de {nb(total)} ?',
        f'Une {alea.choice(["mairie", "préfecture", "trésorerie", "bibliothèque", "école", "banque"])} a reçu {nb(total)} dossiers et en a traité {taux} %. Combien de dossiers ont été traités ?',
        f'Sur {nb(total)} candidats, {taux} % sont admis. Combien de candidats sont admis ?',
    ])
    ecarts = (total // 20, -(total // 20), total // 10, total // 100, -(total // 50))
    return qcm(alea, texte, nb(bonne), [nb(bonne + e) for e in ecarts if bonne + e > 0] + [nb(total - bonne)],
               f'{nb(total)} × {taux} / 100 = {nb(bonne)}.')


@infini
def remises(alea):
    prix, taux, hausse = alea.randint(4, 180) * 500, alea.choice([10, 15, 20, 25, 30, 40, 50]), alea.random() < 0.4
    ecart = prix * taux // 100
    bonne = prix + ecart if hausse else prix - ecart
    article = alea.choice(ARTICLES)
    texte = (f'Le prix d\'{article}, fixé à {nb(prix)} F, augmente de {taux} %. Quel est le nouveau prix ?' if hausse
             else f'Vous achetez {article} à {nb(prix)} F avec une remise de {taux} %. Combien payez-vous ?')
    return qcm(alea, texte, f'{nb(bonne)} F',
               [f'{nb(v)} F' for v in (ecart, prix, 2 * prix - bonne, bonne + 500, bonne - 500, bonne + 1000) if v > 0],
               f"{'La hausse' if hausse else 'La remise'} est de {nb(ecart)} F : {nb(prix)} {'+' if hausse else '-'} {nb(ecart)} = {nb(bonne)} F.")


@infini
def taux_evolution(alea):
    taux, base, baisse = alea.choice([5, 10, 20, 25, 40, 50, 60, 75]), alea.randint(2, 90) * 20, alea.random() < 0.4
    final = base * (100 - taux if baisse else 100 + taux) // 100
    sujet = alea.choice(['Le nombre d\'inscrits', 'Le nombre de visiteurs', 'L\'effectif d\'une école', 'La production (en tonnes)',
                         'Le nombre de demandes', 'Le nombre d\'abonnés'])
    return qcm(alea, f"{sujet} passe de {nb(base)} à {nb(final)}. Quel est le taux {'de baisse' if baisse else 'de hausse'} ?",
               f'{taux} %', [f'{t} %' for t in (2, 5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80)],
               f'La variation est de {nb(abs(final - base))} ; {nb(abs(final - base))} / {nb(base)} = {taux} %.')


@infini
def proportions(alea):
    unite, n1, n2 = alea.choice([25, 50, 75, 125, 150, 200, 250, 350, 450, 600]), alea.randint(2, 12), alea.randint(13, 40)
    objet = alea.choice(['cahiers', 'stylos', 'oranges', 'pains', 'enveloppes', 'chemises cartonnées', 'timbres', 'bouteilles d\'eau'])
    bonne = unite * n2
    return qcm(alea, f'{n1} {objet} coûtent {nb(unite * n1)} F. Au même prix unitaire, combien coûtent {n2} {objet} ?', f'{nb(bonne)} F',
               [f'{nb(v)} F' for v in (bonne + unite, bonne - unite, bonne + 2 * unite, bonne + unite * n1, bonne + 100)],
               f'Le prix unitaire est de {unite} F ; {n2} × {unite} = {nb(bonne)} F.')


@infini
def partages(alea):
    a, b = alea.sample(range(1, 8), 2)
    part, (p1, p2) = alea.randint(3, 80) * 500, alea.sample(PRENOMS, 2)
    return qcm(alea, f"{p1} et {p2} se partagent {nb((a + b) * part)} F : {p1} reçoit {pluriel(a, 'part')} et {p2} {pluriel(b, 'part')}. Combien reçoit {p1} ?",
               f'{nb(a * part)} F', [f'{nb(v)} F' for v in (b * part, part, (a + b) * part // 2, (a + 1) * part, a * part + 500, a * part + 250)],
               f'Une part vaut {nb((a + b) * part)} / {a + b} = {nb(part)} F ; {a} × {nb(part)} = {nb(a * part)} F.')


@infini
def rapports(alea):
    x, (a, b) = alea.randint(3, 60), alea.sample(range(2, 10), 2)
    return qcm(alea, f'Dans une administration, il y a {a} agents de terrain pour {b} agents de bureau. Avec {b * x} agents de bureau, combien y a-t-il d\'agents de terrain ?',
               a * x, [b * x, a * x + a, a * x - a, (a + b) * x, a * x + b], f'{b * x} / {b} = {x} groupes ; {x} × {a} = {a * x}.')


ecrire = lambda f: str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'


@infini
def fractions(alea):
    a, b, c, d = alea.randint(1, 8), alea.randint(2, 12), alea.randint(1, 8), alea.randint(2, 12)
    op = alea.choice('+-×')
    if op == '-':
        if Fraction(a, b) < Fraction(c, d):
            a, b, c, d = c, d, a, b
        elif Fraction(a, b) == Fraction(c, d):
            return None
    x, y = Fraction(a, b), Fraction(c, d)
    r = {'+': x + y, '-': x - y, '×': x * y}[op]
    faux = [Fraction(a + c, b + d), r + Fraction(1, b * d), abs(x * y if op != '×' else x + y), r + 1, r + Fraction(1, 2), x / y]
    return qcm(alea, f'Calculez {a}/{b} {op} {c}/{d} et simplifiez le résultat.', ecrire(r), [ecrire(f) for f in faux if f != r],
               f'Le résultat simplifié est {ecrire(r)}.')


@infini
def fraction_quantite(alea):
    den = alea.choice([3, 4, 5, 6, 7, 8, 9, 10])
    num = alea.choice([n for n in range(1, den) if gcd(n, den) == 1])
    total, reste = den * alea.randint(4, 90), alea.random() < 0.5
    part = total * num // den
    bonne = total - part if reste else part
    chose, verbe = alea.choice([('dossiers', 'traite'), ('litres d\'eau', 'consomme'), ('kilogrammes de cacao', 'vend'), ('pages', 'lit'), ('places', 'réserve'), ('kilomètres', 'parcourt')])
    question = 'Combien en reste-t-il ?' if reste else 'Combien cela représente-t-il ?'
    return qcm(alea, f'Sur un total de {nb(total)} {chose}, on en {verbe} {num}/{den}. {question}', nb(bonne),
               [nb(v) for v in (total - bonne, bonne + total // den, abs(bonne - total // den), bonne + den, bonne + 2) if v > 0],
               f'{num}/{den} de {nb(total)} font {nb(part)}' + (f' ; il reste {nb(bonne)}.' if reste else '.'))


@infini
def priorites(alea):
    a, b, c, d = (alea.randint(2, 15) for _ in range(4))
    expression, bonne, erreur = alea.choice([
        (f'{a} + {b} × {c}', a + b * c, (a + b) * c), (f'({a} + {b}) × {c}', (a + b) * c, a + b * c),
        (f'{a} × {b} + {c} × {d}', a * b + c * d, (a * b + c) * d), (f'{a * b} ÷ {b} + {c}', a + c, a * b + c),
        (f'{a * b + c} - {a} × {b}', c, (a * b + c - a) * b), (f'{c} × ({a + b} - {b}) + {d}', c * a + d, c * (a + b) - b + d),
    ])
    regle = 'On calcule d\'abord les parenthèses, puis les multiplications et les divisions, enfin les additions et les soustractions.'
    if alea.random() < 0.25:
        return court(f'Quel est le résultat de {expression} ? (en chiffres)', bonne, regle)
    return qcm(alea, f'Quel est le résultat de {expression} ?', bonne, [erreur, *proches(bonne, [1, 2, 4, 10])], regle)


@infini
def divisibilite(alea):
    d = alea.choice([3, 4, 6, 7, 8, 9, 11, 12, 13])
    if alea.random() < 0.5:
        bonne = d * alea.randint(4, 60)
        faux = [d * alea.randint(4, 60) + alea.randint(1, d - 1) for _ in range(3)]
        tous = sorted({bonne, *faux})
        return qcm(alea, f"Lequel de ces nombres est un multiple de {d} : {', '.join(map(str, tous))} ?", bonne, faux, f'{bonne} = {d} × {bonne // d}.')
    n = d * alea.randint(4, 60) + alea.randint(1, d - 1)
    return qcm(alea, f'Quel est le reste de la division de {n} par {d} ?', n % d, [r for r in range(d + 1) if r != n % d],
               f'{n} = {d} × {n // d} + {n % d}.')


@infini
def vitesses(alea):
    v, t = alea.choice([5, 12, 15, 40, 45, 50, 60, 70, 75, 80, 90, 110]), alea.randint(2, 9)
    d = v * t
    qui = alea.choice(['Un car', 'Un camion', 'Une voiture', 'Un train', 'Une moto'] if v > 20 else ['Un cycliste', 'Un coureur', 'Une pirogue'])
    quoi = alea.randint(0, 2)
    if quoi == 0:
        return qcm(alea, f'{qui} parcourt {d} km en {t} heures. Quelle est sa vitesse moyenne ?', f'{v} km/h',
                   [f'{x} km/h' for x in proches(v, [2, 3, 5, 10], 1)], f'{d} / {t} = {v} km/h.')
    if quoi == 1:
        return qcm(alea, f'{qui} avance à {v} km/h pendant {t} heures. Quelle est la distance parcourue ?', f'{d} km',
                   [f'{x} km' for x in proches(d, [v, 10, 5, 20], 1)], f'{v} × {t} = {d} km.')
    return qcm(alea, f'{qui} avance à {v} km/h. Combien de temps faut-il pour parcourir {d} km ?', f'{t} heures',
               [f'{x} heures' for x in proches(t, [1, 2, 3, 4], 2)], f'{d} / {v} = {t} heures.')


@infini
def rencontres(alea):
    v1, v2, t = alea.choice([40, 50, 60, 70]), alea.choice([30, 45, 55, 80, 90]), alea.randint(2, 6)
    v, u = alea.sample(['Abidjan', 'Bouaké', 'Korhogo', 'Man', 'Daloa', 'San-Pédro', 'Odienné'], 2)
    d = (v1 + v2) * t
    return qcm(alea, f'Deux véhicules partent en même temps l\'un vers l\'autre sur une route de {d} km, à {v1} km/h et {v2} km/h. Au bout de combien d\'heures se croisent-ils ?',
               f'{t} heures', [f'{x} heures' for x in proches(t, [1, 2, 3, 4], 1)], f'Ils se rapprochent de {v1 + v2} km par heure ; {d} / {v1 + v2} = {t}.')


@infini
def moyennes(alea):
    n, moyenne = alea.randint(3, 5), alea.randint(8, 16)
    notes = [alea.randint(4, 19) for _ in range(n - 1)]
    derniere = moyenne * n - sum(notes)
    if not 0 <= derniere <= 20:
        return None
    if alea.random() < 0.5:
        notes.append(derniere)
        return qcm(alea, f"Un candidat obtient les notes suivantes : {', '.join(map(str, notes))}. Quelle est sa moyenne ?", moyenne,
                   proches(moyenne, [1, 2, 3]), f'La somme est {sum(notes)} ; {sum(notes)} / {n} = {moyenne}.')
    return qcm(alea, f"Un candidat a déjà les notes {', '.join(map(str, notes))}. Quelle note lui faut-il au dernier devoir pour obtenir {moyenne} de moyenne ?",
               derniere, proches(derniere, [1, 2, 3]), f'Il faut un total de {moyenne} × {n} = {moyenne * n} ; {moyenne * n} - {sum(notes)} = {derniere}.')


@infini
def ages(alea):
    (p1, p2), jeune = alea.sample(PRENOMS, 2), alea.randint(4, 24)
    if alea.random() < 0.5:
        k = alea.choice([2, 3, 4])
        mots = {2: 'le double', 3: 'le triple', 4: 'le quadruple'}[k]
        return qcm(alea, f"L'âge de {p1} est {mots} de celui de {p2}. Leurs âges additionnés font {jeune * (k + 1)} ans. Quel est l'âge de {p2} ?",
                   f'{jeune} ans', [f'{x} ans' for x in (jeune * k, *proches(jeune, [1, 2, 3], 2))], f'{jeune * (k + 1)} / {k + 1} = {jeune} ans.')
    ecart, dans = alea.randint(2, 25), alea.randint(2, 15)
    return qcm(alea, f'{p1} a {jeune + ecart} ans, soit {ecart} ans de plus que {p2}. Quel âge aura {p2} dans {dans} ans ?', f'{jeune + dans} ans',
               [f'{x} ans' for x in (jeune + ecart + dans, jeune, *proches(jeune + dans, [1, 2, 4], 2))], f'{p2} a {jeune} ans ; {jeune} + {dans} = {jeune + dans}.')


@infini
def travail(alea):
    n, jours, k = alea.randint(2, 12), alea.randint(2, 15), alea.choice([2, 3, 4])
    metier = alea.choice(['maçons', 'ouvriers', 'agents', 'peintres', 'jardiniers', 'couturières'])
    return qcm(alea, f'{n} {metier} font un travail en {jours * k} jours. Au même rythme, combien de jours faut-il à {n * k} {metier} ?', f'{jours} jours',
               [f'{x} jours' for x in (jours * k * k, *proches(jours, [1, 2, 3, 5], 2))],
               f'Le travail représente {n * k * jours} journées ; {n * k * jours} / {n * k} = {jours} jours.')


heure = lambda m: f'{m // 60} h {m % 60:02d}'


@infini
def durees(alea):
    debut, duree = alea.randint(72, 180) * 5, alea.randint(5, 80) * 5
    quoi = alea.choice(['Une formation', 'Une épreuve', 'Une réunion', 'Une audience', 'Une cérémonie'])
    return qcm(alea, f'{quoi} commence à {heure(debut)} et se termine à {heure(debut + duree)}. Combien de temps dure-t-elle ?', heure(duree),
               [heure(duree + e) for e in (10, -10, 60, -60, 30, 40) if duree + e > 0], f'De {heure(debut)} à {heure(debut + duree)}, il s\'écoule {heure(duree)}.')


@infini
def equations(alea):
    x, a, b = alea.randint(2, 25), alea.randint(2, 9), alea.randint(1, 40)
    texte, explication = alea.choice([
        (f'Résolvez l\'équation {a}x + {b} = {a * x + b}. Que vaut x ?', f'{a}x = {a * x}, donc x = {x}.'),
        (f'Je pense à un nombre. Je le multiplie par {a}, puis j\'ajoute {b}. J\'obtiens {a * x + b}. Quel est ce nombre ?', f'({a * x + b} - {b}) / {a} = {x}.'),
        (f'Je pense à un nombre. J\'ajoute {b}, puis je multiplie le tout par {a}. J\'obtiens {a * (x + b)}. Quel est ce nombre ?', f'{a * (x + b)} / {a} - {b} = {x}.'),
    ])
    if alea.random() < 0.25:
        return court(f'{texte} (en chiffres)', x, explication)
    return qcm(alea, texte, x, proches(x, [1, 2, 3, 5], 1), explication)


@infini
def pgcd_ppcm(alea):
    g, (a, b) = alea.randint(2, 15), alea.sample(range(2, 10), 2)
    if gcd(a, b) > 1:
        return None
    x, y, m = g * a, g * b, g * a * b
    if alea.random() < 0.5:
        return qcm(alea, f'Quel est le plus grand diviseur commun de {x} et {y} ?', g, [1, g * 2, g + 1, g + 2, min(a, b), abs(x - y) * 2], f'{x} = {g} × {a} et {y} = {g} × {b}.')
    return qcm(alea, f'Quel est le plus petit multiple commun de {x} et {y} ?', m, [x * y, m * 2, x + y, m + g, m + x],
               f'{m} est le premier nombre présent dans les deux tables : {x} × {b} = {y} × {a} = {m}.')


UNITES = [('km', 'm', 1000), ('m', 'cm', 100), ('kg', 'g', 1000), ('tonnes', 'kg', 1000), ('L', 'mL', 1000), ('L', 'cL', 100), ('hectares', 'm²', 10000),
          ('heures', 'minutes', 60), ('minutes', 'secondes', 60), ('jours', 'heures', 24), ('m³', 'L', 1000), ('cm', 'mm', 10), ('m', 'mm', 1000),
          ('km', 'cm', 100000), ('semaines', 'jours', 7), ('dm', 'cm', 10), ('g', 'mg', 1000), ('hL', 'L', 100), ('quintaux', 'kg', 100)]


@infini
def conversions(alea):
    grande, petite, k = alea.choice(UNITES)
    n = alea.randint(2, 80)
    if k % 2 == 0 and alea.random() < 0.3:
        n += 0.5
    bas = int(n * k)
    if alea.random() < 0.6:
        return qcm(alea, f'Convertissez {nb(n)} {grande} en {petite}.', f'{nb(bas)} {petite}',
                   [f'{nb(v)} {petite}' for v in (bas * 10, bas * 100, bas + k, bas * 2, bas - k)], f'{nb(n)} × {nb(k)} = {nb(bas)}.')
    return qcm(alea, f'{nb(bas)} {petite} = ... {grande}. Quelle valeur complète cette égalité ?', f'{nb(n)} {grande}',
               [f'{nb(v)} {grande}' for v in (n * 10, n + 1, n * 2, n * 100, n + 5)], f'{nb(bas)} / {nb(k)} = {nb(n)}.')


@infini
def aires(alea):
    L, l = alea.randint(5, 60), alea.randint(3, 40)
    if L == l:
        return None
    forme = alea.randint(0, 3)
    if forme == 0:
        return qcm(alea, f'Quelle est l\'aire d\'un terrain rectangulaire de {L} m sur {l} m ?', f'{nb(L * l)} m²',
                   [f'{nb(v)} m²' for v in (2 * (L + l), L + l, L * l + L, L * l - l, L * l + 10)], f'{L} × {l} = {nb(L * l)} m².')
    if forme == 1:
        return qcm(alea, f'Quel est le périmètre d\'une parcelle rectangulaire de {L} m sur {l} m ?', f'{2 * (L + l)} m',
                   [f'{nb(v)} m' for v in (L + l, L * l, 2 * L + l, 2 * (L + l) + 4)], f'2 × ({L} + {l}) = {2 * (L + l)} m.')
    if forme == 2:
        return qcm(alea, f'Quelle est l\'aire d\'un triangle de base {2 * l} cm et de hauteur {L} cm ?', f'{nb(l * L)} cm²',
                   [f'{nb(v)} cm²' for v in (2 * l * L, l * L + L, 2 * l + L, l * L + 10, 2 * (l + L))], f'{2 * l} × {L} / 2 = {nb(l * L)} cm².')
    return qcm(alea, f'Un carré a un périmètre de {4 * L} m. Quelle est son aire ?', f'{nb(L * L)} m²',
               [f'{nb(v)} m²' for v in (4 * L, 2 * L, 16 * L, L * L + L, L * L * 2)], f'Le côté mesure {L} m ; {L} × {L} = {nb(L * L)} m².')


@infini
def volumes(alea):
    if alea.random() < 0.5:
        a, b, c = alea.randint(2, 20), alea.randint(2, 15), alea.randint(2, 12)
        v = a * b * c
        return qcm(alea, f'Quel est le volume d\'une caisse de {a} dm sur {b} dm, haute de {c} dm ?', f'{nb(v)} dm³',
                   [f'{nb(x)} dm³' for x in (a * b + c, a + b + c, 2 * v, v + a * b, a * b)], f'{a} × {b} × {c} = {nb(v)} dm³.')
    debit, t = alea.choice([5, 10, 15, 20, 25]), alea.randint(4, 90)
    return qcm(alea, f'Un robinet verse {debit} litres par minute. En combien de minutes remplit-il une cuve de {nb(debit * t)} litres ?', f'{t} minutes',
               [f'{x} minutes' for x in proches(t, [1, 2, 5, 10], 2)], f'{nb(debit * t)} / {debit} = {t} minutes.')


@infini
def interets(alea):
    capital, taux, duree = alea.randint(2, 90) * 10000, alea.choice([2, 3, 4, 5, 6, 8, 10]), alea.randint(1, 5)
    interet = capital * taux * duree // 100
    return qcm(alea, f"On place {nb(capital)} F à intérêt simple de {taux} % par an pendant {pluriel(duree, 'an')}. Quel est le montant des intérêts ?",
               f'{nb(interet)} F', [f'{nb(v)} F' for v in (interet * 2, interet + capital // 100, capital + interet, interet * 10, interet // 2, interet + 1000)],
               f'{nb(capital)} × {taux} / 100 × {duree} = {nb(interet)} F.')


@infini
def benefices(alea):
    n, achat, gain = alea.randint(5, 80), alea.randint(4, 60) * 50, alea.randint(1, 20) * 25
    return qcm(alea, f'Une commerçante achète {n} articles à {nb(achat)} F pièce et les revend {nb(achat + gain)} F pièce. Quel est son bénéfice total ?',
               f'{nb(n * gain)} F', [f'{nb(v)} F' for v in (n * (achat + gain), gain, n * gain + gain, n * gain + 500, n * achat)],
               f'{nb(gain)} F de bénéfice par article × {n} = {nb(n * gain)} F.')


@infini
def achats(alea):
    a, b, pa, pb = alea.randint(2, 30), alea.randint(2, 30), alea.randint(2, 12) * 50, alea.randint(2, 12) * 50
    x, y = alea.sample(['cahiers', 'stylos', 'règles', 'gommes', 'classeurs', 'blocs-notes', 'crayons'], 2)
    total = a * pa + b * pb
    return qcm(alea, f'On achète {a} {x} à {pa} F pièce et {b} {y} à {pb} F pièce. Quel est le montant total ?',
               f'{nb(total)} F', [f'{nb(v)} F' for v in (total + pa, total - pb, (a + b) * pa, (a + b) * pb, total + 100)],
               f'{a} × {pa} + {b} × {pb} = {nb(total)} F.')


@infini
def probabilites(alea):
    c1, c2 = alea.sample(['rouge', 'verte', 'bleue', 'jaune', 'blanche', 'noire'], 2)
    a, b = alea.randint(2, 15), alea.randint(2, 15)
    f = Fraction(a, a + b)
    faux = (1 - f, Fraction(1, a + b), f + Fraction(1, a + b), Fraction(a, 2 * (a + b)), Fraction(1, 2), Fraction(2, 3), Fraction(1, 4))
    return qcm(alea, f'Un sac contient {a} boules {c1}s et {b} boules {c2}s. On en tire une au hasard. Quelle est la probabilité de tirer une boule {c1} ?',
               ecrire(f), [ecrire(x) for x in faux if x != f and 0 < x < 1], f'{a} boules sur {a + b} conviennent, soit {ecrire(f)} après simplification.')


@infini
def denombrements(alea):
    forme = alea.randint(0, 3)
    if forme == 0:
        n = alea.randint(4, 40)
        return qcm(alea, f'{n} personnes se serrent toutes la main une fois. Combien de poignées de main sont échangées ?', n * (n - 1) // 2,
                   [n * (n - 1), n * n, n * (n + 1) // 2, n * 2 + 1, n * (n - 1) // 2 - 1], f'{n} × {n - 1} / 2 = {n * (n - 1) // 2}.')
    if forme == 1:
        a, b, c = alea.randint(2, 9), alea.randint(2, 9), alea.randint(2, 6)
        return qcm(alea, f'Un menu propose {a} entrées, {b} plats et {c} desserts. Combien de repas complets différents peut-on composer ?', a * b * c,
                   [a + b + c, a * b + c, a * b, a * b * c + c, a * b * c * 2], f'{a} × {b} × {c} = {a * b * c}.')
    arbres, e = alea.randint(5, 60), alea.randint(2, 15)
    if forme == 2:
        return qcm(alea, f'On plante {arbres} arbres en ligne droite, espacés de {e} m. Quelle distance sépare le premier du dernier ?', f'{(arbres - 1) * e} m',
                   [f'{v} m' for v in (arbres * e, (arbres + 1) * e, (arbres - 2) * e, arbres + e)], f'Il y a {arbres - 1} intervalles : {arbres - 1} × {e} = {(arbres - 1) * e} m.')
    return qcm(alea, f'On place un poteau tous les {e} m le long d\'une allée de {arbres * e} m, y compris aux deux bouts. Combien faut-il de poteaux ?', arbres + 1,
               [arbres, arbres - 1, arbres + 2, arbres * 2], f'{arbres * e} / {e} = {arbres} intervalles, donc {arbres + 1} poteaux.')


@infini
def vrai_faux_calcul(alea):
    vrai, forme = alea.random() < 0.5, alea.randint(0, 3)
    if forme == 0:
        t, n = alea.choice([5, 10, 15, 20, 25, 30, 40, 60]), alea.randint(2, 80) * 20
        r = n * t // 100
        return vf(f'{t} % de {nb(n)} font {nb(r if vrai else r + alea.choice([n // 20, n // 10]))}.', vrai, f'{nb(n)} × {t} / 100 = {nb(r)}.')
    if forme == 1:
        a, b = alea.randint(11, 60), alea.randint(3, 19)
        return vf(f'Le produit de {a} par {b} est égal à {nb(a * b if vrai else a * b + alea.choice([-b, b, 10, -10]))}.', vrai, f'{a} × {b} = {nb(a * b)}.')
    if forme == 2:
        d, n = alea.choice([3, 4, 6, 7, 8, 9]), alea.randint(50, 999)
        n -= n % d if vrai else 0
        return vf(f'{n} est divisible par {d}.', n % d == 0, f'{n} = {d} × {n // d} + {n % d}.')
    h, m = alea.randint(1, 12), alea.randint(1, 59)
    total = h * 60 + m
    return vf(f'{h} h {m:02d} min correspondent à {total if vrai else total + alea.choice([10, -10, 40])} minutes.', vrai, f'{h} × 60 + {m} = {total} minutes.')


THEMES = [
    ('Suites de nombres régulières', melange(suites_arithmetiques, suites_geometriques)),
    ('Suites à règle variable', melange(suites_variables, suites_alternees)),
    ('Pourcentages', melange(pourcentage_valeur, taux_evolution)),
    ('Prix, remises et bénéfices', melange(remises, benefices, achats)),
    ('Proportions et partages', melange(proportions, partages, rapports)),
    ('Fractions', melange(fractions, fraction_quantite)),
    ('Calculs et priorités', melange(priorites, divisibilite)),
    ('Vitesses et distances', melange(vitesses, vitesses, rencontres)),
    ('Moyennes et âges', melange(moyennes, ages)),
    ('Travail et durées', melange(travail, durees)),
    ('Équations et énigmes', melange(equations, pgcd_ppcm)),
    ('Conversions d\'unités', conversions),
    ('Aires et volumes', melange(aires, volumes)),
    ('Intérêts, chances et dénombrements', melange(interets, probabilites, denombrements, vrai_faux_calcul)),
]
