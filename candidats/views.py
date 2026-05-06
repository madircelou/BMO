from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Candidat
from .forms import CandidatForm, FiltreCandidatForm
from demandes.models import Demande


@login_required
def candidat_list(request):
    qs = Candidat.objects.prefetch_related('formations', 'vehicules', 'zones')
    form = FiltreCandidatForm(request.GET)

    if form.is_valid():
        if form.cleaned_data.get('recherche'):
            q = form.cleaned_data['recherche']
            qs = qs.filter(Q(nom__icontains=q) | Q(prenom__icontains=q) | Q(ville__icontains=q) | Q(email__icontains=q))
        if form.cleaned_data.get('statut'):
            qs = qs.filter(statut=form.cleaned_data['statut'])
        if form.cleaned_data.get('formation'):
            qs = qs.filter(formations=form.cleaned_data['formation'])
        if form.cleaned_data.get('vehicule'):
            qs = qs.filter(vehicules=form.cleaned_data['vehicule'])
        if form.cleaned_data.get('zone'):
            qs = qs.filter(Q(zones=form.cleaned_data['zone']) | Q(mobilite_nationale=True))

    paginator = Paginator(qs, 15)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'candidats/list.html', {
        'candidats': page,
        'total': qs.count(),
        'filtre_form': form,
    })


@login_required
def candidat_detail(request, pk):
    candidat = get_object_or_404(Candidat, pk=pk)
    return render(request, 'candidats/detail.html', {'candidat': candidat})


@login_required
def candidat_create(request):
    if request.method == 'POST':
        form = CandidatForm(request.POST, request.FILES)
        if form.is_valid():
            candidat = form.save()
            messages.success(request, f'Candidat {candidat.get_full_name()} ajouté avec succès.')
            return redirect('candidats:detail', pk=candidat.pk)
    else:
        form = CandidatForm()
    return render(request, 'candidats/form.html', {'form': form, 'titre': 'Nouveau candidat'})


@login_required
def candidat_update(request, pk):
    candidat = get_object_or_404(Candidat, pk=pk)
    if request.method == 'POST':
        form = CandidatForm(request.POST, request.FILES, instance=candidat)
        if form.is_valid():
            form.save()
            messages.success(request, 'Candidat mis à jour.')
            return redirect('candidats:detail', pk=candidat.pk)
    else:
        form = CandidatForm(instance=candidat)
    return render(request, 'candidats/form.html', {'form': form, 'candidat': candidat, 'titre': 'Modifier le candidat'})


@login_required
def candidat_delete(request, pk):
    candidat = get_object_or_404(Candidat, pk=pk)
    if request.method == 'POST':
        nom = candidat.get_full_name()
        candidat.delete()
        messages.success(request, f'Candidat {nom} supprimé.')
        return redirect('candidats:list')
    return render(request, 'candidats/confirm_delete.html', {'candidat': candidat})


@login_required
def matching_demande(request, pk):
    """Affiche les candidats correspondant à une demande, triés par score."""
    demande = get_object_or_404(Demande, pk=pk)
    candidats = Candidat.objects.filter(statut__in=['DISPONIBLE', 'EN_RECHERCHE']).prefetch_related('formations', 'vehicules', 'zones')

    # Score chaque candidat
    resultats = []
    for c in candidats:
        score = c.score_matching(demande)
        if score > 0:
            resultats.append({'candidat': c, 'score': score})

    resultats.sort(key=lambda x: x['score'], reverse=True)

    return render(request, 'candidats/matching.html', {
        'demande': demande,
        'resultats': resultats,
        'total': len(resultats),
    })
