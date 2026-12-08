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
    related_products = Product.objects.none()
    if product.category_id:
        related_products = (
            Product.objects.select_related('category')
            .filter(category_id=product.category_id)
            .exclude(id=product.id)
            .order_by('-id')[:6]
        )
    context = {
        'product': product,
        'related_products': related_products,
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


# ==============================================================================
# Savatcha (Shopping Cart) — Session asosida ishlaydi
# ==============================================================================
def _get_cart(request):
    cart = request.session.get('cart', {})
    return cart if isinstance(cart, dict) else {}


def cart_detail(request):
    """
    Savatchada tanlangan mahsulotlar ro'yxati va jami summani ko'rsatish.
    """
    cart = _get_cart(request)
    product_ids = [int(pid) for pid in cart.keys()]
    products_map = {
        p.id: p for p in Product.objects.select_related('category').filter(id__in=product_ids)
    }

    cart_items = []
    total_price = 0
    total_items = 0

    for pid_str, qty in cart.items():
        pid = int(pid_str)
        product = products_map.get(pid)
        if not product:
            continue
        qty = max(1, int(qty))
        subtotal = product.price * qty
        total_price += subtotal
        total_items += qty
        cart_items.append({
            'product': product,
            'quantity': qty,
            'subtotal': subtotal,
        })

    recent_order = request.session.pop('recent_order', None)
    if recent_order is not None:
        request.session.modified = True

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'total_items': total_items,
        'recent_order': recent_order,
    })


def _fulfill_order_items(request, items_with_qty, mode='cart'):
    """Tanlangan mahsulotlar buyurtmasini rasmiylashtirish va yetkazish holatini saqlash."""
    ordered_items = []
    total_ordered = 0
    total_price = 0

    for product, requested_qty in items_with_qty:
        order_qty = min(max(0, int(requested_qty)), product.stock)
        if order_qty > 0:
            product.sold_count += order_qty
            product.stock -= order_qty
            product.save(update_fields=['sold_count', 'stock'])
            subtotal = int(product.price * order_qty)
            total_ordered += order_qty
            total_price += subtotal
            ordered_items.append({
                'name': product.name,
                'quantity': order_qty,
                'subtotal': subtotal,
            })

    if total_ordered > 0:
        request.session['recent_order'] = {
            'items': ordered_items,
            'total_items': total_ordered,
            'total_price': total_price,
            'mode': mode,
        }
        request.session.modified = True

    return total_ordered


def cart_add(request, id):
    """
    Mahsulotni savatchaga qo'shish yoki darhol sotib olish.
    """
    product = get_object_or_404(Product, id=id)
    if product.stock <= 0:
        messages.warning(request, f"Kechirasiz, '{product.name}' hozircha omborda tugagan.")
        referer = request.META.get('HTTP_REFERER')
        return redirect(referer) if referer else redirect('shop:product_detail', id=product.id)

    try:
        qty = int(request.POST.get('quantity') or request.GET.get('quantity') or 1)
    except (TypeError, ValueError):
        qty = 1
    qty = max(1, qty)

    cart = _get_cart(request)
    key = str(product.id)

    # Darhol sotib olish (Hoziroq sotib olish)
    if request.POST.get('buy_now') == '1':
        total_ordered = _fulfill_order_items(request, [(product, qty)], mode='instant')
        if total_ordered > 0:
            if key in cart:
                if product.stock > 0:
                    cart[key] = min(int(cart[key]), product.stock)
                else:
                    del cart[key]
                request.session['cart'] = cart
                request.session.modified = True
            messages.success(
                request,
                f"Buyurtma qabul qilindi! '{product.name}' ({total_ordered} dona) yo'lga chiqdi!"
            )
        else:
            messages.warning(request, f"Kechirasiz, '{product.name}' hozircha omborda yetarli emas.")
        return redirect('shop:cart_detail')

    # Savatchaga qo'shish
    new_qty = min(int(cart.get(key, 0)) + qty, product.stock)
    cart[key] = new_qty
    request.session['cart'] = cart
    request.session.modified = True

    messages.success(request, f"'{product.name}' savatchaga qo'shildi ({new_qty} dona).")
    referer = request.META.get('HTTP_REFERER')
    return redirect(referer) if referer else redirect('shop:product_detail', id=product.id)


def cart_update(request, id):
    """
    Savatchadagi mahsulot sonini oshirish, kamaytirish yoki yangilash.
    """
    product = get_object_or_404(Product, id=id)
    cart = _get_cart(request)
    key = str(product.id)

    if key in cart:
        action = request.POST.get('action')
        current_qty = int(cart[key])
        if action == 'inc':
            new_qty = min(current_qty + 1, max(product.stock, 1))
        elif action == 'dec':
            new_qty = current_qty - 1
        else:
            try:
                new_qty = int(request.POST.get('quantity', current_qty))
            except (TypeError, ValueError):
                new_qty = current_qty

        if new_qty <= 0:
            del cart[key]
            messages.info(request, f"'{product.name}' savatchadan olib tashlandi.")
        else:
            cart[key] = min(new_qty, max(product.stock, 1))
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('shop:cart_detail')


def cart_remove(request, id):
    """
    Mahsulotni savatchadan o'chirish.
    """
    cart = _get_cart(request)
    key = str(id)
    if key in cart:
        del cart[key]
        request.session['cart'] = cart
        request.session.modified = True
        messages.info(request, "Mahsulot savatchadan o'chirildi.")
    return redirect('shop:cart_detail')


def cart_clear(request):
    """
    Savatchani to'liq bo'shatish.
    """
    request.session['cart'] = {}
    request.session.modified = True
    messages.info(request, "Savatcha tozalandi.")
    return redirect('shop:cart_detail')


def cart_checkout(request):
    """
    Buyurtmani rasmiylashtirish: sotib olingan soni (sold_count) oshadi va ombor (stock) kamayadi.
    """
    if request.method != 'POST':
        return redirect('shop:cart_detail')

    cart = _get_cart(request)
    if not cart:
        messages.warning(request, "Savatchangiz bo'sh.")
        return redirect('shop:cart_detail')

    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)
    items_with_qty = [(p, cart.get(str(p.id), 0)) for p in products]
    total_ordered = _fulfill_order_items(request, items_with_qty, mode='cart')

    request.session['cart'] = {}
    request.session.modified = True

    if total_ordered > 0:
        messages.success(
            request,
            f"Tabriklaymiz! {total_ordered} dona mahsulot uchun buyurtmangiz yo'lga chiqdi!"
        )
    else:
        messages.warning(request, "Tanlangan mahsulotlar omborda yetarli emas.")

    return redirect('shop:cart_detail')
