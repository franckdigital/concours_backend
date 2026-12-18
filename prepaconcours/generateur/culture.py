"""Culture générale : questions tirées de tables de faits (donnees_monde.py)."""
from .base import associations, avec, depuis, infini, maj, melange, multiple, qcm, vf
from .donnees_monde import (
    ARTS, CIVISME, ELEMENTS, EVENEMENTS, FRONTIERES, GEO_SPORT, INVENTIONS, LIEUX, OEUVRES, PAYS, PERSONNES,
    REGIONS_CI, SCIENCES, SIEGES, SIGLES,
)

CHAMPS = ('nom', 'art', 'capitale', 'continent', 'monnaie', 'habitant', 'domaine', 'annee')
PAYS = [dict(zip(CHAMPS, p)) for p in PAYS]
PAR_NOM = {p['nom']: p for p in PAYS}
AFRIQUE = [p for p in PAYS if p['continent'] == 'Afrique']
AILLEURS = [p for p in PAYS if p['continent'] != 'Afrique']
VOYELLES = 'aeiouéèêhAEIOUÉÈÊH'


def le(p):
    """« la France », « l'Algérie », « Cuba »"""
    return p['nom'] if p['art'] == '-' else p['art'] + ('' if p['art'].endswith("'") else ' ') + p['nom']


def du(p):
    """« de la France », « du Mali », « des Comores », « de Cuba », « d'Haïti »"""
    if p['art'] == '-':
        return ("d'" if p['nom'][0] in VOYELLES else 'de ') + p['nom']
    if p['art'] == 'le':
        return 'du ' + p['nom']
    if p['art'].startswith('les'):
        return 'des' + p['art'][3:] + ' ' + p['nom']
    return 'de ' + le(p)


def autres(alea, p, champ, liste):
    """Valeurs d'autres pays, d'abord du même continent ; jamais la bonne réponse"""
    voisins = [x[champ] for x in liste if x[champ] and x[champ] != p[champ] and x['continent'] == p['continent']]
    if len(set(voisins)) < 3:
        voisins = [x[champ] for x in PAYS if x[champ] and x[champ] != p[champ]]
    return voisins


def capitale(alea, p, liste):
    if not p['capitale'] or p['capitale'] == p['nom']:
        return None
    return qcm(alea, f"Quelle est la capitale {du(p)} ?", p['capitale'], autres(alea, p, 'capitale', liste), f"{p['capitale']} est la capitale {du(p)}.")


def pays_de_capitale(alea, p, liste):
    if not p['capitale'] or p['capitale'] == p['nom'] or p['nom'].split('-')[0] in p['capitale']:
        return None
    return qcm(alea, f"De quel pays {p['capitale']} est-elle la capitale ?", p['nom'], autres(alea, p, 'nom', liste), f"{p['capitale']} est la capitale {du(p)}.")


def capitale_vf(alea, p, liste):
    if not p['capitale'] or p['capitale'] == p['nom']:
        return None
    vrai = alea.random() < 0.5
    ville = p['capitale'] if vrai else alea.choice(autres(alea, p, 'capitale', liste))
    return vf(f"{ville} est la capitale {du(p)}.", vrai, f"La capitale {du(p)} est {p['capitale']}.")


def monnaie(alea, p, liste):
    if not p['monnaie']:
        return None
    return qcm(alea, f"Quelle est la monnaie officielle {du(p)} ?", p['monnaie'], autres(alea, p, 'monnaie', liste), f"{p['monnaie']} a cours dans ce pays.")


def monnaie_vf(alea, p, liste):
    if not p['monnaie']:
        return None
    vrai = alea.random() < 0.5
    dit = p['monnaie'] if vrai else alea.choice(autres(alea, p, 'monnaie', liste))
    return vf(f"La monnaie officielle {du(p)} est {dit[0].lower() + dit[1:]}.", vrai, f"La monnaie officielle est {p['monnaie'][0].lower() + p['monnaie'][1:]}.")


