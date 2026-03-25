import os
from django import forms
from .models import Patient, Dossier, Document
from accounts.models import CustomUser


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ('date_of_birth', 'blood_type', 'emergency_contact')
        labels = {
            'date_of_birth': 'Date de naissance',
            'blood_type': 'Groupe sanguin',
            'emergency_contact': 'Contact d\'urgence',
        }
        error_messages = {
            'date_of_birth': {
                'invalid': 'Veuillez entrer une date valide.',
            },
        }
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'blood_type': forms.Select(attrs={'class': 'form-input'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom et téléphone'}),
        }


class CreatePatientForm(forms.Form):
    """Formulaire médecin pour créer un patient (sans mot de passe)"""
    first_name = forms.CharField(
        max_length=30, label='Prénom',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Jean'}),
        error_messages={'required': 'Le prénom est obligatoire.'}
    )
    last_name = forms.CharField(
        max_length=30, label='Nom',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Dupont'}),
        error_messages={'required': 'Le nom est obligatoire.'}
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'jean@exemple.com'}),
        error_messages={
            'required': 'L\'email est obligatoire.',
            'invalid': 'Adresse email invalide.',
        }
    )
    phone = forms.CharField(
        max_length=20, required=False, label='Téléphone',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '06 12 34 56 78'})
    )
    date_of_birth = forms.DateField(
        required=False, label='Date de naissance',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
        error_messages={'invalid': 'Date invalide.'}
    )
    blood_type = forms.ChoiceField(
        required=False, label='Groupe sanguin',
        choices=[('', '— Sélectionner —')] + list(Patient.BLOOD_TYPE_CHOICES),
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    emergency_contact = forms.CharField(
        max_length=100, required=False, label='Contact d\'urgence',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom et téléphone'})
    )
    profile_photo = forms.ImageField(
        required=False, label='Photo de profil',
        widget=forms.ClearableFileInput(attrs={'class': 'form-input', 'accept': 'image/*'})
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Cette adresse email est déjà utilisée.')
        return email

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if photo and hasattr(photo, 'size'):
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError('La photo ne doit pas dépasser 5 Mo.')
        return photo


class DossierForm(forms.ModelForm):
    class Meta:
        model = Dossier
        fields = ('patient', 'notes')
        labels = {'patient': 'Patient', 'notes': 'Notes médicales'}
        error_messages = {
            'patient': {
                'required': 'Veuillez sélectionner un patient.',
                'invalid_choice': 'Patient invalide.',
            },
        }
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Notes médicales...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.select_related('user').all()
        self.fields['patient'].label_from_instance = lambda obj: f"{obj.user.get_full_name() or obj.user.username} ({obj.user.email})"


class DossierEditForm(forms.ModelForm):
    class Meta:
        model = Dossier
        fields = ('notes',)
        labels = {'notes': 'Notes médicales'}
        widgets = {
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Notes médicales...'}),
        }


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ('file', 'description')
        labels = {'file': 'Fichier', 'description': 'Description'}
        error_messages = {
            'file': {
                'required': 'Veuillez sélectionner un fichier.',
                'missing': 'Aucun fichier soumis.',
                'empty': 'Le fichier est vide.',
            },
        }
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Description du document'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-input'}),
        }

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            if f.size > 10 * 1024 * 1024:
                raise forms.ValidationError('Fichier trop volumineux (max 10 Mo).')
            allowed = ['.pdf', '.jpg', '.jpeg', '.png', '.gif', '.doc', '.docx', '.xls', '.xlsx', '.txt']
            ext = os.path.splitext(f.name)[1].lower()
            if ext not in allowed:
                raise forms.ValidationError(f'Type non autorisé ({ext}). Acceptés : {", ".join(allowed)}')
        return f