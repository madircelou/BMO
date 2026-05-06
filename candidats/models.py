from django.db import models
from demandes.models import Formation, Vehicule, ZoneGeographique


class Candidat(models.Model):
    STATUT_CHOICES = [
        ('DISPONIBLE', 'Disponible'),
        ('EN_POSTE', 'En poste'),
        ('EN_RECHERCHE', 'En recherche active'),
        ('ARCHIVE', 'Archivé'),
    ]
    EXPERIENCE_CHOICES = [
        ('0-1', 'Moins d\'1 an'),
        ('1-3', '1 à 3 ans'),
        ('3-5', '3 à 5 ans'),
        ('5-10', '5 à 10 ans'),
        ('10+', 'Plus de 10 ans'),
    ]

    # Infos personnelles
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    code_postal = models.CharField(max_length=10, blank=True)
    ville = models.CharField(max_length=100, blank=True)

    # Profil professionnel
    experience = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, blank=True)
    formations = models.ManyToManyField(Formation, blank=True, verbose_name='Formations / Permis')
    vehicules = models.ManyToManyField(Vehicule, blank=True, verbose_name='Types de véhicules')
    zones = models.ManyToManyField(ZoneGeographique, blank=True, verbose_name='Zones géographiques')
    mobilite_nationale = models.BooleanField(default=False, verbose_name='Mobilité nationale')
    pretention_salariale = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name='Prétention salariale (€/mois)')

    # Statut
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='DISPONIBLE')
    date_disponibilite = models.DateField(null=True, blank=True, verbose_name='Disponible à partir du')

    # CV et notes
    cv = models.FileField(upload_to='cvs/', null=True, blank=True, verbose_name='CV (PDF)')
    notes = models.TextField(blank=True, verbose_name='Notes internes')

    # Métadonnées
    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    source = models.CharField(max_length=100, blank=True, verbose_name='Source (candidature spontanée, Indeed…)')

    class Meta:
        verbose_name = 'Candidat'
        verbose_name_plural = 'Candidats'
        ordering = ['-date_ajout']

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_full_name(self):
        return f"{self.prenom} {self.nom}"

    def score_matching(self, demande):
        """Score de correspondance avec une demande (0-100)."""
        score = 0
        total = 0

        # Formations/permis (40 pts)
        if demande.formations.exists():
            total += 40
            candidat_formations = set(self.formations.values_list('id', flat=True))
            demande_formations = set(demande.formations.values_list('id', flat=True))
            if demande_formations:
                match = len(candidat_formations & demande_formations) / len(demande_formations)
                score += int(match * 40)

        # Véhicules (30 pts)
        if demande.vehicules.exists():
            total += 30
            candidat_vehicules = set(self.vehicules.values_list('id', flat=True))
            demande_vehicules = set(demande.vehicules.values_list('id', flat=True))
            if demande_vehicules:
                match = len(candidat_vehicules & demande_vehicules) / len(demande_vehicules)
                score += int(match * 30)

        # Zone géographique via lieu_prise_service (20 pts)
        total += 20
        if self.mobilite_nationale:
            score += 20
        elif demande.lieu_prise_service and self.ville:
            # Simple check: city name in lieu_prise_service
            lieu = demande.lieu_prise_service.lower()
            ville = self.ville.lower()
            if ville in lieu or lieu in ville:
                score += 20
            # Also check candidate zones against lieu
            elif self.zones.exists():
                for zone in self.zones.all():
                    if zone.nom.lower() in lieu:
                        score += 20
                        break

        # Disponibilité (10 pts)
        total += 10
        if self.statut in ('DISPONIBLE', 'EN_RECHERCHE'):
            score += 10

        return int((score / total * 100)) if total > 0 else 0