def habitant(alea, p, liste):
    if not p['habitant']:
        return None
    return qcm(alea, f"Comment appelle-t-on un habitant {du(p)} ?", f"Un {p['habitant']}", [f'Un {x}' for x in autres(alea, p, 'habitant', liste)],
               f"Le nom des habitants {du(p)} est « {p['habitant']} ».")


def domaine(alea, p, liste):
    return qcm(alea, f"À quel pays correspond l'extension internet « {p['domaine']} » ?", p['nom'], autres(alea, p, 'nom', liste), f"« {p['domaine']} » est l'extension nationale {du(p)}.")


def continent(alea, p, liste):
    if not p['continent']:
        return None
    return qcm(alea, f"Sur quel continent se trouve {le(p)} ?", p['continent'], ['Afrique', 'Europe', 'Amérique', 'Asie', 'Océanie'], f"{maj(le(p))} : {p['continent']}.")


def independance(alea, p, liste):
    if not p['annee']:
        return None
    a = int(p['annee'])
    return qcm(alea, f"Quelle est l'année de l'indépendance {du(p)} ?", a, [a + e for e in (-12, -7, -5, -3, 3, 5, 8, 11) if a + e < 2020], f"L'indépendance {du(p)} date de {a}.")


def independance_vf(alea, p, liste):
    if not p['annee']:
        return None
    a, b = int(p['annee']), int(alea.choice([x['annee'] for x in liste if x['annee'] and x['annee'] != p['annee']]))
    vrai = alea.random() < 0.5
    return vf(f"L'indépendance {du(p)} date de {a if vrai else b}.", vrai, f"L'indépendance {du(p)} date de {a}.")


def independance_avant(alea):
    """Comparaison de deux pays africains, aux dates assez éloignées pour ne pas prêter à discussion"""
    p, *reste = alea.sample([x for x in AFRIQUE if x['annee']], 4)
    if any(int(x['annee']) - int(p['annee']) < 3 for x in reste):
        return None
    tous = sorted([p, *reste], key=lambda x: x['nom'])
    return qcm(alea, f"Lequel de ces pays est devenu indépendant le premier : {', '.join(x['nom'] for x in tous)} ?", p['nom'], [x['nom'] for x in reste],
               ' ; '.join(f"{x['nom']} : {x['annee']}" for x in sorted(tous, key=lambda x: x['annee'])) + '.')


def intrus_continent(alea):
    c = alea.choice(['Afrique', 'Europe', 'Amérique', 'Asie'])
    dedans = alea.sample([p for p in PAYS if p['continent'] == c], 3)
    intrus = alea.choice([p for p in PAYS if p['continent'] and p['continent'] != c])
    tous = alea.sample([*dedans, intrus], 4)
    ou = {'Afrique': 'en Afrique', 'Europe': 'en Europe', 'Amérique': 'en Amérique', 'Asie': 'en Asie'}[c]
    return qcm(alea, f"Lequel de ces pays ne se trouve pas {ou} : {', '.join(p['nom'] for p in tous)} ?", intrus['nom'], [p['nom'] for p in dedans],
               f"{maj(le(intrus))} : {intrus['continent']}.")


def capitales_multiples(alea):
    bons = alea.sample([p for p in AFRIQUE if p['capitale'] and p['capitale'] != p['nom']], 2)
    villes = ['Abidjan', 'Lagos', 'Casablanca', 'Douala', 'Cotonou', 'Le Cap', 'Alexandrie', 'Mombasa', 'Johannesburg', 'Bouaké', 'Kumasi', 'Oran', 'Pointe-Noire', 'Lubumbashi', 'Bujumbura', 'Marrakech']
    faux = alea.sample(villes, 2)
    return multiple(alea, f"Parmi {', '.join(sorted([*faux, *(p['capitale'] for p in bons)]))}, quelles villes sont des capitales d'État ?",
                    [p['capitale'] for p in bons], faux, ' ; '.join(f"{p['capitale']} : {p['nom']}" for p in bons) + '.')


