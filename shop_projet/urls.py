from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from shop_projet import settings

from Store_app.views import index, product_detail, add_to_cart, carte, delete_cart, remove_from_cart, update_quantity, \
    checkout, command_detail, my_commands, search, delete_comment, add_comment, mark_comment_helpful, get_product_order, \
    update_quantity_api, toggle_favorite, is_product_favorite, favorites_list, remove_favorite, get_favorites_count, \
    recent_products_page
from accounts_app.views import signup, logout_user, login_user, my_account, add_address, edit_address, delete_address, \
    set_default_address, verify_email, verify_login, edit_profile, change_password

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index,name='index'),
    path('product/<str:slug>/',product_detail, name='product'),
    path('signup/', signup, name='signup'),
    path('logout/',logout_user,name='logout'),
    path('loginUser/',login_user,name='login'),
    path('product/<str:slug>/add_to_cart',add_to_cart, name='add_to_cart'),
    path('cart/',carte,name='cart'),
    path('cart/delete/',delete_cart,name='delete_cart'),
    path('cart/remove/<int:order_id>/',remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:order_id>/<str:action>/', update_quantity, name='update_quantity'),
    path('checkout/', checkout, name='checkout'),
    path('command/<int:command_id>/', command_detail, name='command_detail'),
    path('my-commands/', my_commands, name='my_commands'),
                  # URLs pour la gestion des adresses
    path('my-account/', my_account, name='my_account'),
    path('add-address/', add_address, name='add_address'),
    path('edit-address/<int:address_id>/', edit_address, name='edit_address'),
    path('delete-address/<int:address_id>/', delete_address, name='delete_address'),
    path('set-default-address/<int:address_id>/', set_default_address, name='set_default_address'),
    path('edit-profile/', edit_profile, name='edit_profile'),

    path('search/', search, name='search'),

    path('product/<slug:slug>/comment/add/', add_comment, name='add_comment'),
    path('comment/<int:comment_id>/delete/', delete_comment, name='delete_comment'),
    path('comment/<int:comment_id>/helpful/', mark_comment_helpful, name='mark_helpful'),

    path('verify-email/', verify_email, name='verify_email'),
    path('verify-login/', verify_login, name='verify_login'),
    path('get-order/<slug:slug>/', get_product_order, name='get_product_order'),
    path('update-quantity-api/<int:order_id>/<str:action>/', update_quantity_api,name='update_quantity_api'),
    path('change-password/', change_password, name='change_password'),

    path('product/<str:slug>/toggle-favorite/', toggle_favorite, name='toggle_favorite'),
    path('product/<str:slug>/is-favorite/', is_product_favorite, name='is_product_favorite'),
    path('favorites/', favorites_list, name='favorites_list'),
    path('favorite/remove/<int:favorite_id>/', remove_favorite, name='remove_favorite'),
    path('api/favorites-count/', get_favorites_count, name='favorites_count'),

    path('recent-products/', recent_products_page, name='recent_products'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
