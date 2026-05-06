from django.db import models
from django.conf import settings
from django.utils import timezone


class Vehicule(models.Model):
    nom = models.CharField(max_length=100, verbose_name='Nom')
    type = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Véhicule'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Formation(models.Model):
    nom = models.CharField(max_length=100, verbose_name='Nom')
    type = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Formation'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Societe(models.Model):
    nom = models.CharField(max_length=200, verbose_name='Nom')
    code = models.CharField(max_length=20, unique=True)
    adresse = models.TextField(blank=True)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Société'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class ZoneGeographique(models.Model):
    nom = models.CharField(max_length=100, verbose_name='Nom')
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Zone géographique'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Demande(models.Model):
    STATUT_CHOICES = [
        ('BROUILLON', 'Brouillon'),
        ('EN_ATTENTE', 'En attente'),
        ('VALIDEE', 'Validée'),
        ('REJETEE', 'Rejetée'),
    ]
    TYPE_CONTRAT_CHOICES = [
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('INTERIM', 'Intérim'),
    ]
    MOTIF_CHOICES = [
        ('ACCROISSEMENT', 'Accroissement d\'activité'),
        ('REMPLACEMENT', 'Remplacement'),
        ('CREATION_POSTE', 'Création de poste'),
        ('DEPART', 'Départ définitif'),
        ('AUTRE', 'Autre'),
    ]
    MANUTENTION_CHOICES = [
        ('NON', 'Non'),
        ('LEGERE', 'Légère'),
        ('LOURDE', 'Lourde'),
        ('HAYON', 'Avec hayon'),
    ]

    # Relations
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='demandes', verbose_name='Manager demandeur'
    )
    validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='validations', verbose_name='Validateur'
    )
    societe = models.ForeignKey(Societe, on_delete=models.PROTECT, verbose_name='Société')
    vehicules = models.ManyToManyField(Vehicule, blank=True, verbose_name='Types de véhicules')
    formations = models.ManyToManyField(Formation, blank=True, verbose_name='Formations requises')
    zone_geographique = models.ForeignKey(
        ZoneGeographique, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Zone géographique'
    )

    # Informations générales
    reference = models.CharField(max_length=20, unique=True, blank=True, verbose_name='Référence')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='BROUILLON', verbose_name='Statut')
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, verbose_name='Type de contrat')
    lieu_prise_service = models.CharField(max_length=200, verbose_name='Lieu de prise de service')
    date_demarrage = models.DateField(verbose_name='Date de démarrage souhaitée')
    date_fin = models.DateField(null=True, blank=True, verbose_name='Date de fin')

    # Caractéristiques du poste
    manutention = models.CharField(max_length=20, choices=MANUTENTION_CHOICES, default='NON', verbose_name='Manutention')
    detail_manutention = models.CharField(max_length=200, blank=True, verbose_name='Détail manutention')
    horaires_travail = models.CharField(max_length=200, blank=True, verbose_name='Horaires de travail')
    jours_travail = models.CharField(max_length=200, blank=True, verbose_name='Jours de travail')
    motif_recrutement = models.CharField(max_length=30, choices=MOTIF_CHOICES, verbose_name='Motif de recrutement')
    details_tournee = models.TextField(blank=True, verbose_name='Détails de la tournée')

    # Champs spécifiques CDD/Intérim
    duree_contrat = models.PositiveIntegerField(null=True, blank=True, verbose_name='Durée du contrat (jours)')
    motif_cdd = models.TextField(blank=True, verbose_name='Motif du CDD')
    agence_interim = models.CharField(max_length=200, blank=True, verbose_name='Agence d\'intérim')
    taux_horaire_interim = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name='Taux horaire intérim')

    # Champs spécifiques CDI
    salaire_propose = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Salaire proposé (€/mois)')
    periode_essai = models.PositiveIntegerField(null=True, blank=True, verbose_name='Période d\'essai (mois)')

    # Commentaires
    commentaire_manager = models.TextField(blank=True, verbose_name='Commentaire manager')
    commentaire_validation = models.TextField(blank=True, verbose_name='Commentaire de validation/rejet')

    # Dates système
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    date_modification = models.DateTimeField(auto_now=True, verbose_name='Dernière modification')
    date_soumission = models.DateTimeField(null=True, blank=True, verbose_name='Date de soumission')
    date_validation = models.DateTimeField(null=True, blank=True, verbose_name='Date de validation')

    class Meta:
        verbose_name = 'Demande de recrutement'
        verbose_name_plural = 'Demandes de recrutement'
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.reference} - {self.societe} ({self.get_statut_display()})"

    def save(self, *args, **kwargs):
        if not self.reference:
            year = timezone.now().year
            last = Demande.objects.filter(reference__startswith=f'BMO-{year}').count()
            self.reference = f'BMO-{year}-{last + 1:04d}'
        super().save(*args, **kwargs)

    def get_statut_badge_class(self):
        return {
            'BROUILLON': 'secondary',
            'EN_ATTENTE': 'warning',
            'VALIDEE': 'success',
            'REJETEE': 'danger',
        }.get(self.statut, 'secondary')

    @property
    def delai_traitement(self):
        if self.date_soumission and self.date_validation:
            return (self.date_validation - self.date_soumission).days
        return None

    def can_edit(self, user):
        if user.is_superuser or user.role == 'ADMIN':
            return True
        return self.manager == user and self.statut in ['BROUILLON', 'REJETEE']

    def can_submit(self, user):
        return self.can_edit(user) and self.statut in ['BROUILLON', 'REJETEE']

    def can_validate(self, user):
        return user.can_validate and self.statut == 'EN_ATTENTE'


