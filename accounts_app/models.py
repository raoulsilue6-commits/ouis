import random
import string

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError


class Shopper(AbstractUser):
    email_verified = models.BooleanField(default=False)
    # NOUVEAU : Photo de profil
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True,
        verbose_name="Photo de profil",
        default='profile_pictures/default.png'  # Vous pouvez créer une image par défaut
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name="Numéro de téléphone")
    birth_date = models.DateField(null=True, blank=True, verbose_name="Date de naissance")

    def __str__(self):
        return self.username

    def get_initials(self):
        """Retourne les initiales pour l'avatar par défaut"""
        if self.first_name and self.last_name:
            return f"{self.first_name[0]}{self.last_name[0]}".upper()
        elif self.username:
            return self.username[0].upper()
        return "?"


# AJOUTER LE MODÈLE DELIVERYINFO ICI
class DeliveryInfo(models.Model):
    user = models.ForeignKey('accounts_app.Shopper', on_delete=models.CASCADE, related_name='delivery_addresses')

    # Informations personnelles
    full_name = models.CharField(max_length=200, verbose_name="Nom complet")
    phone_number = models.CharField(max_length=20, verbose_name="Numéro de téléphone")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")

    # Adresse
    address_line1 = models.CharField(max_length=255, verbose_name="Adresse ligne 1")
    address_line2 = models.CharField(max_length=255, blank=True, null=True, verbose_name="Adresse ligne 2 (optionnel)")
    city = models.CharField(max_length=100, verbose_name="Ville")
    commune = models.CharField(max_length=100, blank=True, null=True, verbose_name="Commune/Quartier")
    postal_code = models.CharField(max_length=10, blank=True, null=True, verbose_name="Code postal")
    country = models.CharField(max_length=100, default="Côte d'Ivoire", verbose_name="Pays")

    # Notes additionnelles
    delivery_notes = models.TextField(blank=True, null=True, verbose_name="Instructions de livraison")

    # Adresse par défaut
    is_default = models.BooleanField(default=False, verbose_name="Adresse par défaut")

    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Adresse de livraison"
        verbose_name_plural = "Adresses de livraison"
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.city}, {self.address_line1}"

    def clean(self):
        """Validation au niveau du modèle"""
        # Vérifier le nombre maximum d'adresses seulement si l'utilisateur est défini
        if self.user_id:  # Vérifier que user_id existe
            address_count = DeliveryInfo.objects.filter(user=self.user).exclude(id=self.id).count()
            if address_count >= 3:
                raise ValidationError("L'utilisateur ne peut pas avoir plus de 3 adresses.")

    def save(self, *args, **kwargs):
        # Vérifier la limite d'adresses avant de sauvegarder
        self.full_clean()

        # Si cette adresse est marquée par défaut, retirer le défaut des autres
        if self.is_default:
            DeliveryInfo.objects.filter(user=self.user, is_default=True).exclude(id=self.id).update(is_default=False)
        super().save(*args, **kwargs)


class EmailVerificationCode(models.Model):
    user = models.ForeignKey(Shopper, on_delete=models.CASCADE, related_name='verification_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)

    CODE_TYPE_CHOICES = [
        ('signup', 'Inscription'),
        ('login', 'Connexion'),
    ]
    code_type = models.CharField(max_length=10, choices=CODE_TYPE_CHOICES, default='signup')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.code} - {self.code_type}"

    @staticmethod
    def generate_code():
        """Génère un code à 6 chiffres"""
        return ''.join(random.choices(string.digits, k=6))

    def is_valid(self):
        """Vérifie si le code est encore valide (10 minutes)"""
        from django.conf import settings
        timeout = getattr(settings, 'VERIFICATION_CODE_TIMEOUT', 10)
        return (timezone.now() - self.created_at).seconds < (timeout * 60)

    @classmethod
    def create_code(cls, user, code_type='signup'):
        """Crée un nouveau code de vérification"""
        # Invalider les anciens codes non vérifiés
        cls.objects.filter(user=user, code_type=code_type, verified=False).delete()

        # Créer un nouveau code
        code = cls.generate_code()
        return cls.objects.create(user=user, code=code, code_type=code_type)