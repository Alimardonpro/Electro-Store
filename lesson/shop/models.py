from django.db import models
from django.contrib.auth.models import User

# ==============================================================================
# 7-topshiriq — Bog'liq model (Category)
# ==============================================================================
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Kategoriya nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Tavsif")

    # 7-topshiriq — Model metodi (__str__)
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"


# ==============================================================================
# Asosiy model (Product)
# ==============================================================================
class Product(models.Model):
    # 7-topshiriq: ForeignKey orqali Category modeli bilan bog'lash
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name='products',
        null=True,
        blank=True,
        verbose_name="Kategoriya"
    )
    name = models.CharField(max_length=200, verbose_name="Mahsulot nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Mahsulot haqida")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
    stock = models.IntegerField(default=0, verbose_name="Ombordagi soni")
    sold_count = models.PositiveIntegerField(default=0, verbose_name="Sotib olingan soni")
    image = models.ImageField(upload_to='products/', null=True, blank=True, verbose_name="Mahsulot rasmi")

    # 4-topshiriq — Model metodi (__str__)
    def __str__(self):
        category_name = f" [{self.category.name}]" if self.category else ""
        return f"{self.name}{category_name} - {self.price} so'm"

    # Qo'shimcha qulay model metodlari
    def is_in_stock(self):
        """Mahsulot omborda bor-yo'qligini tekshiruvchi metod"""
        return self.stock > 0

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"


# ==============================================================================
# Foydalanuvchi Profili (Manzil, Telefon va Tasdiqlash holati)
# ==============================================================================
class UserProfile(models.Model):
    DELIVERY_CHOICES = [
        ('home', "Manzilga yetkazish (Xarita)"),
        ('pickup', "Yetkazib berish punkti"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name="Foydalanuvchi")
    phone = models.CharField(max_length=32, blank=True, default='', verbose_name="Telefon raqami")
    is_phone_verified = models.BooleanField(default=False, verbose_name="Telefon tasdiqlangan")
    delivery_type = models.CharField(max_length=16, choices=DELIVERY_CHOICES, default='home', verbose_name="Yetkazish turi")
    address_text = models.CharField(max_length=255, blank=True, default='', verbose_name="Yetkazish manzili")
    pickup_point = models.CharField(max_length=160, blank=True, default='', verbose_name="Topshirish punkti")
    latitude = models.FloatField(null=True, blank=True, verbose_name="Kenglik (Latitude)")
    longitude = models.FloatField(null=True, blank=True, verbose_name="Uzunlik (Longitude)")
    updated_at = models.DateTimeField(auto_now=True)

    def has_delivery_location(self):
        if self.delivery_type == 'pickup':
            return bool(self.pickup_point.strip())
        return bool(self.address_text.strip())

    def display_address(self):
        if self.delivery_type == 'pickup' and self.pickup_point:
            return f"Topshirish punkti: {self.pickup_point}"
        return self.address_text or "Manzil kiritilmagan"

    def __str__(self):
        return f"{self.user.username} profili"

    class Meta:
        verbose_name = "Foydalanuvchi profili"
        verbose_name_plural = "Foydalanuvchi profillari"


# ==============================================================================
# Buyurtmalar Tarixi (Order & OrderItem)
# ==============================================================================
class Order(models.Model):
    PAYMENT_CHOICES = [
        ('card', "Bank kartasi (Uzcard / Humo / Visa)"),
        ('click', "Click"),
        ('payme', "Payme"),
        ('cash', "Qabul qilganda naqd / terminal"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name="Xaridor")
    phone = models.CharField(max_length=32, verbose_name="Telefon raqami")
    delivery_type = models.CharField(max_length=16, default='home', verbose_name="Yetkazish turi")
    delivery_address = models.CharField(max_length=255, verbose_name="Yetkazish manzili")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='card', verbose_name="To'lov usuli")
    total_items = models.PositiveIntegerField(default=0, verbose_name="Jami dona")
    total_price = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Umumiy summa")
    status = models.CharField(max_length=30, default="Yo'lda", verbose_name="Holati")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Buyurtma vaqti")

    def __str__(self):
        return f"Buyurtma #{self.id} — {self.user.username} ({self.total_price} so'm)"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Buyurtma")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Mahsulot")
    product_name = models.CharField(max_length=200, verbose_name="Mahsulot nomi")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Soni")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Narxi")
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Summa")

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"

    class Meta:
        verbose_name = "Buyurtma mahsuloti"
        verbose_name_plural = "Buyurtma mahsulotlari"
