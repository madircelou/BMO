from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Avg, Q, F
from django.db.models.functions import TruncMonth, TruncWeek
from django.utils import timezone
from datetime import timedelta, date
from demandes.models import Demande, Societe
from accounts.models import User


@login_required
def index(request):
    """Main dashboard view."""
    if not request.user.is_authenticated:
        return redirect('accounts:login')
    return redirect('dashboard:dashboard')


@login_required
def dashboard(request):
    user = request.user
    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)

    if user.is_superuser or user.role in ['ADMIN', 'DIRECTION']:
        base_qs = Demande.objects.all()
    elif user.role == 'MANAGER':
        base_qs = Demande.objects.filter(manager=user)
    else:
        base_qs = Demande.objects.filter(statut='VALIDEE')

    # KPI cards
    stats = {
        'total': base_qs.count(),
        'brouillons': base_qs.filter(statut='BROUILLON').count(),
        'en_attente': base_qs.filter(statut='EN_ATTENTE').count(),
        'validees': base_qs.filter(statut='VALIDEE').count(),
        'rejetees': base_qs.filter(statut='REJETEE').count(),
        'ce_mois': base_qs.filter(date_creation__gte=thirty_days_ago).count(),
    }

    # Taux de validation
    soumises = base_qs.filter(statut__in=['VALIDEE', 'REJETEE']).count()
    stats['taux_validation'] = round((stats['validees'] / soumises * 100) if soumises > 0 else 0, 1)

    # Délai moyen de traitement
    demandes_traitees = base_qs.filter(
        statut__in=['VALIDEE', 'REJETEE'],
        date_soumission__isnull=False,
        date_validation__isnull=False
    )
    if demandes_traitees.exists():
        total_delai = sum(
            (d.date_validation - d.date_soumission).days
            for d in demandes_traitees
        )
        stats['delai_moyen'] = round(total_delai / demandes_traitees.count(), 1)
    else:
        stats['delai_moyen'] = 0

    # Recent demands
    recentes = base_qs.select_related('manager', 'societe').order_by('-date_creation')[:8]

    # Demands requiring attention (direction only)
    a_valider = []
    if user.role in ['DIRECTION', 'ADMIN'] or user.is_superuser:
        a_valider = Demande.objects.filter(statut='EN_ATTENTE').select_related('manager', 'societe').order_by('date_soumission')[:5]

    context = {
        'stats': stats,
        'recentes': recentes,
        'a_valider': a_valider,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def analytics(request):
    """Advanced analytics page with Chart.js."""
    user = request.user
    if user.role in ['ADMIN', 'DIRECTION'] or user.is_superuser:
        base_qs = Demande.objects.all()
    elif user.role == 'MANAGER':
        base_qs = Demande.objects.filter(manager=user)
    else:
        base_qs = Demande.objects.filter(statut='VALIDEE')

    return render(request, 'dashboard/analytics.html', {
        'total_demandes': base_qs.count(),
    })


@login_required
def api_chart_evolution(request):
    """API endpoint: demands evolution over last 12 months."""
    user = request.user
    if user.role in ['ADMIN', 'DIRECTION'] or user.is_superuser:
        base_qs = Demande.objects.all()
    else:
        base_qs = Demande.objects.filter(manager=user)

    twelve_months_ago = timezone.now() - timedelta(days=365)
    data = (base_qs.filter(date_creation__gte=twelve_months_ago)
            .annotate(mois=TruncMonth('date_creation'))
            .values('mois')
            .annotate(total=Count('id'), validees=Count('id', filter=Q(statut='VALIDEE')))
            .order_by('mois'))

    labels = []
    totaux = []
    validees = []
    MONTHS_FR = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']

    for item in data:
        labels.append(f"{MONTHS_FR[item['mois'].month - 1]} {item['mois'].year}")
        totaux.append(item['total'])
        validees.append(item['validees'])

    return JsonResponse({'labels': labels, 'totaux': totaux, 'validees': validees})


@login_required
def api_chart_societe(request):
    """API endpoint: demands by company."""
    data = (Demande.objects.values('societe__nom')
            .annotate(total=Count('id'))
            .order_by('-total')[:10])
    return JsonResponse({
        'labels': [d['societe__nom'] for d in data],
        'data': [d['total'] for d in data],
    })


@login_required
def api_chart_contrat(request):
    """API endpoint: demands by contract type."""
    data = (Demande.objects.values('type_contrat')
            .annotate(total=Count('id'))
            .order_by('-total'))
    labels_map = {'CDI': 'CDI', 'CDD': 'CDD', 'INTERIM': 'Intérim'}
    return JsonResponse({
        'labels': [labels_map.get(d['type_contrat'], d['type_contrat']) for d in data],
        'data': [d['total'] for d in data],
    })


@login_required
def api_chart_statut(request):
    """API endpoint: demands by status."""
    data = (Demande.objects.values('statut')
            .annotate(total=Count('id'))
            .order_by('-total'))
    labels_map = {'BROUILLON': 'Brouillon', 'EN_ATTENTE': 'En attente',
                  'VALIDEE': 'Validée', 'REJETEE': 'Rejetée'}
    colors_map = {'BROUILLON': '#6c757d', 'EN_ATTENTE': '#ffc107',
                  'VALIDEE': '#198754', 'REJETEE': '#dc3545'}
    return JsonResponse({
        'labels': [labels_map.get(d['statut'], d['statut']) for d in data],
        'data': [d['total'] for d in data],
        'colors': [colors_map.get(d['statut'], '#007bff') for d in data],
    })


@login_required
def api_chart_delais(request):
    """API endpoint: processing delays by month."""
    data = []
    labels = []
    MONTHS_FR = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']

    demandes = (Demande.objects.filter(
        statut__in=['VALIDEE', 'REJETEE'],
        date_soumission__isnull=False,
        date_validation__isnull=False
    ).annotate(mois=TruncMonth('date_validation'))
     .values('mois').annotate(nb=Count('id'))
     .order_by('mois'))

    for item in demandes:
        labels.append(f"{MONTHS_FR[item['mois'].month - 1]} {item['mois'].year}")
        # Calculate avg delay for this month
        month_demands = Demande.objects.filter(
            statut__in=['VALIDEE', 'REJETEE'],
            date_validation__year=item['mois'].year,
            date_validation__month=item['mois'].month,
            date_soumission__isnull=False,
            date_validation__isnull=False
        )
        if month_demands.exists():
            avg = sum((d.date_validation - d.date_soumission).days for d in month_demands) / month_demands.count()
            data.append(round(avg, 1))
        else:
            data.append(0)

    return JsonResponse({'labels': labels, 'data': data})
