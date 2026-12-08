from decimal import Decimal
import pytest
from shop.models import Category, Product


@pytest.mark.django_db
def test_product_creation():
    """Asosiy Product modelida obyekt yaratish va maydonlarini tekshirish."""
    category = Category.objects.create(name="Noutbuklar")
    product = Product.objects.create(
        name="MacBook Pro 14",
        category=category,
        price=Decimal("22500000.00"),
        stock=7,
    )

    assert product.name == "MacBook Pro 14"
    assert product.price == Decimal("22500000.00")
    assert product.stock == 7
    assert product.category.name == "Noutbuklar"
    assert product.is_in_stock() is True
    assert str(product) == "MacBook Pro 14 [Noutbuklar] - 22500000.00 so'm"
