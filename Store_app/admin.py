from django.contrib import admin
from django.utils.html import format_html
from accounts_app.models import DeliveryInfo, EmailVerificationCode
from .models import Product, Order, Cart, Command, ProductImage, Comment, CommentVote, Favorite, ProductView, StockEntry


# ─────────────────────────────────────────────
# INLINE
# ─────────────────────────────────────────────

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2
    fields = ['image_preview', 'image', 'alt_text', 'order']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:60px; border-radius:4px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Aperçu"


# ─────────────────────────────────────────────
# PRODUCT
# ─────────────────────────────────────────────
# ─────────────────────────────────────────────
# PRODUCT
# ─────────────────────────────────────────────

class StockEntryInline(admin.TabularInline):   # ← ICI (avant ProductAdmin)
    model = StockEntry
    extra = 1
    fields = ['quantity_added', 'note', 'created_at', 'added_by']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    verbose_name = "Entrée de stock"
    verbose_name_plural = "📦 Historique des entrées de stock"

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['image_thumb', 'name', 'category', 'platform', 'price_display', 'stock_display']
    list_filter = ['category', 'platform']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline,StockEntryInline]
    list_per_page = 20
    ordering = ['name']

    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'slug', 'category', 'platform', 'description')
        }),
        ('Prix & Stock', {
            'fields': ('price', 'stock'),
            'classes': ('collapse',),
        }),
        ('Image principale', {
            'fields': ('picture',),
            'classes': ('collapse',),
        }),
    )

    def image_thumb(self, obj):
        if obj.picture:
            return format_html('<img src="{}" style="height:45px; border-radius:6px;" />', obj.picture.url)
        return "—"
    image_thumb.short_description = "Photo"

    def price_display(self, obj):
        return format_html('<strong>{} FCFA</strong>', int(obj.price))
    price_display.short_description = "Prix"
    price_display.admin_order_field = 'price'

    def stock_display(self, obj):
        color = '#4caf50' if obj.stock > 5 else ('#ffc107' if obj.stock > 0 else '#f44336')
        return format_html(
            '<span style="background:{}; color:white; padding:3px 8px; border-radius:12px; font-size:12px;">{}</span>',
            color, obj.stock
        )
    stock_display.short_description = "Stock"
    stock_display.admin_order_field = 'stock'
    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in instances:
            if isinstance(obj, StockEntry):
                if not obj.added_by:
                    obj.added_by = request.user  # auto-rempli avec l'admin connecté
                obj.save()
                # ✅ Met à jour le stock du produit
                obj.product.stock += obj.quantity_added
                obj.product.save()
            else:
                obj.save()
        formset.save_m2m()
    def has_add_permission(self, request):
        return request.user.is_superuser  # ✅ Seul le superuser peut ajouter

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser  # ✅ Seul le superuser peut modifier

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser  # ✅ Seul le superuser peut supprimer

# ─────────────────────────────────────────────
# PRODUCT IMAGE
# ─────────────────────────────────────────────

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['image_preview', 'product', 'order', 'alt_text']
    list_filter = ['product']
    list_editable = ['order']
    search_fields = ['product__name']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:50px; border-radius:4px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Aperçu"


# ─────────────────────────────────────────────
# ORDER
# ─────────────────────────────────────────────

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'quantity', 'status_badge', 'ordered_date']
    list_filter = ['ordered']
    search_fields = ['user__username', 'product__name']

    def status_badge(self, obj):
        if obj.ordered:
            return format_html(
                '<span style="background:#4caf50; color:white; padding:3px 8px; border-radius:12px; font-size:12px;">✓ Commandé</span>'
            )
        return format_html(
            '<span style="background:#ffc107; color:white; padding:3px 8px; border-radius:12px; font-size:12px;">En panier</span>'
        )
    status_badge.short_description = "Statut"


