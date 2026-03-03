from django.core.management.base import BaseCommand
from Store_app.models import Comment, Command as CommandModel

class Command(BaseCommand):
    help = 'Lie les commentaires existants aux commandes livrées'

    def handle(self, *args, **options):
        comments = Comment.objects.filter(command__isnull=True)

        for comment in comments:
            # Cherche une commande livrée pour cet utilisateur et ce produit
            delivered_command = CommandModel.objects.filter(  # Utilisez CommandModel
                user=comment.user,
                status='delivered',
                orders__product=comment.product
            ).first()

            if delivered_command:
                comment.command = delivered_command
                comment.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Commentaire {comment.id} lié à commande {delivered_command.id}')
                )

        self.stdout.write(self.style.SUCCESS('✅ Tous les commentaires ont été traités'))