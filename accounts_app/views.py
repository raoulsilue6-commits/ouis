from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .email import send_verification_email
from .models import DeliveryInfo, EmailVerificationCode
from .forms import DeliveryInfoForm, UserProfileForm
import re

User = get_user_model()


def signup(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        # Validation
        error = None

        if not username or not email or not password or not password2:
            error = "Tous les champs sont obligatoires."
        elif password != password2:
            error = "Les mots de passe ne correspondent pas."
        elif len(password) < 8:
            error = "Le mot de passe doit contenir au moins 8 caractères."
        elif User.objects.filter(username=username).exists():
            error = "Ce nom d'utilisateur est déjà utilisé."
        elif User.objects.filter(email=email).exists():
            error = "Cet email est déjà utilisé."

        if not error:
            # Créer l'utilisateur (non vérifié)
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            user.email_verified = False
            user.save()

            # Créer et envoyer le code de vérification
            verification = EmailVerificationCode.create_code(user, 'signup')

            if send_verification_email(user, verification.code, 'signup'):
                # Stocker l'ID utilisateur en session
                request.session['pending_user_id'] = user.id
                messages.success(request, f"✅ Un code de vérification a été envoyé à {email}")
                return redirect('verify_email')
            else:
                user.delete()
                error = "Erreur lors de l'envoi de l'email. Veuillez réessayer."

        if error:
            context = {'error': error}
            return render(request, 'accounts/signup.html', context)

    return render(request, 'accounts/signup.html')


def verify_email(request):
    """Page de vérification du code email"""
    user_id = request.session.get('pending_user_id')

    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous réinscrire.")
        return redirect('signup')

    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        # Vérifier le code
        verification = EmailVerificationCode.objects.filter(
            user=user,
            code=code,
            code_type='signup',
            verified=False
        ).first()

        if verification and verification.is_valid():
            # Code valide
            verification.verified = True
            verification.save()

            user.email_verified = True
            user.save()

            # Supprimer la session temporaire
            del request.session['pending_user_id']

            # Connecter l'utilisateur
            login(request, user)
            messages.success(request, f"✅ Email vérifié ! Bienvenue {user.username} !")
            return redirect('index')
        elif verification and not verification.is_valid():
            messages.error(request, "❌ Ce code a expiré. Un nouveau code a été envoyé.")
            # Renvoyer un nouveau code
            new_verification = EmailVerificationCode.create_code(user, 'signup')
            send_verification_email(user, new_verification.code, 'signup')
        else:
            messages.error(request, "❌ Code incorrect. Veuillez réessayer.")

    context = {'user': user}
    return render(request, 'accounts/verify_email.html', context)


def login_user(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)

        if user:
            # Vérifier si l'email est vérifié
            if not user.email_verified:
                messages.error(request, "❌ Veuillez d'abord vérifier votre email.")
                return redirect('login')

            # Envoyer un code de sécurité
            verification = EmailVerificationCode.create_code(user, 'login')

            if send_verification_email(user, verification.code, 'login'):
                request.session['login_user_id'] = user.id
                messages.success(request, f"🔐 Un code de sécurité a été envoyé à {user.email}")
                return redirect('verify_login')
            else:
                messages.error(request, "❌ Erreur lors de l'envoi du code. Réessayez.")
        else:
            messages.error(request, "❌ Identifiants incorrects.")

    return render(request, 'accounts/login.html')


def verify_login(request):
    """Vérification du code de sécurité à la connexion"""
    user_id = request.session.get('login_user_id')

    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous reconnecter.")
        return redirect('login')

    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        verification = EmailVerificationCode.objects.filter(
            user=user,
            code=code,
            code_type='login',
            verified=False
        ).first()

        if verification and verification.is_valid():
            verification.verified = True
            verification.save()

            del request.session['login_user_id']

            login(request, user)
            messages.success(request, f"✅ Connexion réussie ! Bienvenue {user.username}")
            return redirect('index')
        elif verification and not verification.is_valid():
            messages.error(request, "❌ Code expiré. Un nouveau code a été envoyé.")
            new_verification = EmailVerificationCode.create_code(user, 'login')
            send_verification_email(user, new_verification.code, 'login')
        else:
            messages.error(request, "❌ Code incorrect.")

    context = {'user': user}
    return render(request, 'accounts/verify_login.html', context)


def logout_user(request):
    logout(request)
    return redirect('index')


# NOUVELLES VUES POUR MON COMPTE
@login_required
def my_account(request):
    """Page Mon Compte avec toutes les infos utilisateur"""
    addresses = DeliveryInfo.objects.filter(user=request.user)
    colors = ['#6a11cb', '#2575fc', '#ff416c', '#00b09b', '#ffd200']
    user_color = colors[request.user.id % len(colors)] if request.user.id else '#6a11cb'

    context = {
        'addresses': addresses,
        'user_color': user_color
    }
    return render(request, 'accounts/my_account.html', context)


@login_required
def add_address(request):
    """Ajouter une nouvelle adresse (maximum 3 par utilisateur)"""
    # Vérifier le nombre d'adresses existantes
    address_count = DeliveryInfo.objects.filter(user=request.user).count()

    if address_count >= 3:
        messages.error(request, "❌ Vous ne pouvez pas ajouter plus de 3 adresses.")
        return redirect('my_account')

    if request.method == 'POST':
        form = DeliveryInfoForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, "✅ Adresse ajoutée avec succès !")
            return redirect('my_account')
    else:
        form = DeliveryInfoForm(initial={'full_name': request.user.username})

    context = {
        'form': form,
        'address_count': address_count,
        'max_addresses': 3,
        'can_add_address': address_count < 3
    }
    return render(request, 'accounts/add_address.html', context)


