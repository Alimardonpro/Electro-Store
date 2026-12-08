from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView
from django.db.models import Prefetch
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from rest_framework import viewsets

from shop.models import Product, Category
from shop.forms import ProductForm, UserRegisterForm, UserLoginForm
from shop.serializers import ProductSerializer

# ==============================================================================
# 3-hafta — Function-based view (FBV): Ro'yxat
# select_related('category') — N+1 muammosini oldini oladi (SQL JOIN ishlatadi)
# ==============================================================================
def product_list(request):
    """
    Barcha mahsulotlar ro'yxatini qaytaruvchi Function-based view (FBV).
    select_related('category') orqali mahsulot bilan birga uning kategoriyasi
    bitta SQL so'rovda JOIN qilib olinadi.
    """
    category_id = request.GET.get('category', '')
    products = Product.objects.select_related('category').all()
    if category_id:
        products = products.filter(category_id=category_id)
    categories = Category.objects.prefetch_related(
        Prefetch('products', queryset=Product.objects.order_by('-id'))
    ).all()
    active_category = categories.filter(id=category_id).first() if category_id else None
    display_categories = [active_category] if active_category else categories
    context = {
        'products': products,
        'categories': categories,
        'display_categories': display_categories,
        'selected_category': str(category_id),
        'active_category': active_category,
        'view_type': 'Function-based View (FBV)',
    }
    return render(request, 'shop/product_list.html', context)


# ==============================================================================
# 4-hafta — Dinamik URL uchun bitta ob'ektni ko'rsatuvchi Detail view
# ==============================================================================
def product_detail(request, id):
    """
    ID bo'yicha bitta mahsulotni ko'rsatuvchi View (Detail view).
    select_related('category') orqali bog'liq kategoriya ham bitta so'rovda olinadi.
    """
    product = get_object_or_404(Product.objects.select_related('category'), id=id)
    context = {
        'product': product,
    }
    return render(request, 'shop/product_detail.html', context)


# ==============================================================================
# 4-topshiriq (Forms) — Formani ko'rsatuvchi va POST orqali qabul qiluvchi View
# 5-topshiriq — @login_required bilan himoyalangan sahifa
# ==============================================================================
@login_required
def product_create(request):
    """
    Formani ko'rsatish (GET) va qabul qilib saqlash (POST).
    is_valid() orqali to'g'riligini tekshiradi.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"'{product.name}' mahsuloti muvaffaqiyatli saqlandi!")
            # Yangi yaratilgan mahsulotning batafsil sahifasiga yo'naltirish
            return redirect('shop:product_detail', id=product.id)
    else:
        form = ProductForm()

    context = {
        'form': form,
    }
    return render(request, 'shop/product_form.html', context)


# ==============================================================================
# Class-based view (CBV) - ListView
# ==============================================================================
class ProductListView(ListView):
    """
    Mahsulotlar ro'yxatini ListView yordamida qaytaruvchi Class-based view.
    queryset'da select_related('category') ishlatilgan.
    """
    model = Product
    template_name = 'shop/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        qs = Product.objects.select_related('category').all()
        category_id = self.request.GET.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category_id = self.request.GET.get('category', '')
        categories = Category.objects.prefetch_related(
        Prefetch('products', queryset=Product.objects.order_by('-id'))
    ).all()
        context['view_type'] = 'Class-based View (ListView)'
        context['categories'] = categories
        context['selected_category'] = str(category_id)
        active_category = categories.filter(id=category_id).first() if category_id else None
        context['active_category'] = active_category
        context['display_categories'] = [active_category] if active_category else categories
        return context


# ==============================================================================
# Foydalanuvchi Autentifikatsiyasi (Register, Login, Logout)
# ==============================================================================
def register_view(request):
    """
    UserCreationForm yordamida yangi foydalanuvchini ro'yxatdan o'tkazish.
    Ro'yxatdan o'tgach, avtomatik tizimga kiradi (login).
    """
    if request.user.is_authenticated:
        messages.warning(
            request,
            f"Siz allaqachon '{request.user.username}' sifatida tizimdasiz. "
            "Yangi hisob ochish uchun avval yuqoridagi 'Chiqish' (Logout) tugmasini bosing."
        )
        return redirect('shop:product_list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Yangi foydalanuvchini tizimga kiritish
            messages.success(request, f"Tabriklaymiz, {user.username}! Ro'yxatdan muvaffaqiyatli o'tdingiz va tizimga kirdingiz.")
            return redirect('shop:product_list')
        else:
            messages.error(request, "Ro'yxatdan o'tishda xatolik yuz berdi. Iltimos, quyidagi qizil xatoliklarni to'g'rilang.")
    else:
        form = UserRegisterForm()

    return render(request, 'shop/register.html', {'form': form})


class CustomLoginView(LoginView):
    """
    Django tavsiya qilgan LoginView asosidagi kirish klassi.
    """
    template_name = 'shop/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy('shop:product_list')

    def form_valid(self, form):
        messages.success(self.request, f"Xush kelibsiz, {form.get_user().username}! Tizimga muvaffaqiyatli kirdingiz.")
        return super().form_valid(form)


def logout_view(request):
    """
    Tizimdan chiqish (Logout).
    """
    logout(request)
    messages.info(request, "Tizimdan muvaffaqiyatli chiqdingiz.")
    return redirect('shop:product_list')


# ==============================================================================
# Static Media va JDU namoyishi sahifasi
# ==============================================================================
def about_view(request):
    """
    JDU logotipi, shaxsiy rasm, video va maxsus CSS fayllarini
    {% static %} tegi orqali ko'rsatuvchi sahifa.
    """
    return render(request, 'shop/about.html')


# ==============================================================================
# 4-topshiriq (DRF) — ProductViewSet (API)
# ==============================================================================
class ProductViewSet(viewsets.ModelViewSet):
    """
    Product modeli uchun to'liq CRUD API (GET, POST, PUT, PATCH, DELETE).
    """
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
