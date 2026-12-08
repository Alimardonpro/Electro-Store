from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from shop.models import Product, Category

# Admin panel sarlavhalarini o'zbekcha qilish
admin.site.site_header = "Shop Boshqaruv Paneli"
admin.site.site_title = "Shop Admin"
admin.site.index_title = "Bosh sahifa"

# 7-topshiriq: Category modelini admin panelga ro'yxatdan o'tkazish
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'products_count')
    search_fields = ('name',)

    def products_count(self, obj):
        return obj.products.count()
    products_count.short_description = "Mahsulotlar soni"


# Asosiy Product modeli admin boshqaruvi
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # __str__ natijasi ham obyekt nomi sifatida ko'rinadi
    list_display = ('id', 'image_preview_small', 'name', 'category', 'price', 'stock', 'sold_count', 'is_in_stock')
    list_editable = ('price', 'stock')
    list_display_links = ('id', 'name')
    search_fields = ('name',)
    list_filter = ('category', 'stock')
    list_select_related = ('category',)  # Admin ro'yxatida select_related ishlatish
    fields = ('name', 'category', 'price', 'stock', 'sold_count', 'description', 'image', 'image_preview_large')
    readonly_fields = ('image_preview_large',)

    def image_preview_small(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 42px; height: 42px; object-fit: cover; border-radius: 6px; border: 1px solid #e2e8f0;" />', obj.image.url)
        return mark_safe('<span style="color: #94a3b8; font-size: 11px;">Rasm yo‘q</span>')
    image_preview_small.short_description = "Rasmi"

    def image_preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 200px; border-radius: 8px; border: 1px solid #e2e8f0;" />', obj.image.url)
        return "Rasm hali yuklanmagan"
    image_preview_large.short_description = "Joriy rasm ko'rinishi"

    def get_action_choices(self, request, default_choices=None, **kwargs):
        # "- Select an option -" ni o'zbekcha "— Tanlang —" qilish
        default_choices = [("", "— Tanlang —")]
        return super().get_action_choices(request, default_choices=default_choices, **kwargs)
