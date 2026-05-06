from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings
from .models import Demande, HistoriqueDemande, ChampDynamique, Societe, Vehicule, Formation, ZoneGeographique
from .forms import DemandeForm, ValidationForm, FiltreDemandeForm


def get_filtered_demandes(request, base_qs=None):
    qs = base_qs if base_qs is not None else Demande.objects.all()
    form = FiltreDemandeForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('statut'):
            qs = qs.filter(statut=form.cleaned_data['statut'])
        if form.cleaned_data.get('societe'):
            qs = qs.filter(societe=form.cleaned_data['societe'])
        if form.cleaned_data.get('type_contrat'):
            qs = qs.filter(type_contrat=form.cleaned_data['type_contrat'])
        if form.cleaned_data.get('date_debut'):
            qs = qs.filter(date_creation__date__gte=form.cleaned_data['date_debut'])
        if form.cleaned_data.get('date_fin'):
            qs = qs.filter(date_creation__date__lte=form.cleaned_data['date_fin'])
        if form.cleaned_data.get('recherche'):
            q = form.cleaned_data['recherche']
            qs = qs.filter(Q(reference__icontains=q) | Q(lieu_prise_service__icontains=q))
    return qs, form


@login_required
def demande_list(request):
    user = request.user
    if user.is_superuser or user.role in ['ADMIN', 'DIRECTION']:
        base_qs = Demande.objects.select_related('manager', 'societe', 'validateur')
    elif user.role == 'MANAGER':
        base_qs = Demande.objects.filter(manager=user).select_related('societe')
    else:  # RH
        base_qs = Demande.objects.filter(statut='VALIDEE').select_related('manager', 'societe')

    qs, filtre_form = get_filtered_demandes(request, base_qs)
    paginator = Paginator(qs, settings.DEMANDES_PER_PAGE)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'demandes/list.html', {
        'demandes': page,
        'filtre_form': filtre_form,
        'total': qs.count(),
    })


