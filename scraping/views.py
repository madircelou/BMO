"""
Module de scraping pour la veille du marché de l'emploi.
Récupère des annonces similaires depuis Indeed/HelloWork pour benchmark.
"""
import re
import time
import requests
from bs4 import BeautifulSoup
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from demandes.models import Demande


HEADERS = {
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                   'AppleWebKit/537.36 (KHTML, like Gecko) '
                   'Chrome/120.0.0.0 Safari/537.36'),
    'Accept-Language': 'fr-FR,fr;q=0.9',
}


def scrape_hellowork(query, location='France', nb_results=10):
    """Scrape HelloWork for job listings."""
    results = []
    try:
        query_encoded = query.replace(' ', '+')
        location_encoded = location.replace(' ', '+')
        url = f'https://www.hellowork.com/fr-fr/emploi/recherche.html?k={query_encoded}&l={location_encoded}'

        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return results

        soup = BeautifulSoup(response.content, 'lxml')
        job_cards = soup.find_all('article', {'data-testid': 'job-card'}, limit=nb_results)

        for card in job_cards:
            try:
                title_el = card.find('h2') or card.find(['h3', 'a'])
                company_el = card.find(attrs={'data-testid': 'company-name'})
                location_el = card.find(attrs={'data-testid': 'job-location'})
                salary_el = card.find(attrs={'data-testid': 'job-salary'})
                contract_el = card.find(attrs={'data-testid': 'contract-type'})
                link_el = card.find('a', href=True)

                if title_el:
                    results.append({
                        'source': 'HelloWork',
                        'titre': title_el.get_text(strip=True),
                        'entreprise': company_el.get_text(strip=True) if company_el else 'N/A',
                        'lieu': location_el.get_text(strip=True) if location_el else 'N/A',
                        'salaire': salary_el.get_text(strip=True) if salary_el else 'Non communiqué',
                        'type_contrat': contract_el.get_text(strip=True) if contract_el else 'N/A',
                        'url': ('https://www.hellowork.com' + link_el['href']) if link_el else '#',
                    })
            except Exception:
                continue
    except Exception as e:
        print(f"Erreur scraping HelloWork: {e}")
    return results


def scrape_indeed(query, location='France', nb_results=10):
    """Scrape Indeed France for job listings."""
    results = []
    try:
        query_encoded = query.replace(' ', '+')
        location_encoded = location.replace(' ', '+')
        url = f'https://fr.indeed.com/jobs?q={query_encoded}&l={location_encoded}'

        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return results

        soup = BeautifulSoup(response.content, 'lxml')
        job_cards = soup.find_all('div', class_=re.compile(r'job_seen_beacon|jobsearch-ResultsList'), limit=nb_results)

        for card in job_cards[:nb_results]:
            try:
                title_el = card.find('h2', class_=re.compile(r'jobTitle'))
                company_el = card.find('span', class_=re.compile(r'companyName'))
                location_el = card.find('div', class_=re.compile(r'companyLocation'))
                salary_el = card.find('div', class_=re.compile(r'salary|metadata'))
                link_el = card.find('a', href=True)

                if title_el:
                    results.append({
                        'source': 'Indeed',
                        'titre': title_el.get_text(strip=True),
                        'entreprise': company_el.get_text(strip=True) if company_el else 'N/A',
                        'lieu': location_el.get_text(strip=True) if location_el else 'N/A',
                        'salaire': salary_el.get_text(strip=True) if salary_el else 'Non communiqué',
                        'type_contrat': 'N/A',
                        'url': ('https://fr.indeed.com' + link_el['href']) if link_el else '#',
                    })
            except Exception:
                continue
    except Exception as e:
        print(f"Erreur scraping Indeed: {e}")
    return results


@login_required
def benchmark_view(request, pk):
    """Benchmark page for a specific demand."""
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not (user.is_superuser or user.role in ['ADMIN', 'DIRECTION', 'RH'] or demande.manager == user):
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(request, 'Accès non autorisé.')
        return redirect('demandes:detail', pk=pk)

    # Build search query from demand
    vehicules = ' '.join([v.nom for v in demande.vehicules.all()])
    query = f"conducteur {vehicules} {demande.get_type_contrat_display()}".strip()

    context = {
        'demande': demande,
        'query_default': query,
        'location_default': demande.lieu_prise_service or 'France',
    }
    return render(request, 'scraping/benchmark.html', context)


@login_required
def scrape_api(request):
    """API endpoint for live scraping (AJAX)."""
    query = request.GET.get('q', 'conducteur chauffeur')
    location = request.GET.get('l', 'France')
    source = request.GET.get('source', 'all')

    results = []
    if source in ('all', 'hellowork'):
        results.extend(scrape_hellowork(query, location, nb_results=8))
    if source in ('all', 'indeed'):
        time.sleep(1)
        results.extend(scrape_indeed(query, location, nb_results=8))

    # Extract salary info for benchmark
    salaires = []
    for r in results:
        salary_text = r.get('salaire', '')
        # Try to extract numeric value
        numbers = re.findall(r'\d[\d\s]*(?:,\d+)?', salary_text.replace(' ', ''))
        if numbers:
            try:
                val = float(numbers[0].replace(',', '.'))
                if 1000 < val < 10000:  # Monthly salary range
                    salaires.append(val)
                elif 8 < val < 100:  # Hourly rate range
                    salaires.append(val * 151.67)  # Convert to monthly
            except ValueError:
                pass

    stats = {}
    if salaires:
        stats = {
            'min': round(min(salaires), 2),
            'max': round(max(salaires), 2),
            'moyenne': round(sum(salaires) / len(salaires), 2),
            'nb_avec_salaire': len(salaires),
        }

    return JsonResponse({
        'results': results,
        'total': len(results),
        'stats_salaires': stats,
    })
