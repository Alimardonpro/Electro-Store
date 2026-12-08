import pytest
from django.contrib.auth.models import User
from django.urls import reverse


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
