from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from django.utils import timezone
from django.views.decorators.http import require_http_methods

from Store_app.forms import DeliveryInfoForm, CommentForm
from Store_app.models import Product, Cart, Order, Command, Comment, CommentVote, Favorite, ProductView
from accounts_app.models import DeliveryInfo
from django.db.models import Q, Avg, Count, Max


def index(request):
    # Récupérer le filtre catégorie
    category = request.GET.get('category', 'all')

    # Récupérer le filtre plateforme
    platform = request.GET.get('platform', 'all')

    # Filtrer les produits
    products = Product.objects.all()

    # Filtrer par catégorie
    if category == 'console':
        products = products.filter(category='console')
    elif category == 'jeu':
        products = products.filter(category='jeu')

        # Si on est dans la catégorie jeu, filtrer par plateforme
        if platform != 'all':
            products = products.filter(platform=platform)

    context = {
        'products': products,
        'current_category': category,
        'current_platform': platform,
    }
    return render(request, 'Store/index.html', context)


from django.db.models import Avg


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    product_images = product.images.all().order_by('order')

    comments = product.comments.all()
    avg_rating = comments.aggregate(Avg('rating'))['rating__avg'] or 0

    # Calcule la distribution des notes
    rating_distribution = {}
    for rating in range(5, 0, -1):  # De 5 à 1 étoiles
        count = comments.filter(rating=rating).count()
        percentage = (count / len(comments)) * 100 if comments else 0
        rating_distribution[rating] = {
            'count': count,
            'percentage': round(percentage, 1)
        }

    # Variables pour les boutons d'action utilisateur
    user_has_comment = False
    can_comment = False
    verified_count = 0
    total_helpful = 0

    # Calculer le nombre d'avis vérifiés et votes utiles
    for comment in comments:
        if comment.is_verified_purchase():
            verified_count += 1
        total_helpful += comment.helpful_count

    if request.user.is_authenticated:
        # Vérifier si l'utilisateur a déjà commenté ce produit
        user_has_comment = Comment.objects.filter(
            product=product,
            user=request.user
        ).exists()

        # Vérifier si l'utilisateur peut commenter (a une commande livrée)
        if not user_has_comment:
            # Vérifier si l'utilisateur a une commande LIVRÉE pour ce produit
            delivered_commands = Command.objects.filter(
                user=request.user,
                status='delivered'
            )

            # Vérifier si une de ces commandes contient le produit
            for command in delivered_commands:
                if command.orders.filter(product=product).exists():
                    can_comment = True
                    break

    context = {
        'product': product,
        'product_images': product_images,
        'comments': comments,
        'avg_rating': round(avg_rating, 1),
        'total_comments': comments.count(),
        'rating_distribution': rating_distribution,
        'user_has_comment': user_has_comment,
        'can_comment': can_comment,
        'verified_count': verified_count,
        'total_helpful': total_helpful,
    }
    return render(request, 'store/detail.html', context)
@login_required
def carte(request):
    cart = request.user.cart
    orders = cart.orders.all()

    # Calculer le total
    total = 0
    for order in orders:
        total += order.product.price * order.quantity

    context = {
        'orders': orders,
        'total': total,
        'total_with_shipping': total + 2500
    }
    return render(request, 'store/cart.html', context)

def delete_cart(request):

    if cart:=request.user.cart :
        cart.delete()
    return redirect('index')

# Vue pour retirer un article du panier
@login_required
def remove_from_cart(request, order_id):
    # Récupérer l'order qui appartient à l'utilisateur
    order = get_object_or_404(Order, id=order_id, user=request.user)
    # Supprimer l'article
    order.delete()
    return redirect('cart')
@login_required
def update_quantity(request, order_id, action):
    # Récupérer l'order qui appartient à l'utilisateur
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if action == 'increase':
        # Vérifier le stock disponible
        if order.quantity < order.product.stock:
            order.quantity += 1
            order.save()
    elif action == 'decrease':
        if order.quantity > 1:
            order.quantity -= 1
            order.save()
        else:
            # Si quantité = 1, supprimer l'article
            order.delete()

    return redirect('cart')


