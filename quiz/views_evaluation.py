"""
Vues pour les évaluations ENA par matière avec gestion des questions uniques
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import logging

from prepaconcours.models import Matiere, SessionQuiz
from prepaconcours.serializers import SessionQuizSerializer
from prepaconcours.tirage import LimiteAtteinte
from .evaluation_manager import get_evaluation_manager

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def evaluation_stats(request):
    """Récupère les statistiques d'évaluation de l'utilisateur"""
    try:
        manager = get_evaluation_manager(request.user)
        stats = manager.get_weekly_evaluation_stats()
        
        return Response({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Erreur récupération stats évaluation: {e}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def matiere_evaluation_stats(request, matiere_id):
    """Récupère les statistiques d'évaluation pour une matière spécifique"""
    try:
        manager = get_evaluation_manager(request.user)
        stats = manager.get_matiere_evaluation_stats(matiere_id)
        
        return Response({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Erreur récupération stats matière {matiere_id}: {e}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_matiere_evaluation(request):
    """Crée une session d'évaluation pour une matière spécifique"""
    matiere_id = str(request.data.get('matiere_id') or '')
    if not matiere_id.isdigit():
        return Response({'success': False, 'error': 'matiere_id est requis'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        session = get_evaluation_manager(request.user).create_matiere_evaluation_session(
            int(matiere_id), request.data.get('nb_questions'), request.data.get('lecon_id'))
    except LimiteAtteinte as limite:
        return Response({'success': False, 'error': limite.detail['detail'], **limite.detail}, status=limite.status_code)
    except ValueError as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Erreur création évaluation matière: {e}")
        return Response({
            'success': False,
            'error': 'Erreur interne lors de la création de l\'évaluation'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response({
        'success': True,
        'data': SessionQuizSerializer(session).data,
        'message': f'Évaluation {session.matiere.nom} créée avec {session.nb_questions} questions',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def available_questions_count(request, matiere_id):
    """Récupère le nombre de questions disponibles pour une matière"""
    stats = get_evaluation_manager(request.user).get_matiere_evaluation_stats(matiere_id)
    return Response({
        'success': True,
        'data': {
            'matiere_id': matiere_id,
            'available_questions': stats['available_questions_count'],
            'used_questions_this_week': 0,
            'restantes_aujourdhui': stats['restantes_aujourdhui'],
            'can_start_evaluation': stats['can_start_matiere_evaluation'],
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def matieres_with_evaluation_stats(request):
    """Récupère toutes les matières ENA avec leurs statistiques d'évaluation"""
    try:
        # Récupérer toutes les matières ENA
        matieres = Matiere.objects.filter(choix_concours='ENA')
        manager = get_evaluation_manager(request.user)
        
        matieres_data = []
        for matiere in matieres:
            try:
                stats = manager.get_matiere_evaluation_stats(matiere.id)
                
                matiere_data = {
                    'id': matiere.id,
                    'nom': matiere.nom,
                    'cycle': matiere.cycle_id,
                    'description': getattr(matiere, 'description', ''),
                    'available_questions': stats['available_questions_count'],
                    'can_start_evaluation': stats['can_start_matiere_evaluation'],
                    'total_evaluations': stats['matiere_evaluations_total'],
                    'restantes_aujourdhui': stats['restantes_aujourdhui'],
                }
                
                # Ajouter toutes les matières ENA (le filtrage se fait côté frontend)
                matieres_data.append(matiere_data)
                    
            except Exception as e:
                logger.warning(f"Erreur stats pour matière {matiere.nom}: {e}")
                continue
        
        return Response({
            'success': True,
            'data': matieres_data,
            'evaluation_stats': manager.get_weekly_evaluation_stats()
        })
        
    except Exception as e:
        logger.error(f"Erreur récupération matières avec stats: {e}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reset_weekly_evaluations(request):
    """Reset les évaluations hebdomadaires (pour les tests ou admin)"""
    try:
        # Cette fonction ne devrait être accessible qu'aux admins en production
        if not request.user.is_staff:
            return Response({
                'success': False,
                'error': 'Accès non autorisé'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Supprimer les sessions d'évaluation de cette semaine
        manager = get_evaluation_manager(request.user)
        stats = manager.get_weekly_evaluation_stats()
        
        sessions_deleted = SessionQuiz.objects.filter(
            utilisateur=request.user,
            date_debut__date__range=[stats['week_start'], stats['week_end']],
            choix_concours='ENA'
        ).delete()
        
        return Response({
            'success': True,
            'message': f'{sessions_deleted[0]} sessions d\'évaluation supprimées',
            'data': {
                'sessions_deleted': sessions_deleted[0],
                'week_range': [stats['week_start'], stats['week_end']]
            }
        })
        
    except Exception as e:
        logger.error(f"Erreur reset évaluations: {e}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
