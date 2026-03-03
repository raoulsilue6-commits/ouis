# Store_app/middleware.py
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from .models import ProductView
import re


class ProductViewMiddleware(MiddlewareMixin):
    """Middleware pour tracker les vues de produits"""

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Vérifier si c'est une page de détail produit
        if 'slug' in view_kwargs and hasattr(view_func, '__name__') and view_func.__name__ == 'product_detail':
            try:
                from .models import Product
                product = Product.objects.get(slug=view_kwargs['slug'])

                # Vérifier si cette vue a déjà été enregistrée récemment (dans les 30 minutes)
                recent_view = ProductView.objects.filter(
                    product=product,
                    viewed_at__gte=timezone.now() - timezone.timedelta(minutes=30)
                )

                # Filtrer par utilisateur ou session
                if request.user.is_authenticated:
                    recent_view = recent_view.filter(user=request.user)
                else:
                    recent_view = recent_view.filter(session_key=request.session.session_key)

                if not recent_view.exists():
                    # Créer une nouvelle vue
                    ProductView.objects.create(
                        user=request.user if request.user.is_authenticated else None,
                        product=product,
                        session_key=request.session.session_key if not request.user.is_authenticated else None,
                        ip_address=self.get_client_ip(request)
                    )

            except Product.DoesNotExist:
                pass
            except Exception as e:
                # Log l'erreur mais ne pas casser l'application
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Erreur lors du tracking de vue: {e}")

        return None

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip