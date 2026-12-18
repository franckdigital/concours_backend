"""Recherche des matières et des leçons citées dans un fichier Excel importé."""
import re

from .models import Categorie, Domaine, Lecon, Matiere, SousCategorie


def _sans_precision(nom):
    """« Logique Numérique (Aptitude Numérique) » -> « logique numérique »"""
    return re.sub(r'\s*\([^)]*\)\s*$', '', nom).strip().lower()


def trouver_matiere_ena(nom):
    """Matière du premier tour ENA portant ce nom, la précision entre parenthèses étant facultative."""
    matieres = Matiere.objects.filter(choix_concours='ENA', tour_ena='premier_tour').order_by('id')
    exacte = matieres.filter(nom__iexact=nom.strip()).first()
    if exacte:
        return exacte
    proches = [m for m in matieres if _sans_precision(m.nom) == _sans_precision(nom)]
    return proches[0] if len(proches) == 1 else None


def trouver_ou_creer_domaine(matiere, categorie, sous_categorie, domaine):
    """Domaine rangé sous Catégorie > Sous-catégorie ; ce qui manque est créé. None si l'un des trois noms est vide."""
    if not (categorie and sous_categorie and domaine):
        return None
    parent = {'matiere': matiere}
    for modele, nom, champ in ((Categorie, categorie, 'categorie'), (SousCategorie, sous_categorie, 'sous_categorie'), (Domaine, domaine, None)):
        element = modele.objects.filter(nom__iexact=nom, **parent).first() or modele.objects.create(nom=nom, **parent)
        parent = {champ: element}
    return element


def trouver_ou_creer_lecon(nom, matiere, type_lecon, domaine=None):
    """
    Une leçon est identifiée par son nom ET son domaine : « Sport » peut exister pour chaque pays.
    Une leçon du même nom encore sans domaine est rangée dans le domaine indiqué.
    """
    lecons = Lecon.objects.filter(nom__iexact=nom, matiere=matiere, type_lecon=type_lecon).order_by('id')
    sans_domaine = lecons.filter(domaine__isnull=True).first()
    if domaine is None:
        lecon = sans_domaine or lecons.first()
    else:
        lecon = lecons.filter(domaine=domaine).first()
        if not lecon and sans_domaine:
            lecon = sans_domaine
            lecon.domaine = domaine
            lecon.save(update_fields=['domaine'])
    return lecon or Lecon.objects.create(
        nom=nom, matiere=matiere, type_lecon=type_lecon, domaine=domaine,
        ordre=Lecon.objects.filter(matiere=matiere, type_lecon=type_lecon).count() + 1,
    )
