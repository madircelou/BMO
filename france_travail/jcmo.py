"""
Service d'intégration avec l'API JCMO (Je Contrôle Mon Offre) de France Travail.
Vérifie la conformité légale des offres d'emploi avant soumission.
"""
import requests
from django.conf import settings
from france_travail.views import get_france_travail_token


def analyser_offre(intitule='', description='', type_contrat=''):
    """
    Analyse une offre d'emploi via l'API JCMO.
    Retourne (alertes, erreur)
    - alertes : liste de dicts {message, niveau, categorie}
    - erreur : string ou None
    """
    token = get_france_travail_token()
    if not token:
        return [], "API France Travail non configurée."

    payload = {}
    if intitule:
        payload['intitulePoste'] = intitule
    if description:
        payload['descriptionOffre'] = description
    if type_contrat:
        payload['typeContrat'] = type_contrat

    if not payload:
        return [], "Aucun texte à analyser."

    try:
        response = requests.post(
            getattr(settings, 'JCMO_API_URL', 'https://api.francetravail.io/partenaire/jcmo/v1/analyser'),
            headers={
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
            json=payload,
            timeout=15
        )

        print(f"[JCMO] Status: {response.status_code}, Body: {response.text[:300]}")

        if response.status_code == 200:
            data = response.json()
            alertes = []

            # Parse response - format beta API
            for item in data.get('alertes', data.get('alerts', data.get('resultats', []))):
                alertes.append({
                    'message': item.get('message', item.get('libelle', str(item))),
                    'niveau': item.get('niveau', item.get('severite', 'WARNING')),
                    'categorie': item.get('categorie', item.get('type', 'Conformité')),
                })

            # If the response is directly a list
            if isinstance(data, list):
                for item in data:
                    alertes.append({
                        'message': item.get('message', item.get('libelle', str(item))),
                        'niveau': item.get('niveau', 'WARNING'),
                        'categorie': item.get('categorie', 'Conformité'),
                    })

            return alertes, None

        elif response.status_code == 204:
            return [], None  # No alerts = compliant

        elif response.status_code == 401:
            return [], "Token expiré. Rechargez la page."

        else:
            return [], f"Erreur JCMO ({response.status_code})"

    except requests.Timeout:
        return [], "Délai d'attente dépassé pour l'API JCMO."
    except Exception as e:
        return [], f"Erreur de connexion JCMO: {str(e)}"