def frontiere(alea, f, _):
    pays, voisins = f[0], f[1].split(', ')
    loin = [p['nom'] for p in AFRIQUE if p['nom'] not in voisins and p['nom'] != pays]
    p = PAR_NOM[pays]
    if alea.random() < 0.5:
        v = alea.choice(voisins)
        choix = alea.sample(loin, 3)
        return qcm(alea, f"Lequel de ces pays a une frontière commune avec {le(p)} : {', '.join(sorted([v, *choix]))} ?", v, choix, f"Pays africains frontaliers {du(p)} : {f[1]}.")
    if len(voisins) < 3:
        return None
    intrus, choix = alea.choice(loin), alea.sample(voisins, 3)
    return qcm(alea, f"Lequel de ces pays n'a pas de frontière avec {le(p)} : {', '.join(sorted([intrus, *choix]))} ?", intrus, choix, f"Pays africains frontaliers {du(p)} : {f[1]}.")


@infini
def frontieres(alea):
    return frontiere(alea, alea.choice(FRONTIERES), None)


def region(alea, r, liste):
    return qcm(alea, f'En Côte d\'Ivoire, quel est le chef-lieu de la région « {r[0]} » ?', r[1], [x[1] for x in liste], f'Le chef-lieu de la région « {r[0]} » est {r[1]}.')


def region_inverse(alea, r, liste):
    return qcm(alea, f'De quelle région ivoirienne {r[1]} est-elle le chef-lieu ?', r[0], [x[0] for x in liste], f'{r[1]} est le chef-lieu de la région « {r[0]} ».')


def region_vf(alea, r, liste):
    vrai = alea.random() < 0.5
    v = r[1] if vrai else alea.choice([x[1] for x in liste if x != r])
    return vf(f'{v} est le chef-lieu de la région ivoirienne « {r[0]} ».', vrai, f'Le chef-lieu de cette région est {r[1]}.')


def symbole(alea, e, liste):
    return qcm(alea, f"Quel est le symbole chimique de l'élément « {e[0].lower()} » ?", e[1], [x[1] for x in liste], f'{e[0]} : {e[1]}.')


def symbole_inverse(alea, e, liste):
    return qcm(alea, f'Quel élément chimique a pour symbole « {e[1]} » ?', e[0], [x[0] for x in liste], f'« {e[1]} » est le symbole de l\'élément {e[0].lower()}.')


def numero_atomique(alea, e, liste):
    n = int(e[2])
    return qcm(alea, f'Quel élément chimique a pour numéro atomique {n} ?', e[0], [x[0] for x in liste if abs(int(x[2]) - n) <= 12], f'Le noyau de cet élément ({e[1]}) contient {n} proton{"s" if n > 1 else ""}.')


def auteur(alea, o, liste):
    return qcm(alea, f'Qui a écrit « {o[0]} » ?', o[1], [x[1] for x in liste], f'« {o[0]} », {o[2]} écrit par {o[1]}.')


def oeuvre(alea, o, liste):
    autres_oeuvres = alea.sample([x[0] for x in liste if x[1] != o[1]], 3)
    titres = ', '.join(f'« {x} »' for x in sorted([o[0], *autres_oeuvres]))
    return qcm(alea, f'Laquelle de ces œuvres a pour auteur {o[1]} : {titres} ?', o[0], autres_oeuvres, f'Auteur de « {o[0]} » : {o[1]}.')


def auteur_vf(alea, o, liste):
    vrai = alea.random() < 0.5
    a = o[1] if vrai else alea.choice([x[1] for x in liste if x[1] != o[1]])
    return vf(f'L\'auteur de « {o[0]} » est {a}.', vrai, f'Auteur : {o[1]}.')