@login_required
def checkout(request):
    cart = request.user.cart
    orders = cart.orders.all()

    # Vérifier si le panier est vide
    if not orders.exists():
        messages.warning(request, "Votre panier est vide !")
        return redirect('cart')

    # Vérifier le stock pour chaque produit
    for order in orders:
        if order.quantity > order.product.stock:
            messages.error(request, f"Stock insuffisant pour {order.product.name}")
            return redirect('cart')

    # Calculer le total
    total = 0
    for order in orders:
        total += order.product.price * order.quantity

    shipping_cost = 2500
    total_with_shipping = total + shipping_cost

    # Récupérer toutes les adresses de l'utilisateur
    addresses = DeliveryInfo.objects.filter(user=request.user).order_by('-is_default', '-created_at')

    # Récupérer l'adresse par défaut
    default_address = addresses.filter(is_default=True).first()

    # Si POST request, traiter la sélection d'adresse
    if request.method == 'POST':
        selected_address_id = request.POST.get('selected_address_id')

        if not selected_address_id:
            messages.error(request, "❌ Veuillez sélectionner une adresse de livraison.")
            return redirect('checkout')

        try:
            # Récupérer l'adresse sélectionnée
            selected_address = DeliveryInfo.objects.get(id=selected_address_id, user=request.user)

            # Créer la commande
            command = Command.objects.create(
                user=request.user,
                total_price=total,
                shipping_cost=shipping_cost,
                status='pending',
                delivery_info=selected_address
            )

            # Mettre à jour le stock et associer les orders à la commande
            for order in orders:
                # Réduire le stock
                order.product.stock -= order.quantity
                order.product.save()

                # Marquer la commande comme validée
                order.ordered = True
                order.ordered_date = timezone.now()
                order.save()

                # Ajouter l'order à la commande
                command.orders.add(order)

            # Vider le panier
            cart.orders.clear()

            messages.success(request, f"✅ Commande #{command.id} validée avec succès ! Merci pour votre achat.")
            return redirect('command_detail', command_id=command.id)

        except DeliveryInfo.DoesNotExist:
            messages.error(request, "❌ Adresse non trouvée.")
            return redirect('checkout')
        except Exception as e:
            messages.error(request, f"❌ Une erreur est survenue : {str(e)}")
            return redirect('checkout')

    context = {
        'orders': orders,
        'total': total,
        'shipping_cost': shipping_cost,
        'total_with_shipping': total_with_shipping,
        'addresses': addresses,
        'default_address': default_address,
    }
    return render(request, 'store/checkout.html', context)

@login_required
def command_detail(request, command_id):
    command = get_object_or_404(Command, id=command_id, user=request.user)
    orders = command.orders.all()

    context = {
        'command': command,
        'orders': orders,
    }
    return render(request, 'store/command_detail.html', context)


@login_required
def my_commands(request):
    commands = Command.objects.filter(user=request.user)

    context = {
        'commands': commands,
    }
    return render(request, 'store/my_commands.html', context)


def search(request):
    query = request.GET.get('q', '')

    if query:
        # Recherche dans le nom et la description des produits
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )
    else:
        products = Product.objects.all()

    context = {
        'products': products,
        'query': query,
        'current_category': 'all'
    }
    return render(request, 'store/search.html', context)


# ============ VUES POUR COMMENTAIRES ============
@login_required
def add_comment(request, slug):
    """Ajouter ou modifier un commentaire sur un produit"""

    product = get_object_or_404(Product, slug=slug)

    # Vérifier si l'utilisateur a déjà un commentaire pour ce produit
    existing_comment = Comment.objects.filter(
        product=product,
        user=request.user
    ).first()

    # Vérifier si l'utilisateur a une commande LIVRÉE pour ce produit
    # IMPORTANT : On doit vérifier les Command où le produit est présent
    delivered_commands = Command.objects.filter(
        user=request.user,
        status='delivered'
    )

    # Vérifier si une de ces commandes contient le produit
    has_delivered = False
    delivered_command = None

    for command in delivered_commands:
        # Vérifie si le produit est dans les orders de cette commande
        if command.orders.filter(product=product).exists():
            has_delivered = True
            delivered_command = command
            break

    if not has_delivered:
        messages.error(request, "❌ Vous ne pouvez pas noter ce produit car vous ne l'avez pas encore reçu.")
        return redirect('product', slug=slug)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=existing_comment)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.product = product
            comment.user = request.user
            comment.command = delivered_command  # Associe la commande

            # Sauvegarder
            comment.save()

            action = "modifié" if existing_comment else "créé"
            messages.success(request, f"✅ Votre commentaire a été {action} avec succès !")
            return redirect('product', slug=slug)
    else:
        form = CommentForm(instance=existing_comment)

    context = {
        'form': form,
        'product': product,
        'has_delivered': has_delivered,
        'command': delivered_command,
        'is_edit': existing_comment is not None,
        'existing_comment': existing_comment
    }

    return render(request, 'store/add_comment.html', context)


@login_required
def delete_comment(request, comment_id):
    """Supprimer un commentaire"""
    from Store_app.models import Comment

    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    product_slug = comment.product.slug
    comment.delete()
    messages.success(request, "🗑️ Commentaire supprimé avec succès !")
    return redirect('product', slug=product_slug)



@login_required
def mark_comment_helpful(request, comment_id):
    """Marquer un commentaire comme utile (une seule fois par utilisateur)"""

    comment = get_object_or_404(Comment, id=comment_id)

    # Vérifier si l'utilisateur a déjà voté pour ce commentaire
    vote_exists = CommentVote.objects.filter(
        comment=comment,
        user=request.user
    ).exists()

    if vote_exists:
        messages.warning(request, "⚠️ Vous avez déjà voté pour ce commentaire !")
    else:
        # Créer le vote
        CommentVote.objects.create(
            comment=comment,
            user=request.user
        )
        # Incrémenter le compteur
        comment.helpful_count += 1
        comment.save()
        messages.success(request, "👍 Merci pour votre vote !")

    return redirect('product', slug=comment.product.slug)


from django.http import JsonResponse

from django.http import JsonResponse


@login_required
def get_product_order(request, slug):
    """API pour récupérer l'ID et la quantité de la commande du produit"""
    product = get_object_or_404(Product, slug=slug)
    order = Order.objects.filter(user=request.user, product=product, ordered=False).first()

    if order:
        return JsonResponse({
            'order_id': order.id,
            'quantity': order.quantity  # ← Retourner la quantité
        })
    else:
        return JsonResponse({'error': 'Order not found'}, status=404)


@login_required
def update_quantity_api(request, order_id, action):
    """API pour mettre à jour la quantité via AJAX"""
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user, ordered=False)

        if action == 'increase':
            if order.quantity < order.product.stock:
                order.quantity += 1
                order.save()
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Stock insuffisant'
                }, status=400)
        elif action == 'decrease':
            if order.quantity > 1:
                order.quantity -= 1
                order.save()
            else:
                # Supprimer si quantité = 1 (on décrémente à 0)
                order.delete()
                return JsonResponse({
                    'success': True,
                    'removed': True,
                    'cart_count': request.user.cart.orders.count() if hasattr(request.user, 'cart') else 0
                })

        return JsonResponse({
            'success': True,
            'quantity': order.quantity,
            'order_id': order.id,
            'cart_count': request.user.cart.orders.count() if hasattr(request.user, 'cart') else 0
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


from django.http import JsonResponse


@login_required
def add_to_cart(request, slug):
    user = request.user
    product = get_object_or_404(Product, slug=slug)

    # Récupérer ou créer le panier
    cart, created = Cart.objects.get_or_create(user=user)

    # Vérifier si l'utilisateur a déjà une commande non validée pour ce produit
    order = Order.objects.filter(
        user=user,
        product=product,
        ordered=False
    ).first()

    if order:
        # Produit déjà dans le panier, augmenter la quantité
        if order.quantity < product.stock:  # Vérifier le stock
            order.quantity += 1
            order.save()
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': f'Stock insuffisant pour {product.name}'
                }, status=400)
            else:
                messages.error(request, f'❌ Stock insuffisant pour {product.name}')
                return redirect('product', slug=slug)
    else:
        # Produit pas encore dans le panier, créer une nouvelle commande
        order = Order.objects.create(
            user=user,
            product=product,
            quantity=1,
            ordered=False
        )

    # S'assurer que l'order est dans le cart
    if order not in cart.orders.all():
        cart.orders.add(order)

    # IMPORTANT: Vérifier l'en-tête AJAX
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if is_ajax:
        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'quantity': order.quantity,
            'cart_count': cart.orders.count(),
            'was_in_cart': order.quantity > 1  # Pour le debug
        })

    messages.success(request, f"✅ {product.name} a été ajouté au panier!")
    return redirect('product', slug=slug)


