from django import forms
from .models import Candidat
from demandes.models import Formation, Vehicule, ZoneGeographique


class CandidatForm(forms.ModelForm):
    class Meta:
        model = Candidat
        fields = [
            'prenom', 'nom', 'email', 'telephone', 'ville', 'code_postal',
            'experience', 'formations', 'vehicules', 'zones',
            'mobilite_nationale', 'pretention_salariale',
            'statut', 'date_disponibilite', 'cv', 'source', 'notes',
        ]
        widgets = {
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control'}),
            'experience': forms.Select(attrs={'class': 'form-select'}),
            'formations': forms.CheckboxSelectMultiple(),
            'vehicules': forms.CheckboxSelectMultiple(),
            'zones': forms.CheckboxSelectMultiple(),
            'mobilite_nationale': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'pretention_salariale': forms.NumberInput(attrs={'class': 'form-control', 'step': '100'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'date_disponibilite': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'cv': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx'}),
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class FiltreCandidatForm(forms.Form):
    recherche = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Nom, prénom, ville…'
    }))
    statut = forms.ChoiceField(required=False, choices=[('', 'Tous statuts')] + Candidat.STATUT_CHOICES,
                                widget=forms.Select(attrs={'class': 'form-select'}))
    formation = forms.ModelChoiceField(required=False, queryset=Formation.objects.all(),
                                       empty_label='Toutes formations',
                                       widget=forms.Select(attrs={'class': 'form-select'}))
    vehicule = forms.ModelChoiceField(required=False, queryset=Vehicule.objects.all(),
                                      empty_label='Tous véhicules',
                                      widget=forms.Select(attrs={'class': 'form-select'}))
    zone = forms.ModelChoiceField(required=False, queryset=ZoneGeographique.objects.all(),
                                  empty_label='Toutes zones',
                                  widget=forms.Select(attrs={'class': 'form-select'}))
