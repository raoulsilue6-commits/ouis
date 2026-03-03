from django import forms
from .models import DeliveryInfo, Shopper


class DeliveryInfoForm(forms.ModelForm):
    class Meta:
        model = DeliveryInfo
        fields = ['full_name', 'phone_number', 'email', 'address_line1', 'address_line2',
                  'commune', 'city', 'postal_code', 'delivery_notes', 'is_default']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom complet'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+225 XX XX XX XX XX'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'email@exemple.com'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Rue, numéro, etc.'}),
            'address_line2': forms.TextInput(
                attrs={'class': 'form-input', 'placeholder': 'Appartement, étage (optionnel)'}),
            'commune': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Commune ou quartier'}),
            'city': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ville'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Code postal (optionnel)'}),
            'delivery_notes': forms.Textarea(
                attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Instructions spéciales'}),
        }


# NOUVEAU : Formulaire pour modifier le profil utilisateur
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = Shopper
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'birth_date', 'profile_picture']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Téléphone'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_picture'].widget.attrs.update({'class': 'form-input-file'})