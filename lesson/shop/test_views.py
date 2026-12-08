import pytest
from decimal import Decimal
from django.contrib.auth.models import User
from django.urls import reverse
from shop.models import Category, Product


@pytest.mark.django_db
def test_product_list_view_status_code(client):
    """Ro'yxat ko'rsatuvchi FBV view 200 status kodini qaytarishini tekshirish."""
    url = reverse('shop:product_list')
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.django_db
def test_product_list_cbv_status_code(client):
    """Ro'yxat ko'rsatuvchi CBV view 200 status kodini qaytarishini tekshirish."""
    url = reverse('shop:product_list_cbv')
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.django_db
def test_product_create_requires_login(client):
    """@login_required bilan himoyalangan sahifa kirilmagan foydalanuvchini login'ga yo'naltirishini tekshirish."""
    url = reverse('shop:product_create')
    response = client.get(url)

    assert response.status_code == 302
    assert reverse('shop:login') in response.url


@pytest.mark.django_db
def test_product_create_authenticated_access(client):
    """Tizimga kirgan foydalanuvchi mahsulot qo'shish sahifasini ochishi mumkinligini tekshirish."""
    User.objects.create_user(username="testuser", password="Password123!")
    client.login(username="testuser", password="Password123!")

    response = client.get(reverse('shop:product_create'))
    assert response.status_code == 200


@pytest.mark.django_db
def test_product_detail_and_cart_flow(client):
    """Mahsulot tafsiloti, savatchaga qo'shish va buyurtmani rasmiylashtirishni tekshirish."""
    cat = Category.objects.create(name="Smartfonlar")
    product = Product.objects.create(
        name="Test iPhone 16",
        description="Test tavsif",
        category=cat,
        price=Decimal("12000000.00"),
        stock=5,
        sold_count=10,
    )

    detail_resp = client.get(reverse('shop:product_detail', args=[product.id]))
    assert detail_resp.status_code == 200
    assert b"10" in detail_resp.content

    add_resp = client.post(reverse('shop:cart_add', args=[product.id]), {'quantity': 2})
    assert add_resp.status_code == 302

    cart_resp = client.get(reverse('shop:cart_detail'))
    assert cart_resp.status_code == 200
    assert b"Test iPhone 16" in cart_resp.content

    checkout_resp = client.post(reverse('shop:cart_checkout'))
    assert checkout_resp.status_code == 302

    product.refresh_from_db()
    assert product.sold_count == 12
    assert product.stock == 3
