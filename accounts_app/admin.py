from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from accounts_app.models import Shopper, DeliveryInfo


# ─────────────────────────────────────────────
# INLINE — Adresses de livraison dans le profil
# ─────────────────────────────────────────────

class DeliveryInfoInline(admin.StackedInline):
    model = DeliveryInfo
    extra = 0
    max_num = 3
    fields = ['full_name', 'phone_number', 'city', 'address_line1', 'is_default']
    readonly_fields = []
    show_change_link = True


# ─────────────────────────────────────────────
# SHOPPER
# ─────────────────────────────────────────────

@admin.register(Shopper)
class ShopperAdmin(UserAdmin):
    list_display = ['avatar_thumb', 'username', 'email', 'full_name', 'email_verified_badge',
                    'is_staff', 'is_active', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'email_verified', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone_number']
    ordering = ['-date_joined']
    list_per_page = 25
    inlines = [DeliveryInfoInline]

    # Étendre les fieldsets de base de UserAdmin
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('profile_picture', 'phone_number', 'birth_date', 'email_verified')
        }),
    )

    # Champs à afficher à la création
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('email', 'phone_number', 'email_verified')
        }),
    )

    def avatar_thumb(self, obj):
        if obj.profile_picture:
            return format_html(
                '<img src="{}" style="height:40px; width:40px; border-radius:50%; object-fit:cover;" />',
                obj.profile_picture.url
            )
        initials = obj.get_initials()
        return format_html(
            '<div style="height:40px; width:40px; border-radius:50%; background:#5c35f5; '
            'color:white; display:flex; align-items:center; justify-content:center; '
            'font-weight:bold; font-size:14px; text-align:center; line-height:40px;">{}</div>',
            initials
        )
    avatar_thumb.short_description = ""

    def full_name(self, obj):
        name = f"{obj.first_name} {obj.last_name}".strip()
        return name if name else "—"
    full_name.short_description = "Nom complet"

    def email_verified_badge(self, obj):
        return obj.email_verified
    email_verified_badge.boolean = True
    email_verified_badge.short_description = "Email vérifié"
    email_verified_badge.admin_order_field = 'email_verified'