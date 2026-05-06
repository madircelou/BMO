from demandes.models import Demande


def global_context(request):
    context = {}
    if request.user.is_authenticated:
        if hasattr(request.user, 'role'):
            if request.user.role in ['DIRECTION', 'ADMIN']:
                context['pending_count'] = Demande.objects.filter(statut='EN_ATTENTE').count()
            elif request.user.role == 'MANAGER':
                context['pending_count'] = Demande.objects.filter(
                    manager=request.user, statut='EN_ATTENTE'
                ).count()
    return context
