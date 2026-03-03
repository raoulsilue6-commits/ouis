
from django import template
from ..models import ProductView, Product

register = template.Library()


@register.simple_tag(takes_context=True)
def get_recent_products(context, limit=6):
    request = context['request']
    recent_products = []

    if request.user.is_authenticated:
        views = ProductView.objects.filter(
            user=request.user
        ).order_by('-viewed_at').select_related('product')[:20]
    elif request.session.session_key:
        views = ProductView.objects.filter(
            session_key=request.session.session_key
        ).order_by('-viewed_at').select_related('product')[:20]
    else:
        return []

    # Récupérer les produits uniques
    seen_products = set()
    for view in views:
        if view.product_id not in seen_products:
            recent_products.append(view.product)
            seen_products.add(view.product_id)

        if len(recent_products) >= limit:
            break

    return recent_products