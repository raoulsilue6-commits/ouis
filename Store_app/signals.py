from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from .models import Command, Comment


@receiver(post_save, sender=Command)
def update_comment_verification_on_command(sender, instance, **kwargs):
    """
    Met à jour le statut de vérification des commentaires quand une commande change
    """
    if instance.status == 'delivered':
        # Pour chaque produit dans la commande
        for order in instance.orders.all():
            # Trouve les commentaires pour ce produit et cet utilisateur
            comments = Comment.objects.filter(
                product=order.product,
                user=instance.user
            )
            # Associe la commande aux commentaires
            for comment in comments:
                if not comment.command:
                    comment.command = instance
                    comment.save()


# Signal pour quand les orders sont ajoutés à une commande
@receiver(m2m_changed, sender=Command.orders.through)
def update_comment_verification_on_m2m(sender, instance, action, **kwargs):
    """
    Met à jour les commentaires quand des orders sont ajoutés à une commande
    """
    if action in ['post_add', 'post_remove'] and instance.status == 'delivered':
        # Récupérer tous les produits de la commande
        product_ids = instance.orders.values_list('product_id', flat=True)

        # Trouver les commentaires pour ces produits et cet utilisateur
        comments = Comment.objects.filter(
            product_id__in=product_ids,
            user=instance.user
        )

        # Associer la commande aux commentaires
        for comment in comments:
            if not comment.command:
                comment.command = instance
                comment.save()