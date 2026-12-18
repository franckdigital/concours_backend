"""Suivi des questions pour l'administration : dates d'ajout, total par semaine, liste paginée, suppression par filtre."""
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Max, Q
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

OBJECTIF_PAR_JOUR = 200  # par matière et par type
OBJECTIF_PAR_SEMAINE = OBJECTIF_PAR_JOUR * 7
JOURS_ENTRE_DEUX_AJOUTS = 7
SEMAINES = 8
TAILLE_MAXIMUM = 200


def suivi(questions, champ_date, champ_groupe, groupes, objectif=OBJECTIF_PAR_SEMAINE):
    """
    questions : queryset ; champ_date : date d'ajout ; groupes : [(valeur de champ_groupe, nom affiché)].
    Une semaine va du lundi au dimanche.
    """
    maintenant = timezone.localtime()
    lundi = (maintenant - timedelta(days=maintenant.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    cette_semaine = Count('id', filter=Q(**{f'{champ_date}__gte': lundi}))
    par_groupe = {ligne[champ_groupe]: ligne for ligne in questions.order_by().values(champ_groupe).annotate(
        total=Count('id'), cette_semaine=cette_semaine, dernier_ajout=Max(champ_date), derniere_generation=Max('date_generation'))}

    debuts = [lundi - timedelta(weeks=i) for i in range(SEMAINES)]
    par_semaine = questions.aggregate(**{
        f's{i}': Count('id', filter=Q(**{f'{champ_date}__gte': debut, f'{champ_date}__lt': debut + timedelta(weeks=1)}))
        for i, debut in enumerate(debuts)})

    dernier = max((ligne['dernier_ajout'] for ligne in par_groupe.values()), default=None)
    precedent = None
    if dernier:
        jour = timezone.localtime(dernier).replace(hour=0, minute=0, second=0, microsecond=0)
        precedent = questions.filter(**{f'{champ_date}__lt': jour}).aggregate(d=Max(champ_date))['d']
    prochain = timezone.localtime(dernier).date() + timedelta(days=JOURS_ENTRE_DEUX_AJOUTS) if dernier else None
    return {
        'total': sum(ligne['total'] for ligne in par_groupe.values()),
        'total_cette_semaine': par_semaine['s0'],
        'objectif_par_matiere': objectif,
        'dernier_ajout': dernier,
        'ajout_precedent': precedent,
        'prochain_ajout': prochain,
        'en_retard': bool(prochain and prochain < maintenant.date()),
        'matieres': [{
            'id': valeur, 'nom': nom, 'total': 0, 'cette_semaine': 0, 'dernier_ajout': None, 'derniere_generation': None,
            **{k: v for k, v in par_groupe.get(valeur, {}).items() if k != champ_groupe},
        } for valeur, nom in groupes],
        'semaines': [{'debut': debut.date(), 'fin': (debut + timedelta(days=6)).date(), 'total': par_semaine[f's{i}']}
                     for i, debut in enumerate(debuts)],
    }


class ListeQuestionsMixin:
    """
    GET ?page=1&taille=10&recherche=... : {count, total, results}. Sans `page`, la liste entière est renvoyée comme avant.
    POST supprimer/ {"tout": true, "attendu": 1400} : supprime ce que désignent les mêmes filtres, dans l'adresse.
    """
    champs_recherche = ()
    serializer_liste = None

    def _recherche(self, questions):
        texte = self.request.query_params.get('recherche', '').strip()
        if not texte:
            return questions
        condition = Q()
        for champ in self.champs_recherche:
            condition |= Q(**{f'{champ}__icontains': texte})
        return questions.filter(condition)

    def list(self, request, *args, **kwargs):
        if 'page' not in request.query_params:
            return super().list(request, *args, **kwargs)
        try:
            page = max(int(request.query_params['page']), 1)
            taille = min(max(int(request.query_params.get('taille', 10)), 1), TAILLE_MAXIMUM)
        except ValueError:
            return Response({'detail': 'Page invalide.'}, status=status.HTTP_400_BAD_REQUEST)
        toutes = self.get_queryset()
        trouvees = self._recherche(toutes)
        nombre = trouvees.count()
        page = min(page, max(-(-nombre // taille), 1))  # après une suppression, la dernière page peut avoir disparu
        lignes = trouvees[(page - 1) * taille:page * taille]
        return Response({
            'count': nombre,
            'total': toutes.count() if trouvees is not toutes else nombre,
            'page': page,
            'results': self.serializer_liste(lignes, many=True, context=self.get_serializer_context()).data,
        })

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def supprimer(self, request):
        if request.data.get('tout') is not True:
            return super().supprimer(request)
        with transaction.atomic():
            questions = self._recherche(self.get_queryset())
            nombre = questions.count()
            if request.data.get('attendu') != nombre:
                return Response({'detail': 'La liste a changé entre-temps. Rechargez la page, puis recommencez.'}, status=status.HTTP_409_CONFLICT)
            questions.order_by().delete()
        return Response({'supprimes': nombre})
