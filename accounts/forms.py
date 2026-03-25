from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from django.contrib.auth.forms import PasswordChangeForm


class PatientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30, required=True, label="Prénom",
        error_messages={'required': 'Le prénom est obligatoire.'}
    )
    last_name = forms.CharField(
        max_length=30, required=True, label="Nom",
        error_messages={'required': 'Le nom est obligatoire.'}
    )
    email = forms.EmailField(
        required=True, label="Email",
        error_messages={
            'required': 'L\'adresse email est obligatoire.',
            'invalid': 'Veuillez entrer une adresse email valide.',
        }
    )
    phone = forms.CharField(max_length=20, required=False, label="Téléphone")
    profile_photo = forms.ImageField(
        required=False,
        label="Photo de profil",
        error_messages={'invalid_image': 'Le fichier n\'est pas une image valide.'}
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'phone', 'profile_photo', 'password1', 'password2')
        error_messages = {
            'username': {
                'required': 'Le nom d\'utilisateur est obligatoire.',
                'unique': 'Ce nom d\'utilisateur est déjà pris.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].error_messages = {'required': 'Le mot de passe est obligatoire.'}
        self.fields['password2'].error_messages = {'required': 'Veuillez confirmer votre mot de passe.'}
        self.fields['password1'].label = 'Mot de passe'
        self.fields['password2'].label = 'Confirmer le mot de passe'
        self.fields['username'].label = 'Nom d\'utilisateur'
        self.fields['username'].help_text = ''
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-input'

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Cette adresse email est déjà utilisée.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and len(phone) < 8:
            raise forms.ValidationError('Numéro trop court.')
        return phone

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if photo:
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError('La photo ne doit pas dépasser 5 Mo.')
            if not photo.content_type.startswith('image/'):
                raise forms.ValidationError('Le fichier doit être une image.')
        return photo

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Les mots de passe ne correspondent pas.')
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'patient'
        if commit:
            user.save()
        return user


class ProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('profile_photo',)
        labels = {'profile_photo': 'Photo de profil'}
        widgets = {
            'profile_photo': forms.ClearableFileInput(attrs={'class': 'form-input', 'accept': 'image/*'}),
        }

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if photo and hasattr(photo, 'size'):
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError('La photo ne doit pas dépasser 5 Mo.')
        return photo
    
    
    

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label='Mot de passe actuel',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Mot de passe actuel'}),
        error_messages={'required': 'Veuillez entrer votre mot de passe actuel.'}
    )
    new_password1 = forms.CharField(
        label='Nouveau mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Nouveau mot de passe'}),
        error_messages={'required': 'Veuillez entrer un nouveau mot de passe.'}
    )
    new_password2 = forms.CharField(
        label='Confirmer le nouveau mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Confirmez le nouveau mot de passe'}),
        error_messages={'required': 'Veuillez confirmer le nouveau mot de passe.'}
    )
    