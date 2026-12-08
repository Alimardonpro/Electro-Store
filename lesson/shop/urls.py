from django.urls import path
from shop import views

app_name = 'shop'

urlpatterns = [
    # Ro'yxat sahifasi
    path('products/', views.product_list, name='product_list'),
    path('', views.product_list, name='home'),

    # 4-topshiriq (Forms): Yangi mahsulot qo'shish formasi
    path('products/create/', views.product_create, name='product_create'),

    # Dinamik URL pattern (Detail view)
    path('products/<int:id>/', views.product_detail, name='product_detail'),

    # FBV va CBV qo'shimcha yo'llari
    path('fbv/', views.product_list, name='product_list_fbv'),
    path('cbv/', views.ProductListView.as_view(), name='product_list_cbv'),

    # Autentifikatsiya yo'llari (Register, Login, Logout)
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Static Media va JDU namoyishi sahifasi
    path('about/', views.about_view, name='about'),
]