# ─────────────────────────────────────────────
# CART
# ─────────────────────────────────────────────

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_orders_count', 'total_display']
    search_fields = ['user__username']

    def get_orders_count(self, obj):
        count = obj.orders.count()
        return format_html('<strong>{}</strong> article(s)', count)
    get_orders_count.short_description = "Articles"

    def total_display(self, obj):
        total = sum(o.product.price * o.quantity for o in obj.orders.all())
        return f"{int(total)} FCFA"
    total_display.short_description = "Total estimé"


# ─────────────────────────────────────────────
# DELIVERY INFO
# ─────────────────────────────────────────────

@admin.register(DeliveryInfo)
class DeliveryInfoAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'phone_number', 'city', 'is_default', 'created_at']
    list_filter = ['is_default', 'city', 'country']
    search_fields = ['full_name', 'user__username', 'phone_number', 'address_line1']
    list_editable = ['is_default']

    fieldsets = (
        ('Utilisateur', {
            'fields': ('user', 'is_default')
        }),
        ('Informations personnelles', {
            'fields': ('full_name', 'phone_number', 'email')
        }),
        ('Adresse', {
            'fields': ('address_line1', 'address_line2', 'commune', 'city', 'postal_code', 'country')
        }),
        ('Instructions', {
            'fields': ('delivery_notes',),
            'classes': ('collapse',)
        }),
    )


# ─────────────────────────────────────────────
# COMMAND
# ─────────────────────────────────────────────

@admin.register(Command)
class CommandAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'colored_status', 'get_delivery_city', 'total_display', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'id', 'delivery_info__full_name']
    readonly_fields = ['created_at', 'updated_at', 'get_delivery_details']

    fieldsets = (
        ('Informations de la commande', {
            'fields': ('user', 'status', 'delivery_info')
        }),
        ('Prix', {
            'fields': ('total_price', 'shipping_cost')
        }),
        ('Détails de livraison', {
            'fields': ('get_delivery_details',),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def colored_status(self, obj):
        colors = {
            'pending': '#ffc107',
            'confirmed': '#2196f3',
            'shipped': '#9c27b0',
            'delivered': '#4caf50',
            'cancelled': '#f44336',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="background:{}; color:white; padding:4px 10px; border-radius:12px; font-size:12px; font-weight:bold;">{}</span>',
            color, obj.get_status_display()
        )
    colored_status.short_description = "Statut"

    def get_delivery_city(self, obj):
        return obj.delivery_info.city if obj.delivery_info else "—"
    get_delivery_city.short_description = "Ville"

    def total_display(self, obj):
        return format_html('<strong>{} FCFA</strong>', int(obj.get_total()))
    total_display.short_description = "Total"

    def get_delivery_details(self, obj):
        if obj.delivery_info:
            info = obj.delivery_info
            return format_html(
                '<div style="line-height:1.8;">'
                '<strong>Nom :</strong> {}<br>'
                '<strong>Téléphone :</strong> {}<br>'
                '<strong>Adresse :</strong> {} {}<br>'
                '<strong>Ville :</strong> {}<br>'
                '{}'
                '</div>',
                info.full_name, info.phone_number,
                info.address_line1, info.address_line2 or '',
                info.city,
                format_html('<strong>Instructions :</strong> {}<br>', info.delivery_notes) if info.delivery_notes else ''
            )
        return "Aucune information de livraison"
    get_delivery_details.short_description = "Détails de livraison"

    actions = ['mark_as_confirmed', 'mark_as_shipped', 'mark_as_delivered', 'mark_as_cancelled']

    @admin.action(description="✅ Marquer comme confirmée")
    def mark_as_confirmed(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} commande(s) confirmée(s).')

    @admin.action(description="🚚 Marquer comme expédiée")
    def mark_as_shipped(self, request, queryset):
        updated = queryset.update(status='shipped')
        self.message_user(request, f'{updated} commande(s) expédiée(s).')

    @admin.action(description="📦 Marquer comme livrée")
    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(status='delivered')
        self.message_user(request, f'{updated} commande(s) livrée(s).')

    @admin.action(description="❌ Marquer comme annulée")
    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} commande(s) annulée(s).')


# ─────────────────────────────────────────────
# COMMENT
# ─────────────────────────────────────────────

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'stars_display', 'is_verified_badge', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'product__name', 'title', 'content')
    readonly_fields = ('created_at', 'updated_at', 'is_verified_badge')

    fieldsets = (
        ('Informations', {
            'fields': ('user', 'product', 'command', 'rating')
        }),
        ('Contenu', {
            'fields': ('title', 'content')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at', 'helpful_count')
        }),
    )

    def stars_display(self, obj):
        stars = '⭐' * obj.rating
        return format_html('<span title="{}/5">{}</span>', obj.rating, stars)
    stars_display.short_description = "Note"
    stars_display.admin_order_field = 'rating'

    def is_verified_badge(self, obj):
        return obj.is_verified_purchase()
    is_verified_badge.boolean = True
    is_verified_badge.short_description = "Achat vérifié"


# ─────────────────────────────────────────────
# COMMENT VOTE
# ─────────────────────────────────────────────

@admin.register(CommentVote)
class CommentVoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'comment', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username',)
    readonly_fields = ('created_at',)


# ─────────────────────────────────────────────
# EMAIL VERIFICATION
# ─────────────────────────────────────────────

@admin.register(EmailVerificationCode)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'code_type', 'verified', 'created_at', 'is_valid_badge']
    list_filter = ['code_type', 'verified', 'created_at']
    search_fields = ['user__username', 'user__email', 'code']
    readonly_fields = ['created_at']

    def is_valid_badge(self, obj):
        return obj.is_valid()
    is_valid_badge.boolean = True
    is_valid_badge.short_description = "Valide"