def sigle(alea, s, liste):
    premiers = [x[1] for x in liste if x[1].split()[0][:4] == s[1].split()[0][:4]]
    return qcm(alea, f'Que signifie le sigle « {s[0]} » ?', s[1], premiers if len(premiers) > 4 else [x[1] for x in liste], f'{s[0]} : {s[1]}.')


def sigle_inverse(alea, s, liste):
    return qcm(alea, f'Quel est le sigle de « {s[1]} » ?', s[0], [x[0] for x in liste if abs(len(x[0]) - len(s[0])) <= 2], f'{s[0]} : {s[1]}.')


def annee(alea, e, liste):
    a = int(e[1])
    return qcm(alea, f'En quelle année se situe cet événement : {e[0][0].lower() + e[0][1:]} ?', a,
               [a + d for d in (-15, -9, -6, -4, -2, 2, 4, 7, 10, 16) if a + d < 2025], f'{e[0]} : {a}.')


def annee_vf(alea, e, liste):
    a, vrai = int(e[1]), alea.random() < 0.5
    dit = a if vrai else a + alea.choice([d for d in (-20, -10, -5, 5, 10, 20) if a + d < 2025])
    return vf(f"{e[0]} {'datent' if e[0].startswith('Les ') else 'date'} de {dit}.", vrai, f'Année exacte : {a}.')


@infini
def chronologie(alea):
    quatre = alea.sample(EVENEMENTS, 4)
    quatre.sort(key=lambda e: int(e[1]))
    dernier = alea.random() < 0.4
    cible, reste = (quatre[-1], quatre[:-1]) if dernier else (quatre[0], quatre[1:])
    if any(x[1] == cible[1] for x in reste):
        return None
    ordre = alea.sample(quatre, 4)
    return qcm(alea, f"Lequel de ces événements est le plus {'récent' if dernier else 'ancien'} : {' ; '.join(e[0][0].lower() + e[0][1:] for e in ordre)} ?", cible[0], [x[0] for x in reste],
               ' ; '.join(f'{e[0]} ({e[1]})' for e in quatre) + '.')


def invention(alea, i, liste):
    return qcm(alea, f'À qui doit-on cette découverte ou invention : {i[0][0].lower() + i[0][1:]} ?', i[1], [x[1] for x in liste], f'{i[0]} : {i[1]}.')


def invention_inverse(alea, i, liste):
    return qcm(alea, f'Quelle découverte ou invention est associée à {i[1]} ?'.replace('à Les ', 'aux ').replace("à L'équipe", "à l'équipe"), i[0], [x[0] for x in liste if x[1] != i[1]], f'{i[0]} : {i[1]}.')


def personne(alea, p, liste):
    return qcm(alea, f'Qui correspond à cette description : « {p[1]} » ?', p[0], [x[0] for x in liste], f'{p[0]} : {p[1][0].lower() + p[1][1:]}.')


def personne_inverse(alea, p, liste):
    memes = [x[1] for x in liste if x[1].split()[0] == p[1].split()[0]]
    return qcm(alea, f'Laquelle de ces descriptions correspond à {p[0]} ?', p[1], memes if len(memes) > 3 else [x[1] for x in liste], f'{p[0]} : {p[1][0].lower() + p[1][1:]}.')


def siege(alea, s, liste):
    return qcm(alea, f'Dans quelle ville se trouve le siège de cette organisation : {s[0]} ?', s[1], [x[1] for x in liste], f'{s[0]} : {s[1]}.')


def siege_vf(alea, s, liste):
    vrai = alea.random() < 0.5
    v = s[1] if vrai else alea.choice([x[1] for x in liste if x[1] != s[1]])
    return vf(f'Organisation : {s[0]}. Son siège se trouve à {v}.'.replace('à Le Caire', 'au Caire'), vrai, f'Son siège est dans cette ville : {s[1]}.')


def lieu(alea, l, liste):
    return qcm(alea, f'Dans quel pays se trouve ce lieu célèbre : {l[0]} ?', l[1], [x[1] for x in liste], f'{l[0]} : {l[1]}.')


