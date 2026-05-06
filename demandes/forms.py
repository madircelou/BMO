from django import forms
from django.utils import timezone
from .models import Demande, Vehicule, Formation, Societe, ZoneGeographique, ChampDynamique, ValeurChampDynamique


class DemandeForm(forms.ModelForm):
    date_demarrage = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Date de démarrage souhaitée'
    )
    date_fin = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Date de fin'
    )
    vehicules = forms.ModelMultipleChoiceField(
        queryset=Vehicule.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label='Types de véhicules'
    )
    formations = forms.ModelMultipleChoiceField(
        queryset=Formation.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label='Formations requises'
    )

    class Meta:
        model = Demande
        fields = [
            'societe', 'lieu_prise_service', 'type_contrat', 'date_demarrage', 'date_fin',
            'vehicules', 'formations', 'zone_geographique', 'manutention', 'detail_manutention',
            'horaires_travail', 'jours_travail', 'motif_recrutement', 'details_tournee',
            'commentaire_manager',
            # CDD/Intérim
            'duree_contrat', 'motif_cdd', 'agence_interim', 'taux_horaire_interim',
            # CDI
            'salaire_propose', 'periode_essai',
        ]
        widgets = {
            'societe': forms.Select(attrs={'class': 'form-select'}),
            'lieu_prise_service': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Paris 15e'}),
            'type_contrat': forms.RadioSelect(),
            'zone_geographique': forms.Select(attrs={'class': 'form-select'}),
            'manutention': forms.Select(attrs={'class': 'form-select'}),
            'detail_manutention': forms.TextInput(attrs={'class': 'form-control'}),
            'horaires_travail': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 06h00 - 14h00'}),
            'jours_travail': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Lundi - Vendredi'}),
            'motif_recrutement': forms.Select(attrs={'class': 'form-select'}),
            'details_tournee': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'commentaire_manager': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'duree_contrat': forms.NumberInput(attrs={'class': 'form-control'}),
            'motif_cdd': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'agence_interim': forms.TextInput(attrs={'class': 'form-control'}),
            'taux_horaire_interim': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'salaire_propose': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'periode_essai': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.type_contrat = kwargs.pop('type_contrat', None)
        super().__init__(*args, **kwargs)
        # Dynamic fields based on contract type
        if self.instance.pk:
            self.type_contrat = self.instance.type_contrat

    def clean(self):
        cleaned_data = super().clean()
        type_contrat = cleaned_data.get('type_contrat')
        date_demarrage = cleaned_data.get('date_demarrage')
        date_fin = cleaned_data.get('date_fin')

        if date_demarrage and date_demarrage < timezone.now().date():
            self.add_error('date_demarrage', 'La date de démarrage ne peut pas être dans le passé.')

        if type_contrat == 'CDD':
            if not date_fin:
                self.add_error('date_fin', 'La date de fin est obligatoire pour un CDD.')
            if date_demarrage and date_fin and date_fin <= date_demarrage:
                self.add_error('date_fin', 'La date de fin doit être postérieure à la date de démarrage.')

        return cleaned_data


class ValidationForm(forms.Form):
    action = forms.ChoiceField(choices=[('VALIDER', 'Valider'), ('REJETER', 'Rejeter')],
                               widget=forms.RadioSelect())
    commentaire = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        required=False,
        label='Commentaire (obligatoire en cas de rejet)'
    )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('action') == 'REJETER' and not cleaned_data.get('commentaire'):
            self.add_error('commentaire', 'Un commentaire est requis pour rejeter une demande.')
        return cleaned_data


class FiltreDemandeForm(forms.Form):
    statut = forms.ChoiceField(
        choices=[('', 'Tous les statuts')] + Demande.STATUT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    societe = forms.ModelChoiceField(
        queryset=Societe.objects.filter(actif=True),
        empty_label='Toutes les sociétés',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    type_contrat = forms.ChoiceField(
        choices=[('', 'Tous les contrats')] + Demande.TYPE_CONTRAT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date_debut = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    date_fin = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    recherche = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Référence, lieu...'})
    )
