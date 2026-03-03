from django import forms
from accounts_app.models import DeliveryInfo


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
            'address_line2': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Appartement, étage (optionnel)'}),
            'commune': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Commune ou quartier'}),
            'city': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ville'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Code postal (optionnel)'}),
            'delivery_notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Instructions spéciales pour la livraison'}),
        }


# REMPLACE ton CommentForm dans Store_app/forms.py par celui-ci

from django import forms
from Store_app.models import Comment

class CommentForm(forms.ModelForm):
    RATING_CHOICES = [
        (1, '1 ⭐ - Très mauvais'),
        (2, '2 ⭐ - Décevant'),
        (3, '3 ⭐ - Correct'),
        (4, '4 ⭐ - Bon'),
        (5, '5 ⭐ - Excellent'),
    ]

    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'rating-radio'}),
        label="Votre note",
        required=True
    )

    class Meta:
        model = Comment
        fields = ['title', 'rating', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre de votre avis (ex: "Super produit!")',
                'maxlength': '200',
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Décrivez votre expérience avec ce produit...',
                'rows': 6,
            }),
        }
        labels = {
            'title': '📝 Titre de votre avis',
            'content': '💬 Votre expérience détaillée',
            'rating': '⭐ Donnez une note',
        }