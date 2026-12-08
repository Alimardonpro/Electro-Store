import pytest
from decimal import Decimal
from django.contrib.auth.models import User
from django.urls import reverse
from shop.models import Category, Product, Order, UserProfile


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
def test_guest_cannot_add_to_cart_or_buy(client):
    """Ro'yxatdan o'tmagan foydalanuvchi mahsulotni faqat ko'rishi mumkin, savatchaga qo'sha va sotib ololmaydi."""
    cat = Category.objects.create(name="Smartfonlar")
    product = Product.objects.create(
        name="Guest View Phone",
        category=cat,
        price=Decimal("8000000.00"),
        stock=5,
        sold_count=2,
    )

    assert client.get(reverse('shop:product_detail', args=[product.id])).status_code == 200

    add_resp = client.post(reverse('shop:cart_add', args=[product.id]), {'quantity': 1})
    assert add_resp.status_code == 302
    assert reverse('shop:register') in add_resp.url

    buy_resp = client.post(reverse('shop:cart_add', args=[product.id]), {'quantity': 1, 'buy_now': '1'})
    assert buy_resp.status_code == 302
    assert reverse('shop:register') in buy_resp.url


@pytest.mark.django_db
def test_product_detail_and_cart_flow(client):
    """Mahsulot tafsiloti, savatchaga qo'shish, xarita/OTP/to'lov bilan checkout va profil tarixini tekshirish."""
    user = User.objects.create_user(username="buyer1", password="Password123!")
    client.login(username="buyer1", password="Password123!")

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

    # Cart checkout sahifasiga o'tadi
    go_checkout = client.post(reverse('shop:cart_checkout'))
    assert go_checkout.status_code == 302
    assert reverse('shop:checkout') in go_checkout.url

    # Telefon kodini olish
    otp_resp = client.post(reverse('shop:send_phone_code'), {'phone': '+998901234567'})
    assert otp_resp.status_code == 200
    otp_code = otp_resp.json()['code']

    checkout_resp = client.post(
        reverse('shop:checkout'),
        {
            'delivery_type': 'home',
            'address_text': 'Chilonzor 9-kvartal, 14-uy',
            'latitude': '41.2855',
            'longitude': '69.2110',
            'phone': '+998901234567',
            'otp_code': otp_code,
            'payment_method': 'click',
        },
        follow=True,
    )
    assert checkout_resp.status_code == 200
    body = checkout_resp.content.decode('utf-8')
    assert body.count('id="deliveryFullscreenOverlay"') == 1
    assert "Mahsulot yo'lda!" in body
    assert "Savatchangiz hozircha bo'sh" not in body

    product.refresh_from_db()
    assert product.sold_count == 12
    assert product.stock == 3
    assert Order.objects.filter(user=user).count() == 1

    profile_resp = client.get(reverse('shop:profile'))
    assert profile_resp.status_code == 200
    assert b"Test iPhone 16" in profile_resp.content


@pytest.mark.django_db
def test_buy_now_instant_purchase_and_delivery_overlay(client):
    """Darhol sotib olish tugmasi pickup punkti + Payme + tasdiqlangan telefon bilan ishlashini tekshirish."""
    user = User.objects.create_user(username="buyer2", password="Password123!")
    UserProfile.objects.create(user=user, phone="+998911112233", is_phone_verified=True)
    client.login(username="buyer2", password="Password123!")

    cat = Category.objects.create(name="Noutbuklar")
    product = Product.objects.create(
        name="Test MacBook Air",
        description="Tezkor noutbuk",
        category=cat,
        price=Decimal("15000000.00"),
        stock=4,
        sold_count=5,
    )

    buy_resp = client.post(
        reverse('shop:cart_add', args=[product.id]),
        {'quantity': 1, 'buy_now': '1'},
    )
    assert buy_resp.status_code == 302
    assert reverse('shop:checkout') in buy_resp.url

    resp = client.post(
        reverse('shop:checkout'),
        {
            'delivery_type': 'pickup',
            'pickup_point': 'Chilonzor Filiali',
            'phone': '+998911112233',
            'payment_method': 'payme',
        },
        follow=True,
    )
    assert resp.status_code == 200
    body = resp.content.decode('utf-8')
    assert body.count('id="deliveryFullscreenOverlay"') == 1
    assert 'data-mode="instant"' in body
    assert "Mahsulot yo'lda!" in body

    product.refresh_from_db()
    assert product.sold_count == 6
    assert product.stock == 3
    assert Order.objects.filter(user=user, delivery_type='pickup', payment_method='payme').count() == 1
