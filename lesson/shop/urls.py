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

    # Autentifikatsiya va Profil yo'llari (Register, Login, Logout, Profile)
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/send-code/', views.send_phone_code, name='send_phone_code'),
    path('profile/verify-code/', views.verify_phone_code, name='verify_phone_code'),

    # Static Media va JDU namoyishi sahifasi
    path('about/', views.about_view, name='about'),

    # Savatcha (Shopping Cart) va Buyurtma rasmiylashtirish (Checkout) yo'llari
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:id>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:id>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:id>/', views.cart_remove, name='cart_remove'),
    path('cart/clear/', views.cart_clear, name='cart_clear'),
    path('cart/checkout/', views.cart_checkout, name='cart_checkout'),
    path('checkout/', views.checkout_view, name='checkout'),
]
