"""
Notifications de l'application mobile : annonces de l'administration et messages automatiques.

Les messages automatiques sont créés quand le candidat ouvre l'accueil : rien à programmer sur le serveur.
Leur clé évite de les envoyer deux fois.
"""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework import mixins, permissions, serializers, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .classement import note_sur_20
from .models import Abonnement, Notification, SessionComposition, Utilisateur
from .statistiques import statistiques_utilisateur
from .views import scores_evaluation

# Les mêmes que dans l'application mobile (lib/etapesExamens.ts)
SEUIL_EVALUATION = 30
SEUIL_COMPOSITION = 50
MAXIMUM = 50


def _virgule(nombre):
    return f'{nombre:.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def _messages(user, deja):
    """(clé, type, titre, texte, lien) des messages à envoyer maintenant"""
    maintenant = timezone.now()
    if 'bienvenue' not in deja:
        yield ('bienvenue', 'bienvenue', 'Bienvenue sur Prépa Concours CI',
               'Commencez par un quiz : vos résultats ouvriront les évaluations, puis la composition nationale.', 'quiz')

    if 'evaluation-ouverte' not in deja:
        if statistiques_utilisateur(user, 'ENA')['averageScore'] >= SEUIL_EVALUATION:
            yield ('evaluation-ouverte', 'evaluation', 'L\'évaluation vous est ouverte',
                   f'Vous avez atteint {SEUIL_EVALUATION} % de moyenne aux quiz. Mesurez votre niveau.', 'evaluation')
    if 'composition-ouverte' not in deja:
        scores = scores_evaluation(user)
        if scores and sum(scores) / len(scores) >= SEUIL_COMPOSITION:
            yield ('composition-ouverte', 'examen', 'La composition nationale vous est ouverte',
                   f'Vous avez atteint {SEUIL_COMPOSITION} % de moyenne aux évaluations. Passez l\'examen en conditions réelles.', 'examen')

    for s in SessionComposition.objects.filter(
            utilisateur=user, est_terminee=True, type_session='composition',
            date_fin__gte=maintenant - timedelta(days=7)).order_by('date_fin'):
        if f'composition-{s.pk}' not in deja:
            note = note_sur_20(s.score_final, s.nombre_total_questions)
            yield (f'composition-{s.pk}', 'resultat', 'Votre résultat est arrivé',
                   f'{s.get_matiere_combinee_display()} : {_virgule(note)} / 20. Découvrez votre place au classement national.', 'classement')

    actif = Abonnement.objects.filter(
        utilisateur=user, statut='actif', date_fin__gt=maintenant).select_related('plan').order_by('-date_fin').first()
    if actif:
        jour = timezone.localtime(actif.date_fin).strftime('%d/%m/%Y')
        if f'actif-{actif.pk}' not in deja and actif.date_debut >= maintenant - timedelta(days=7):
            yield (f'actif-{actif.pk}', 'abonnement', f'{actif.plan.nom} activé', f'Votre abonnement est valable jusqu\'au {jour}.', '')
        if (f'fin-{actif.pk}' not in deja and actif.plan.duree != '24h'
                and actif.date_fin - maintenant <= timedelta(days=3)):
            yield (f'fin-{actif.pk}', 'abonnement', 'Votre abonnement se termine bientôt',
                   f'Il prend fin le {jour}. Renouvelez-le pour continuer sans interruption.', 'abonnement')
    else:
        fini = Abonnement.objects.filter(
            utilisateur=user, statut__in=['actif', 'expire'], date_fin__lte=maintenant,
            date_fin__gt=maintenant - timedelta(days=30)).order_by('-date_fin').first()
        if fini and f'expire-{fini.pk}' not in deja:
            yield (f'expire-{fini.pk}', 'abonnement', 'Votre abonnement est terminé',
                   'Choisissez un plan pour reprendre vos quiz et vos évaluations.', 'abonnement')


def creer_automatiques(user):
    deja = set(Notification.objects.filter(utilisateur=user).values_list('cle', flat=True))
    for cle, type_, titre, texte, lien in _messages(user, deja):
        Notification.objects.get_or_create(
            utilisateur=user, cle=cle, defaults={'type': type_, 'titre': titre, 'texte': texte, 'lien': lien})


def notifications_de(user):
    """Les siennes, et les annonces faites depuis son inscription"""
    return Notification.objects.filter(
        Q(utilisateur=user) | Q(utilisateur=None, date_creation__gte=user.date_inscription))


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def liste(request):
    user = request.user
    creer_automatiques(user)
    toutes = notifications_de(user)
    vues_le = user.notifications_vues_le
    return Response({
        'non_lues': (toutes.filter(date_creation__gt=vues_le) if vues_le else toutes).count(),
        'notifications': [{
            'id': n.pk, 'type': n.type, 'titre': n.titre, 'texte': n.texte, 'lien': n.lien,
            'date': n.date_creation.isoformat(), 'lue': bool(vues_le and n.date_creation <= vues_le),
        } for n in toutes[:MAXIMUM]],
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def marquer_lues(request):
    """Le candidat a ouvert la page : tout ce qui est arrivé jusqu'ici est lu"""
    Utilisateur.objects.filter(pk=request.user.pk).update(notifications_vues_le=timezone.now())
    return Response({'non_lues': 0})


class AnnonceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'titre', 'texte', 'lien', 'date_creation']
        read_only_fields = ['date_creation']


class AnnonceViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """Annonces à tous les candidats, depuis l'administration"""
    queryset = Notification.objects.filter(utilisateur=None)
    serializer_class = AnnonceSerializer
    permission_classes = [permissions.IsAdminUser]