@login_required
def get_product_order(request, slug):
    """API pour récupérer l'ID et la quantité de la commande du produit"""
    try:
        product = get_object_or_404(Product, slug=slug)

        # Récupérer l'order non validé pour ce produit
        order = Order.objects.filter(
            user=request.user,
            product=product,
            ordered=False
        ).first()

        if order:
            return JsonResponse({
                'success': True,
                'order_id': order.id,
                'quantity': order.quantity,
                'in_cart': True
            })
        else:
            return JsonResponse({
                'success': True,
                'order_id': None,
                'quantity': 0,
                'in_cart': False
            })
    except Exception as e:
        print(f"Erreur dans get_product_order: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)




@login_required
@require_http_methods(["POST"])
def toggle_favorite(request, slug):
    """Ajoute ou retire un produit des favoris (AJAX)."""
    product = get_object_or_404(Product, slug=slug)
    user = request.user

    try:
        favorite = Favorite.objects.get(user=user, product=product)
        favorite.delete()
        is_favorite = False
        message = "Retiré des favoris"
    except Favorite.DoesNotExist:
        Favorite.objects.create(user=user, product=product)
        is_favorite = True
        message = "Ajouté aux favoris"

    return JsonResponse({
        'success': True,
        'is_favorite': is_favorite,
        'message': message,
        'favorites_count': user.favorites.count()
    })


@login_required
def is_product_favorite(request, slug):
    """Vérifie l'état d'un favori."""
    product = get_object_or_404(Product, slug=slug)
    is_favorite = Favorite.objects.filter(user=request.user, product=product).exists()

    return JsonResponse({
        'is_favorite': is_favorite,
        'favorites_count': request.user.favorites.count()
    })


@login_required
def favorites_list(request):
    """Affiche la page avec tous les favoris de l'utilisateur."""
    favorites = request.user.favorites.all().order_by('-created_at')
    products = [fav.product for fav in favorites]

    context = {
        'favorites': favorites,
        'products': products,
        'page_title': 'Mes favoris',
    }
    return render(request, 'Store/favorites.html', context)


@login_required
def remove_favorite(request, favorite_id):
    """Supprime un favori spécifique."""
    favorite = get_object_or_404(Favorite, id=favorite_id, user=request.user)
    favorite.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'Favori supprimé',
            'favorites_count': request.user.favorites.count()
        })

    return redirect('favorites_list')


def get_favorites_count(request):
    """Retourne le nombre de favoris de l'utilisateur."""
    if request.user.is_authenticated:
        count = request.user.favorites.count()
    else:
        count = 0

    return JsonResponse({'count': count})




def recently_viewed_products(request):
    """Affiche les produits récemment consultés"""
    recently_viewed = []

    if request.user.is_authenticated:
        # Pour utilisateurs connectés : basé sur l'utilisateur
        views = ProductView.objects.filter(
            user=request.user
        ).order_by('-viewed_at').select_related('product')
    else:
        # Pour utilisateurs anonymes : basé sur la session
        if request.session.session_key:
            views = ProductView.objects.filter(
                session_key=request.session.session_key
            ).order_by('-viewed_at').select_related('product')
        else:
            views = ProductView.objects.none()

    # Récupérer les produits uniques (dernière vue pour chaque produit)
    seen_products = set()
    for view in views:
        if view.product_id not in seen_products:
            recently_viewed.append({
                'product': view.product,
                'viewed_at': view.viewed_at,
                'view_count': ProductView.objects.filter(
                    user=request.user if request.user.is_authenticated else None,
                    session_key=request.session.session_key if not request.user.is_authenticated else None,
                    product=view.product
                ).count()
            })
            seen_products.add(view.product_id)

        # Limiter à 10 produits maximum
        if len(recently_viewed) >= 10:
            break

    # Pour les nouveaux utilisateurs/anonymes sans historique, montrer les produits populaires
    if not recently_viewed:
        recently_viewed = get_popular_products()[:10]

    return recently_viewed


def get_popular_products(limit=10):
    """Récupère les produits les plus populaires (les plus vus)"""
    from .models import Product, ProductView

    # Produits les plus vus dans les 30 derniers jours
    thirty_days_ago = timezone.now() - timedelta(days=30)

    popular_products = Product.objects.filter(
        views__viewed_at__gte=thirty_days_ago
    ).annotate(
        view_count=Count('views'),
        last_viewed=Max('views__viewed_at')
    ).order_by('-view_count', '-last_viewed')[:limit]

    return popular_products


# AJOUTEZ CETTE VUE À VOS URLS
def recent_products_page(request):
    """Page dédiée pour afficher tous les produits récemment consultés"""
    recently_viewed = recently_viewed_products(request)

    context = {
        'recently_viewed': recently_viewed,
        'page_title': 'Produits récemment consultés',
        'is_recent_page': True,
    }

    return render(request, 'store/recent_products.html', context)