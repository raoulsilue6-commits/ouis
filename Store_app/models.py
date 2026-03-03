from django.db import models
from django.urls import reverse
from django.utils import timezone
from shop_projet.settings import AUTH_USER_MODEL


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('console', 'Console'),
        ('jeu', 'Jeu'),
    ]

    PLATFORM_CHOICES = [
        ('ps5', 'PlayStation 5'),
        ('ps4', 'PlayStation 4'),
        ('xbox_series', 'Xbox Series X/S'),
        ('xbox_one', 'Xbox One'),
        ('switch', 'Nintendo Switch'),
        ('pc', 'PC'),
        ('multi', 'Multi-plateformes'),
    ]

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120)
    price = models.FloatField(default=0.0)
    stock = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    picture = models.ImageField(upload_to="products", null=True, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='console')

    # NOUVEAU CHAMP
    platform = models.CharField(
        max_length=20,
        choices=PLATFORM_CHOICES,
        blank=True,
        null=True,
        verbose_name="Plateforme"
    )

    def __str__(self):
        return f"{self.name} , {self.price} cfa"

    def get_absolute_url(self):
        return reverse("product", kwargs={"slug": self.slug})
    def is_favorited_by(self, user):
        """Vérifie si l'utilisateur a favorisé ce produit"""
        if not user or not user.is_authenticated:
            return False
        return self.favorited_by.filter(user=user).exists()

# NOUVEAU MODÈLE POUR LES IMAGES MULTIPLES
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to="products/gallery/")
    alt_text = models.CharField(max_length=200, blank=True, null=True, verbose_name="Texte alternatif")
    order = models.IntegerField(default=0, verbose_name="Ordre d'affichage")

    class Meta:
        ordering = ['order']
        verbose_name = "Image du produit"
        verbose_name_plural = "Images du produit"

    def __str__(self):
        return f"Image {self.order} - {self.product.name}"


class Order(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    ordered = models.BooleanField(default=False)
    ordered_date = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.product.name} , {self.quantity}"


class Cart(models.Model):
    user = models.OneToOneField(AUTH_USER_MODEL, on_delete=models.CASCADE)
    orders = models.ManyToManyField(Order)

    def __str__(self):
        return self.user.username

    def delete(self, *args, **kwargs):
        for order in self.orders.all():
            order.ordered = True
            order.ordered_date = timezone.now()
            order.save()
        self.orders.clear()
        super().delete(*args, **kwargs)


class Command(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('shipped', 'Expédiée'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
    ]

    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='commands')
    orders = models.ManyToManyField(Order)
    total_price = models.FloatField(default=0.0)
    shipping_cost = models.FloatField(default=2500)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Relation avec DeliveryInfo de accounts_app
    delivery_info = models.ForeignKey(
        'accounts_app.DeliveryInfo',  # Référence à l'autre app
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Adresse de livraison"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"

    def __str__(self):
        return f"Commande #{self.id} - {self.user.username} - {self.total_price} FCFA"

    def get_total(self):
        return self.total_price + self.shipping_cost


class Comment(models.Model):
    RATING_CHOICES = [
        (1, '1 ⭐'),
        (2, '2 ⭐'),
        (3, '3 ⭐'),
        (4, '4 ⭐'),
        (5, '5 ⭐'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE)

    # Lien avec la commande ( pour vérification)
    command = models.ForeignKey(
        'Command',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Commande associée",
        related_name='comments'
    )

    # Contenu du commentaire
    title = models.CharField(max_length=200, verbose_name="Titre")
    content = models.TextField(verbose_name="Commentaire")
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name="Note", default=5)

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    helpful_count = models.IntegerField(default=0, verbose_name="Votes utiles")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Commentaire"
        verbose_name_plural = "Commentaires"
        # UN commentaire par utilisateur par produit
        unique_together = ['product', 'user']

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.rating}⭐)"

    # Vérifie si c'est un achat vérifié
    def is_verified_purchase(self):
        """Retourne True si l'utilisateur a reçu ce produit via une commande livrée"""
        # Vérifie si ce commentaire est lié à une commande livrée
        if self.command and self.command.status == 'delivered':
            # Vérifie que le produit est bien dans la commande
            return self.command.orders.filter(product=self.product).exists()

        # Sinon, vérifie s'il existe une commande livrée pour cet utilisateur et ce produit
        return Command.objects.filter(
            user=self.user,
            status='delivered',
            orders__product=self.product
        ).exists()

class CommentVote(models.Model):
    """Model pour tracker qui a voté pour quel commentaire"""
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['comment', 'user']  # Un vote par user par commentaire
        verbose_name = "Vote de commentaire"
        verbose_name_plural = "Votes de commentaires"

    def __str__(self):
        return f"{self.user.username} voted for {self.comment.id}"

# ✅ NOUVEAU MODÈLE POUR LES FAVORIS
class Favorite(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'product']
        ordering = ['-created_at']
        verbose_name = "Favori"
        verbose_name_plural = "Favoris"

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class ProductView(models.Model):
    """Modèle pour suivre les consultations de produits"""
    user = models.ForeignKey(
        AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,  # Permet les vues anonymes
        related_name='product_views'
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='views')
    session_key = models.CharField(max_length=40, blank=True, null=True)  # Pour utilisateurs non connectés
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-viewed_at']
        verbose_name = "Vue de produit"
        verbose_name_plural = "Vues de produits"
        indexes = [
            models.Index(fields=['user', '-viewed_at']),
            models.Index(fields=['session_key', '-viewed_at']),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.user or 'Anonyme'} - {self.viewed_at}"




class StockEntry(models.Model):
    """Historique des entrées de stock"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_entries',
        verbose_name="Produit"
    )
    quantity_added = models.IntegerField(verbose_name="Quantité ajoutée")
    note = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Note / Fournisseur"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'entrée")
    added_by = models.ForeignKey(
        AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Ajouté par"
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Entrée de stock"
        verbose_name_plural = "Entrées de stock"

    def __str__(self):
        return f"{self.product.name} — +{self.quantity_added} unités — {self.created_at.strftime('%d/%m/%Y %H:%M')}"