class HistoriqueDemande(models.Model):
    ACTION_CHOICES = [
        ('CREATION', 'Création'),
        ('MODIFICATION', 'Modification'),
        ('SOUMISSION', 'Soumission'),
        ('VALIDATION', 'Validation'),
        ('REJET', 'Rejet'),
        ('ARCHIVAGE', 'Archivage'),
    ]

    demande = models.ForeignKey(Demande, on_delete=models.CASCADE, related_name='historique')
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    ancien_statut = models.CharField(max_length=20, blank=True)
    nouveau_statut = models.CharField(max_length=20, blank=True)
    commentaire = models.TextField(blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Historique demande'
        ordering = ['-date']

    def __str__(self):
        return f"{self.demande.reference} - {self.get_action_display()} ({self.date:%d/%m/%Y})"


class ChampDynamique(models.Model):
    TYPE_CHOICES = [('text', 'Texte'), ('number', 'Nombre'), ('date', 'Date'),
                    ('select', 'Liste déroulante'), ('checkbox', 'Case à cocher'), ('textarea', 'Zone de texte')]
    CONTRAT_CHOICES = [('CDI', 'CDI'), ('CDD', 'CDD'), ('INTERIM', 'Intérim'), ('ALL', 'Tous')]

    nom = models.CharField(max_length=100)
    label = models.CharField(max_length=200)
    type_champ = models.CharField(max_length=20, choices=TYPE_CHOICES)
    type_contrat = models.CharField(max_length=20, choices=CONTRAT_CHOICES, default='ALL')
    obligatoire = models.BooleanField(default=False)
    ordre = models.PositiveIntegerField(default=0)
    options = models.TextField(blank=True, help_text='Options séparées par des virgules pour les listes')
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Champ dynamique'
        ordering = ['ordre', 'nom']

    def __str__(self):
        return f"{self.label} ({self.get_type_contrat_display()})"

    def get_options_list(self):
        return [o.strip() for o in self.options.split(',') if o.strip()]


class ValeurChampDynamique(models.Model):
    demande = models.ForeignKey(Demande, on_delete=models.CASCADE, related_name='valeurs_dynamiques')
    champ = models.ForeignKey(ChampDynamique, on_delete=models.CASCADE)
    valeur = models.TextField()

    class Meta:
        unique_together = ['demande', 'champ']
