from django.core.mail import send_mail
from django.conf import settings



def send_verification_email(user, code, code_type='signup'):
    """Envoie un email avec le code de vérification"""

    if code_type == 'signup':
        subject = "Vérifiez votre email - SYR SHOP GAMES"
        message = f"""
Bonjour {user.username},

Bienvenue sur SYR SHOP GAMES ! 🎮

Votre code de vérification est : {code}

Ce code est valide pendant 10 minutes.

Si vous n'avez pas créé de compte, ignorez ce message.

Cordialement,
L'équipe SYR SHOP GAMES
        """
    else:  # login
        subject = "Code de sécurité - SYR SHOP GAMES"
        message = f"""
Bonjour {user.username},

Une tentative de connexion a été détectée sur votre compte.

Votre code de sécurité est : {code}

Ce code est valide pendant 10 minutes.

Si ce n'est pas vous, changez immédiatement votre mot de passe.

Cordialement,
L'équipe SYR SHOP GAMES
        """

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Erreur envoi email: {e}")
        return False