@login_required
def demande_detail(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    # Access control
    if not (user.is_superuser or user.role in ['ADMIN', 'DIRECTION', 'RH'] or demande.manager == user):
        messages.error(request, 'Accès non autorisé.')
        return redirect('demandes:list')
    historique = demande.historique.select_related('utilisateur').all()
    return render(request, 'demandes/detail.html', {
        'demande': demande, 'historique': historique,
        'champs_dynamiques': ChampDynamique.objects.filter(
            type_contrat__in=[demande.type_contrat, 'ALL'], actif=True
        ),
    })


@login_required
def demande_create(request):
    user = request.user
    if not (user.is_superuser or user.role in ['MANAGER', 'ADMIN']):
        messages.error(request, 'Vous n\'avez pas le droit de créer une demande.')
        return redirect('demandes:list')

    form = DemandeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        demande = form.save(commit=False)
        demande.manager = user
        demande.statut = 'BROUILLON'
        demande.save()
        form.save_m2m()
        HistoriqueDemande.objects.create(
            demande=demande, utilisateur=user, action='CREATION',
            nouveau_statut='BROUILLON', commentaire='Création de la demande'
        )
        messages.success(request, f'Demande {demande.reference} créée avec succès.')
        if 'soumettre' in request.POST:
            return redirect('demandes:submit', pk=demande.pk)
        return redirect('demandes:detail', pk=demande.pk)

    champs_dynamiques = ChampDynamique.objects.filter(actif=True).order_by('type_contrat', 'ordre')
    return render(request, 'demandes/form.html', {
        'form': form, 'title': 'Nouvelle demande de recrutement',
        'champs_dynamiques': champs_dynamiques,
        'societes': Societe.objects.filter(actif=True),
        'vehicules': Vehicule.objects.filter(actif=True),
        'formations': Formation.objects.filter(actif=True),
        'zones': ZoneGeographique.objects.all(),
    })


@login_required
def demande_update(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not demande.can_edit(user):
        messages.error(request, 'Vous ne pouvez pas modifier cette demande.')
        return redirect('demandes:detail', pk=pk)

    old_statut = demande.statut
    form = DemandeForm(request.POST or None, instance=demande)
    if request.method == 'POST' and form.is_valid():
        demande = form.save()
        HistoriqueDemande.objects.create(
            demande=demande, utilisateur=user, action='MODIFICATION',
            ancien_statut=old_statut, nouveau_statut=demande.statut,
            commentaire='Modification de la demande'
        )
        messages.success(request, f'Demande {demande.reference} mise à jour.')
        if 'soumettre' in request.POST:
            return redirect('demandes:submit', pk=demande.pk)
        return redirect('demandes:detail', pk=pk)

    champs_dynamiques = ChampDynamique.objects.filter(actif=True).order_by('type_contrat', 'ordre')
    return render(request, 'demandes/form.html', {
        'form': form, 'demande': demande,
        'title': f'Modifier la demande {demande.reference}',
        'champs_dynamiques': champs_dynamiques,
    })


@login_required
def demande_submit(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not demande.can_submit(user):
        messages.error(request, 'Vous ne pouvez pas soumettre cette demande.')
        return redirect('demandes:detail', pk=pk)

    if request.method == 'POST':
        old_statut = demande.statut
        demande.statut = 'EN_ATTENTE'
        demande.date_soumission = timezone.now()
        demande.save()
        HistoriqueDemande.objects.create(
            demande=demande, utilisateur=user, action='SOUMISSION',
            ancien_statut=old_statut, nouveau_statut='EN_ATTENTE',
            commentaire='Demande soumise pour validation'
        )
        # Send email notification
        _send_notification_email(demande, 'soumission')
        messages.success(request, f'Demande {demande.reference} soumise pour validation.')
        return redirect('demandes:detail', pk=pk)

    # Analyse JCMO de conformité légale
    alertes_jcmo = []
    erreur_jcmo = None
    try:
        intitule = f"Conducteur {' '.join([v.nom for v in demande.vehicules.all()])}"
        description = f"Poste de conducteur. Formations requises: {' '.join([f.nom for f in demande.formations.all()])}. Lieu: {demande.lieu_prise_service}."
        contrat_map = {'CDI': 'CDI', 'CDD': 'CDD', 'INTERIM': 'MIS'}
        alertes_jcmo, erreur_jcmo = analyser_offre(
            intitule=intitule,
            description=description,
            type_contrat=contrat_map.get(demande.type_contrat, '')
        )
    except Exception:
        pass

    return render(request, 'demandes/confirm_submit.html', {
        'demande': demande,
        'alertes_jcmo': alertes_jcmo,
        'erreur_jcmo': erreur_jcmo,
    })


@login_required
def demande_validate(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not demande.can_validate(user):
        messages.error(request, 'Vous n\'avez pas les droits pour valider cette demande.')
        return redirect('demandes:detail', pk=pk)

    form = ValidationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        action = form.cleaned_data['action']
        commentaire = form.cleaned_data['commentaire']
        old_statut = demande.statut

        if action == 'VALIDER':
            demande.statut = 'VALIDEE'
            demande.validateur = user
            demande.date_validation = timezone.now()
            hist_action = 'VALIDATION'
            msg = f'Demande {demande.reference} validée avec succès.'
        else:
            demande.statut = 'REJETEE'
            demande.validateur = user
            demande.date_validation = timezone.now()
            hist_action = 'REJET'
            msg = f'Demande {demande.reference} rejetée.'

        demande.commentaire_validation = commentaire
        demande.save()

        HistoriqueDemande.objects.create(
            demande=demande, utilisateur=user, action=hist_action,
            ancien_statut=old_statut, nouveau_statut=demande.statut,
            commentaire=commentaire
        )
        _send_notification_email(demande, 'validation')
        messages.success(request, msg)
        return redirect('demandes:detail', pk=pk)

    return render(request, 'demandes/validate.html', {'demande': demande, 'form': form})


@login_required
def demande_delete(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not (user.is_superuser or user.role == 'ADMIN' or
            (demande.manager == user and demande.statut == 'BROUILLON')):
        messages.error(request, 'Vous ne pouvez pas supprimer cette demande.')
        return redirect('demandes:detail', pk=pk)
    if request.method == 'POST':
        ref = demande.reference
        demande.delete()
        messages.success(request, f'Demande {ref} supprimée.')
        return redirect('demandes:list')
    return render(request, 'demandes/confirm_delete.html', {'demande': demande})


def _send_notification_email(demande, event_type):
    """Send email notifications for demand status changes."""
    from django.core.mail import send_mail
    from django.conf import settings

    try:
        if event_type == 'soumission':
            from accounts.models import User
            validators = User.objects.filter(role__in=['DIRECTION', 'ADMIN'], actif=True)
            recipient_list = list(validators.values_list('email', flat=True))
            subject = f'[BMO] Nouvelle demande à valider - {demande.reference}'
            body = (f'Une nouvelle demande de recrutement nécessite votre validation.\n\n'
                    f'Référence: {demande.reference}\n'
                    f'Manager: {demande.manager.get_full_name()}\n'
                    f'Société: {demande.societe}\n'
                    f'Type contrat: {demande.get_type_contrat_display()}\n'
                    f'Lieu: {demande.lieu_prise_service}\n\n'
                    f'Connectez-vous à l\'application BMO pour traiter cette demande.')
        else:
            recipient_list = [demande.manager.email] if demande.manager.email else []
            if demande.statut == 'VALIDEE':
                subject = f'[BMO] Votre demande {demande.reference} a été validée'
                body = f'Votre demande de recrutement {demande.reference} a été validée.'
            else:
                subject = f'[BMO] Votre demande {demande.reference} a été rejetée'
                body = (f'Votre demande {demande.reference} a été rejetée.\n\n'
                        f'Commentaire: {demande.commentaire_validation}')

        if recipient_list:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=True)
    except Exception:
        pass