# Et ces vues existent bien
@login_required
def edit_address(request, address_id):
    """Modifier une adresse existante"""
    address = get_object_or_404(DeliveryInfo, id=address_id, user=request.user)

    if request.method == 'POST':
        form = DeliveryInfoForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Adresse modifiée avec succès !")
            return redirect('my_account')
    else:
        form = DeliveryInfoForm(instance=address)

    context = {'form': form, 'address': address}
    return render(request, 'accounts/edit_address.html', context)


@login_required
def delete_address(request, address_id):
    """Supprimer une adresse"""
    address = get_object_or_404(DeliveryInfo, id=address_id, user=request.user)
    address.delete()
    messages.success(request, "🗑️ Adresse supprimée avec succès !")
    return redirect('my_account')


@login_required
def set_default_address(request, address_id):
    """Définir une adresse comme adresse par défaut"""
    address = get_object_or_404(DeliveryInfo, id=address_id, user=request.user)

    # Retirer le défaut des autres adresses
    DeliveryInfo.objects.filter(user=request.user).update(is_default=False)

    # Définir celle-ci comme défaut
    address.is_default = True
    address.save()

    messages.success(request, "✅ Adresse définie par défaut !")
    return redirect('my_account')


@login_required
def edit_profile(request):
    """
    Vue pour modifier le profil utilisateur.
    Permet de changer :
    - Prénom
    - Nom
    - Email
    - Téléphone
    - Date de naissance
    - Photo de profil
    """
    user = request.user

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)

        if form.is_valid():
            # Sauvegarder le formulaire
            user = form.save(commit=False)

            # Vérifier si l'email a changé
            if form.cleaned_data.get('email') != request.user.email:
                # L'email a changé, marquer comme non vérifié
                user.email_verified = False
                messages.warning(
                    request,
                    '⚠️ Vous avez changé votre email. Veuillez vérifier votre nouvelle adresse email.'
                )

            user.save()
            messages.success(request, '✅ Votre profil a été mis à jour avec succès !')
            return redirect('my_account')
        else:
            # Afficher les erreurs du formulaire
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'❌ {field}: {error}')
    else:
        form = UserProfileForm(instance=user)

    context = {
        'form': form,
        'user': user,
        'page_title': 'Modifier mon profil'
    }

    return render(request, 'accounts/edit_profile.html', context)
    
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm


@login_required
def change_password(request):
    """Vue pour changer le mot de passe"""
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)

        if form.is_valid():
            user = form.save()
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request, user)
            messages.success(request, '✅ Votre mot de passe a été modifié avec succès !')
            return redirect('my_account')
        else:
            # Afficher les erreurs
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'❌ {error}')
    else:
        form = PasswordChangeForm(user=request.user)

    context = {
        'form': form,
        'page_title': 'Changer mon mot de passe'
    }
    return render(request, 'accounts/change_password.html', context)