# ─────────────────────────────────────────────
# FAVORITE
# ─────────────────────────────────────────────

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'product_link', 'product_category', 'price_display', 'created_at']
    list_filter = ['created_at', 'product__category', 'product__platform']
    search_fields = ['user__username', 'user__email', 'product__name']
    readonly_fields = ['created_at', 'product_info']
    list_per_page = 25

    fieldsets = (
        ('Utilisateur', {'fields': ('user',)}),
        ('Produit', {'fields': ('product', 'product_info')}),
        ('Dates', {'fields': ('created_at',), 'classes': ('collapse',)}),
    )

    def product_link(self, obj):
        url = f"/admin/Store_app/product/{obj.product.id}/change/"
        return format_html('<a href="{}">{}</a>', url, obj.product.name)
    product_link.short_description = "Produit"
    product_link.admin_order_field = 'product__name'

    def product_category(self, obj):
        return obj.product.get_category_display()
    product_category.short_description = "Catégorie"

    def price_display(self, obj):
        return f"{int(obj.product.price)} FCFA"
    price_display.short_description = "Prix"

    def product_info(self, obj):
        if obj.product:
            return format_html(
                '<strong>Catégorie:</strong> {}<br>'
                '<strong>Prix:</strong> {} FCFA<br>'
                '<strong>Stock:</strong> {}<br>'
                '<strong>Plateforme:</strong> {}',
                obj.product.get_category_display(),
                int(obj.product.price),
                obj.product.stock,
                obj.product.get_platform_display() if obj.product.platform else '—'
            )
        return '—'
    product_info.short_description = "Informations produit"


# ─────────────────────────────────────────────
# PRODUCT VIEW
# ─────────────────────────────────────────────

@admin.register(ProductView)
class ProductViewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user_display', 'ip_address', 'viewed_at']
    list_filter = ['viewed_at', 'product__category']
    search_fields = ['product__name', 'user__username', 'ip_address']
    readonly_fields = ['viewed_at']

    def user_display(self, obj):
        return obj.user.username if obj.user else format_html('<em style="color:#999">Anonyme</em>')
    user_display.short_description = "Utilisateur"


@admin.register(StockEntry)
class StockEntryAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_added', 'note', 'added_by', 'created_at']
    list_filter = ['created_at', 'product__category']
    search_fields = ['product__name', 'note']
    readonly_fields = ['created_at']

    def save_model(self, request, obj, form, change):
        if not obj.added_by:
            obj.added_by = request.user
        if not change:
            obj.product.stock += obj.quantity_added
            obj.product.save()
        super().save_model(request, obj, form, change)