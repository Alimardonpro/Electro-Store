from django.db import models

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
