"""
Module d'intégration avec l'API France Travail (ex Pôle Emploi).
Recherche de candidats et offres d'emploi correspondant aux profils validés.
"""
import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from django.contrib import messages
from demandes.models import Demande

_ft_token_cache = {'token': None, 'expires_at': 0}

def extraire_stats_salaires(offres):
    """Extrait les statistiques salariales depuis les offres France Travail."""
    salaires = []
    for o in offres:
        sal = o.get('salaire', {})
        libelle = sal.get('libelle', '')
        # Try to extract numeric salary from libelle e.g. "Mensuel de 2000 à 2500 Euros"
        import re
        numbers = re.findall(r'\d+(?:[\s]\d+)*', libelle.replace(' ', ''))
        nums = [int(n.replace(' ', '')) for n in numbers if 1000 <= int(n.replace(' ', '')) <= 15000]
        salaires.extend(nums)
    if not salaires:
        return {}
    return {
        'min': min(salaires),
        'max': max(salaires),
        'moy': round(sum(salaires) / len(salaires)),
        'nb_avec_salaire': len(salaires),
        'total_offres': len(offres),
    }



def get_france_travail_token():
    """Get OAuth2 token from France Travail API."""
    import time
    now = time.time()
    if _ft_token_cache['token'] and _ft_token_cache['expires_at'] > now + 60:
        return _ft_token_cache['token']

    if not settings.FRANCE_TRAVAIL_CLIENT_ID:
        return None

    try:
        client_id = settings.FRANCE_TRAVAIL_CLIENT_ID.strip()
        client_secret = settings.FRANCE_TRAVAIL_CLIENT_SECRET.strip()
        response = requests.post(
            'https://entreprise.francetravail.fr/connexion/oauth2/access_token',
            data={
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret,
                'scope': 'api_offresdemploiv2 o2dsoffre',
            },
            params={'realm': '/partenaire'},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=15,
            verify=True
        )
        print(f"[FT Auth] Status: {response.status_code}, Body: {response.text[:200]}")
        if response.status_code == 200:
            data = response.json()
            _ft_token_cache['token'] = data.get('access_token')
            _ft_token_cache['expires_at'] = now + data.get('expires_in', 1500)
            return _ft_token_cache['token']
    except Exception as e:
        print(f"France Travail auth error: {e}")
    return None


def search_offres(keywords, location=None, contract_type=None, nb_results=20):
    """Search for job offers matching a demand profile."""
    token = get_france_travail_token()
    if not token:
        return [], "API France Travail non configurée. Renseignez CLIENT_ID et CLIENT_SECRET dans .env"

    # Map BMO contract types to France Travail codes
    contract_map = {'CDI': 'CDI', 'CDD': 'CDD', 'INTERIM': 'MIS'}

    params = {
        'motsCles': keywords,
        'nbResultats': nb_results,
        'sort': '1',  # By date
    }
    if location:
        params['lieuTravail.libelle'] = location
    if contract_type and contract_type in contract_map:
        params['typeContrat'] = contract_map[contract_type]

    try:
        api_url = 'https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search'
        # Simplify params - only use motsCles
        search_params = {'motsCles': params.get('motsCles', ''), 'nbResultats': 20}
        if params.get('typeContrat'):
            search_params['typeContrat'] = params['typeContrat']

        response = requests.get(
            api_url,
            headers={
                'Authorization': f'Bearer {token}',
                'Accept': 'application/json',
            },
            params=search_params,
            timeout=15
        )
        print(f"[FT Search] URL: {response.url}")
        print(f"[FT Search] Status: {response.status_code}, Body: {response.text[:300]}")
        if response.status_code in (200, 206):
            data = response.json()
            offres = data.get('resultats', [])
            return offres, None
        elif response.status_code == 204:
            # No results - retry without contract type filter
            if search_params.get('typeContrat'):
                search_params.pop('typeContrat')
                r2 = requests.get(api_url, headers={'Authorization': f'Bearer {token}', 'Accept': 'application/json'}, params=search_params, timeout=15)
                print(f"[FT Search Retry] Status: {r2.status_code}, Body: {r2.text[:200]}")
                if r2.status_code in (200, 206):
                    data = r2.json()
                    offres = data.get('resultats', [])
                    return offres, "Aucune offre trouvée pour ce type de contrat — résultats élargis tous contrats."
            return [], "Aucune offre trouvée pour ces critères. Essayez des mots-clés plus généraux (ex: 'conducteur poids lourd')."
        elif response.status_code == 401:
            return [], "Token expiré ou invalide. Vérifiez vos credentials France Travail."
        else:
            return [], f"Erreur API France Travail ({response.status_code}): {response.text[:200]}"
    except requests.Timeout:
        return [], "Délai d'attente dépassé pour l'API France Travail."
    except Exception as e:
        return [], f"Erreur lors de la connexion: {str(e)}"


@login_required
def offres_view(request, pk):
    """Search France Travail offers matching a validated demand."""
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user

    if not (user.is_superuser or user.role in ['ADMIN', 'DIRECTION', 'RH'] or demande.manager == user):
        messages.error(request, 'Accès non autorisé.')
        return redirect('demandes:detail', pk=pk)

    if demande.statut != 'VALIDEE':
        messages.warning(request, 'La recherche France Travail n\'est disponible que pour les demandes validées.')
        return redirect('demandes:detail', pk=pk)

    # Build search keywords from demand
    vehicules = ' '.join([v.nom for v in demande.vehicules.all()])
    formations = ' '.join([f.nom for f in demande.formations.all()])
    keywords = f"conducteur {vehicules} {formations}".strip()

    offres = []
    error = None
    stats_salaires = {}
    if request.method == 'POST' or request.GET.get('search'):
        keywords = request.POST.get('keywords', keywords) or request.GET.get('keywords', keywords)
        location = request.POST.get('location', '') or request.GET.get('location', '')
        offres, error = search_offres(
            keywords=keywords,
            location=location or demande.lieu_prise_service,
            contract_type=demande.type_contrat
        )
        stats_salaires = extraire_stats_salaires(offres)

    context = {
        'demande': demande,
        'offres': offres,
        'error': error,
        'keywords_default': keywords,
        'location_default': demande.lieu_prise_service,
        'total': len(offres),
        'api_configured': bool(settings.FRANCE_TRAVAIL_CLIENT_ID),
        'stats_salaires': stats_salaires,
    }
    return render(request, 'france_travail/offres.html', context)


@login_required
def offres_api(request):
    """AJAX endpoint for France Travail search."""
    keywords = request.GET.get('q', '')
    location = request.GET.get('l', '')
    contract_type = request.GET.get('c', '')

    if not keywords:
        return JsonResponse({'error': 'Mots-clés requis', 'offres': []})

    offres, error = search_offres(keywords, location, contract_type)

    # Format for JSON response
    formatted = []
    for o in offres:
        formatted.append({
            'id': o.get('id'),
            'titre': o.get('intitule', ''),
            'entreprise': o.get('entreprise', {}).get('nom', 'Non communiqué'),
            'lieu': o.get('lieuTravail', {}).get('libelle', ''),
            'type_contrat': o.get('typeContratLibelle', ''),
            'salaire': o.get('salaire', {}).get('libelle', 'Non communiqué'),
            'date_creation': o.get('dateCreation', ''),
            'url': f"https://candidat.pole-emploi.fr/offres/recherche/detail/{o.get('id')}",
            'description': o.get('description', '')[:300] + '...' if o.get('description') else '',
        })

    return JsonResponse({'offres': formatted, 'total': len(formatted), 'error': error})