def lieu_vf(alea, l, liste):
    vrai = alea.random() < 0.5
    v = l[1] if vrai else alea.choice([x[1] for x in liste if x[1] != l[1]])
    return vf(f'Lieu célèbre : {l[0]}. Pays : {v}.', vrai, f'{l[0]} : {l[1]}.')


def art(alea, o, liste):
    return qcm(alea, f'À quel artiste doit-on « {o[0]} » ?', o[1], [x[1] for x in liste], f'« {o[0]} » : {o[1]}.')


def directe(alea, q, _):
    return qcm(alea, q[0], q[1], q[2].split(' ; '), f'Bonne réponse : {q[1]}.')


def directe_vf(alea, q, _):
    vrai = alea.random() < 0.5
    dit = q[1] if vrai else alea.choice(q[2].split(' ; '))
    return vf(f'À la question « {q[0]} », la bonne réponse est : {dit}.', vrai, f'Bonne réponse : {q[1]}.')


def paires(liste, a='nom', b='capitale'):
    return [(p[a], p[b]) for p in liste if p[a] != p[b]]


def deux(table):
    return [(x[0], x[1]) for x in table]


THEMES = [
    ('Capitales d\'Afrique', avec(depuis(AFRIQUE, capitale, pays_de_capitale, capitale_vf), associations('Capitales d\'Afrique', paires(AFRIQUE)))),
    ('Capitales du monde', avec(depuis(AILLEURS, capitale, pays_de_capitale, capitale_vf), associations('Capitales du monde', paires(AILLEURS)))),
    ('Monnaies et habitants', avec(depuis(PAYS, monnaie, monnaie_vf, habitant), associations('Monnaies', paires(PAYS, b='monnaie')), 5)),
    ('Pays et continents', melange(depuis(PAYS, continent, domaine), infini(intrus_continent))),
    ('Indépendances', melange(depuis(PAYS, independance, independance_vf), infini(independance_avant))),
    ('Afrique : frontières et villes', melange(frontieres, infini(capitales_multiples))),
    ('Côte d\'Ivoire : régions et citoyenneté',
     avec(melange(depuis(CIVISME, directe, directe_vf), depuis(REGIONS_CI, region, region_inverse, region_vf)),
          associations('Régions de Côte d\'Ivoire et chefs-lieux', deux(REGIONS_CI)))),
    ('Histoire : les grandes dates', avec(depuis(EVENEMENTS, annee, annee_vf), associations('Dates historiques', deux(EVENEMENTS)), 3)),
    ('Histoire : chronologie', chronologie),
    ('Littérature', avec(depuis(OEUVRES, auteur, oeuvre, auteur_vf), associations('Œuvres et auteurs', deux(OEUVRES)), 5)),
    ('Organisations et sigles', avec(melange(depuis(SIGLES, sigle, sigle_inverse), depuis(SIEGES, siege, siege_vf)),
                                     associations('Organisations et villes de leur siège', deux(SIEGES)))),
    ('Sciences', avec(melange(depuis(SCIENCES, directe, directe_vf), depuis(ELEMENTS, symbole, symbole_inverse, numero_atomique)),
                      associations('Éléments chimiques et symboles', deux(ELEMENTS)), 5)),
    ('Personnages et inventions', avec(melange(depuis(PERSONNES, personne, personne_inverse), depuis(INVENTIONS, invention, invention_inverse)),
                                       melange(associations('Personnages célèbres', deux(PERSONNES)), associations('Découvertes et inventions', deux(INVENTIONS))), 3)),
    ('Monuments, arts et sports', avec(melange(depuis(LIEUX, lieu, lieu_vf), depuis(ARTS, art), depuis(GEO_SPORT, directe, directe_vf)),
                                       melange(associations('Lieux célèbres', deux(LIEUX)), associations('Œuvres d\'art et artistes', deux(ARTS))), 5)),
]
