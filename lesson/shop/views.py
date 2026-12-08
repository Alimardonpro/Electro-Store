import random
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView
from django.db.models import Prefetch
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from rest_framework import viewsets

from shop.models import Product, Category, UserProfile, Order, OrderItem
from shop.forms import ProductForm, UserRegisterForm, UserLoginForm
from shop.serializers import ProductSerializer

# Topshirish punktlari ro'yxati (Toshkent filiallari)
PICKUP_POINTS = [
    {
        'id': 'chilonzor',
        'name': 'Chilonzor Filiali',
        'address': "Chilonzor tumani, Bunyodkor shoh ko'chasi, 52",
        'hours': '09:00 – 21:00 (Har kuni)',
        'lat': 41.2753,
        'lng': 69.2036,
    },
    {
        'id': 'yunusobod',
        'name': 'Yunusobod Markazi',
        'address': "Yunusobod tumani, Amir Temur shoh ko'chasi, 108",
        'hours': '09:00 – 21:00 (Har kuni)',
        'lat': 41.3455,
        'lng': 69.2845,
    },
    {
        'id': 'tashkent_city',
        'name': 'Toshkent City Hub',
        'address': "Shayxontohur tumani, Furqat ko'chasi, 2",
        'hours': '10:00 – 22:00 (Har kuni)',
        'lat': 41.3144,
        'lng': 69.2489,
    },
    {
        'id': 'ipak_yoli',
        'name': "Buyuk Ipak Yo'li Punkti",
        'address': "Mirzo Ulug'bek tumani, Buyuk Ipak Yo'li, 41",
        'hours': '09:00 – 20:30 (Har kuni)',
        'lat': 41.3268,
        'lng': 69.3274,
    },
]

PAYMENT_METHOD_LABELS = {
    'card': "Bank kartasi (Uzcard / Humo / Visa)",
    'click': "Click",
    'payme': "Payme",
    'cash': "Qabul qilganda naqd / terminal",
}


def _get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def _get_safe_next_url(request):
    next_url = request.POST.get('next') or request.GET.get('next') or ''
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return ''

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
def _apply_pending_cart_actions(request):
    """Ro'yxatdan o'tish/kirishdan so'ng kutilayotgan savatcha qo'shish amalini bajaradi."""
    pending_add = request.session.pop('pending_cart_add', None)
    if pending_add:
        product = Product.objects.filter(id=pending_add.get('product_id')).first()
        if product and product.stock > 0:
            qty = min(max(1, int(pending_add.get('quantity', 1))), product.stock)
            cart = _get_cart(request)
            key = str(product.id)
            cart[key] = min(int(cart.get(key, 0)) + qty, product.stock)
            request.session['cart'] = cart
            request.session.modified = True
            messages.success(request, f"'{product.name}' savatchaga qo'shildi ({cart[key]} dona).")


def register_view(request):
    """
    UserCreationForm yordamida yangi foydalanuvchini ro'yxatdan o'tkazish.
    Ro'yxatdan o'tgach, avtomatik tizimga kiradi va profil yaratiladi.
    """
    next_url = _get_safe_next_url(request)

    if request.user.is_authenticated:
        messages.warning(
            request,
            f"Siz allaqachon '{request.user.username}' sifatida tizimdasiz. "
            "Yangi hisob ochish uchun avval yuqoridagi 'Chiqish' (Logout) tugmasini bosing."
        )
        return redirect(next_url or 'shop:product_list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile = _get_or_create_profile(user)
            phone = (form.cleaned_data.get('phone') or '').strip()
            if phone:
                profile.phone = phone
                profile.save(update_fields=['phone'])
            login(request, user)
            _apply_pending_cart_actions(request)
            messages.success(request, f"Tabriklaymiz, {user.username}! Ro'yxatdan muvaffaqiyatli o'tdingiz.")
            return redirect(next_url or 'shop:product_list')
        else:
            messages.error(request, "Ro'yxatdan o'tishda xatolik yuz berdi. Iltimos, quyidagi xatoliklarni to'g'rilang.")
    else:
        form = UserRegisterForm()

    return render(request, 'shop/register.html', {'form': form, 'next_url': next_url})


class CustomLoginView(LoginView):
    """
    Django tavsiya qilgan LoginView asosidagi kirish klassi.
    """
    template_name = 'shop/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy('shop:product_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['next_url'] = _get_safe_next_url(self.request)
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        _get_or_create_profile(self.request.user)
        _apply_pending_cart_actions(self.request)
        messages.success(self.request, f"Xush kelibsiz, {form.get_user().username}! Tizimga muvaffaqiyatli kirdingiz.")
        return response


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


def _fulfill_order_items(
    request,
    items_with_qty,
    mode='cart',
    phone='',
    delivery_type='home',
    delivery_address='',
    latitude=None,
    longitude=None,
    payment_method='card',
):
    """Tanlangan mahsulotlar buyurtmasini rasmiylashtirish, bazaga yozish va yetkazish holatini saqlash."""
    ordered_items = []
    order_models = []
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
                'id': product.id,
                'name': product.name,
                'quantity': order_qty,
                'subtotal': subtotal,
            })
            order_models.append((product, order_qty, product.price, subtotal))

    order_id = None
    if total_ordered > 0 and request.user.is_authenticated:
        order = Order.objects.create(
            user=request.user,
            phone=phone or getattr(getattr(request.user, 'profile', None), 'phone', '') or '',
            delivery_type=delivery_type,
            delivery_address=delivery_address or "Toshkent shahri",
            latitude=latitude,
            longitude=longitude,
            payment_method=payment_method,
            total_items=total_ordered,
            total_price=total_price,
            status="Yo'lda",
        )
        OrderItem.objects.bulk_create([
            OrderItem(
                order=order,
                product=p,
                product_name=p.name,
                quantity=q,
                price=price,
                subtotal=sub,
            )
            for p, q, price, sub in order_models
        ])
        order_id = order.id

    if total_ordered > 0:
        request.session['recent_order'] = {
            'order_id': order_id,
            'items': ordered_items,
            'total_items': total_ordered,
            'total_price': total_price,
            'mode': mode,
            'primary_product_id': ordered_items[0]['id'],
            'delivery_address': delivery_address,
            'payment_label': PAYMENT_METHOD_LABELS.get(payment_method, payment_method),
        }
        request.session.modified = True

    return total_ordered


def cart_add(request, id):
    """
    Mahsulotni savatchaga qo'shish yoki darhol sotib olish bosqichiga o'tish.
    Ro'yxatdan o'tmagan foydalanuvchi savatchaga qo'sha olmaydi va sotib ololmaydi.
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

    # Darhol sotib olish ("Hoziroq sotib olish")
    if request.POST.get('buy_now') == '1':
        request.session['pending_buy_now'] = {'product_id': product.id, 'quantity': min(qty, product.stock)}
        request.session.modified = True
        if not request.user.is_authenticated:
            messages.info(request, "Mahsulot sotib olish uchun avval ro'yxatdan o'ting yoki tizimga kiring.")
            return redirect(f"{reverse('shop:register')}?next={reverse('shop:checkout')}")
        return redirect('shop:checkout')

    # Savatchaga qo'shish ham ro'yxatdan o'tgan foydalanuvchilar uchun
    if not request.user.is_authenticated:
        request.session['pending_cart_add'] = {'product_id': product.id, 'quantity': min(qty, product.stock)}
        request.session.modified = True
        messages.info(request, "Savatchaga qo'shish va xarid qilish uchun avval ro'yxatdan o'ting.")
        return redirect(f"{reverse('shop:register')}?next={reverse('shop:cart_detail')}")

    cart = _get_cart(request)
    key = str(product.id)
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
    Savatchadan buyurtmani rasmiylashtirish sahifasiga o'tish.
    """
    cart = _get_cart(request)
    if not cart:
        messages.warning(request, "Savatchangiz bo'sh.")
        return redirect('shop:cart_detail')

    request.session.pop('pending_buy_now', None)
    request.session.modified = True

    if not request.user.is_authenticated:
        messages.info(request, "Buyurtmani rasmiylashtirish uchun avval ro'yxatdan o'ting yoki tizimga kiring.")
        return redirect(f"{reverse('shop:register')}?next={reverse('shop:checkout')}")

    return redirect('shop:checkout')


def _parse_float(value):
    try:
        return float(value) if value not in (None, '') else None
    except (TypeError, ValueError):
        return None


def _resolve_checkout_items(request):
    """Checkout uchun tanlangan mahsulotlarni (instant yoki savatcha) qaytaradi."""
    pending = request.session.get('pending_buy_now')
    if pending:
        product = Product.objects.select_related('category').filter(id=pending.get('product_id')).first()
        if product and product.stock > 0:
            qty = min(max(1, int(pending.get('quantity', 1))), product.stock)
            return 'instant', [(product, qty)]

    cart = _get_cart(request)
    if cart:
        pids = [int(pid) for pid in cart.keys()]
        pmap = {p.id: p for p in Product.objects.select_related('category').filter(id__in=pids)}
        items = []
        for pid_str, raw_qty in cart.items():
            prod = pmap.get(int(pid_str))
            if prod and prod.stock > 0:
                items.append((prod, min(max(1, int(raw_qty)), prod.stock)))
        if items:
            return 'cart', items

    return 'cart', []


@login_required(login_url='shop:register')
def send_phone_code(request):
    """
    Shaxsni tasdiqlash uchun telefon raqamiga 4 xonali tasdiqlash kodi yuborish (demo SMS).
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'POST so\'rov talab qilinadi.'}, status=405)

    phone = (request.POST.get('phone') or '').strip()
    digits = ''.join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        return JsonResponse({'ok': False, 'error': "Iltimos, to'g'ri telefon raqamini kiriting (masalan: +998 90 123 45 67)."}, status=400)

    code = f"{random.randint(1000, 9999)}"
    request.session['phone_otp_code'] = code
    request.session['phone_otp_number'] = phone
    request.session.modified = True
    return JsonResponse({
        'ok': True,
        'code': code,
        'message': f"Tasdiqlash kodi {phone} raqamiga yuborildi (Demo SMS kod: {code}).",
    })


@login_required(login_url='shop:register')
def verify_phone_code(request):
    """
    Kiritilgan 4 xonali kodni tekshirish va foydalanuvchi profilida tasdiqlash.
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'POST so\'rov talab qilinadi.'}, status=405)

    phone = (request.POST.get('phone') or '').strip()
    code = (request.POST.get('code') or '').strip()
    expected_code = request.session.get('phone_otp_code')
    expected_phone = request.session.get('phone_otp_number')

    if not expected_code or code != expected_code or (expected_phone and phone and phone != expected_phone):
        return JsonResponse({'ok': False, 'error': "Tasdiqlash kodi noto'g'ri yoki muddati o'tgan."}, status=400)

    profile = _get_or_create_profile(request.user)
    profile.phone = phone or expected_phone
    profile.is_phone_verified = True
    profile.save(update_fields=['phone', 'is_phone_verified', 'updated_at'])
    request.session.pop('phone_otp_code', None)
    request.session.modified = True

    return JsonResponse({'ok': True, 'message': "Telefon raqamingiz muvaffaqiyatli tasdiqlandi!"})


def checkout_view(request):
    """
    Xarita orqali manzil yoki topshirish punktini tanlash, telefon raqamini tasdiqlash,
    to'lov usulini tanlash va buyurtmani yakunlash sahifasi.
    """
    if not request.user.is_authenticated:
        messages.info(request, "Buyurtma berish uchun avval ro'yxatdan o'ting yoki tizimga kiring.")
        return redirect(f"{reverse('shop:register')}?next={reverse('shop:checkout')}")

    mode, items_with_qty = _resolve_checkout_items(request)
    if not items_with_qty:
        messages.warning(request, "Sotib olish uchun savatchada mahsulot yo'q.")
        return redirect('shop:cart_detail')

    profile = _get_or_create_profile(request.user)
    checkout_items = []
    total_items = 0
    total_price = 0
    for p, q in items_with_qty:
        sub = int(p.price * q)
        total_items += q
        total_price += sub
        checkout_items.append({'product': p, 'quantity': q, 'subtotal': sub})

    error_msg = None

    if request.method == 'POST':
        delivery_type = request.POST.get('delivery_type', 'home')
        if delivery_type not in ('home', 'pickup'):
            delivery_type = 'home'

        address_text = (request.POST.get('address_text') or '').strip()
        pickup_point = (request.POST.get('pickup_point') or '').strip()
        lat = _parse_float(request.POST.get('latitude'))
        lng = _parse_float(request.POST.get('longitude'))
        phone = (request.POST.get('phone') or '').strip()
        otp_code = (request.POST.get('otp_code') or '').strip()
        payment_method = request.POST.get('payment_method', 'card')
        if payment_method not in PAYMENT_METHOD_LABELS:
            payment_method = 'card'

        digits = ''.join(ch for ch in phone if ch.isdigit())
        phone_verified_ok = profile.is_phone_verified and profile.phone == phone

        # Agar hali tasdiqlanmagan bo'lsa, kiritilgan kodni tekshiramiz
        if not phone_verified_ok and otp_code:
            expected_code = request.session.get('phone_otp_code')
            if expected_code and otp_code == expected_code:
                phone_verified_ok = True

        if len(digits) < 9:
            error_msg = "Shaxsni tasdiqlash uchun to'g'ri telefon raqamingizni kiriting."
        elif not phone_verified_ok:
            error_msg = "Iltimos, 'Kodni olish' tugmasini bosib, telefon raqamingizga kelgan 4 xonali kodni tasdiqlang."
        elif delivery_type == 'pickup' and not pickup_point:
            error_msg = "Iltimos, xaritadan yoki ro'yxatdan yetkazib berish punktini tanlang."
        elif delivery_type == 'home' and not address_text and (lat is None or lng is None):
            error_msg = "Iltimos, xaritadan turgan joyingizni belgilang yoki manzilingizni kiriting."

        if not error_msg:
            if delivery_type == 'pickup':
                matched = next((pt for pt in PICKUP_POINTS if pt['name'] == pickup_point), None)
                if matched:
                    lat = matched['lat']
                    lng = matched['lng']
                    final_address = f"Topshirish punkti: {matched['name']} ({matched['address']})"
                else:
                    final_address = f"Topshirish punkti: {pickup_point}"
            else:
                if not address_text and lat is not None and lng is not None:
                    address_text = f"Xarita nuqtasi ({lat:.4f}, {lng:.4f})"
                final_address = address_text

            # Profilni yangilash
            profile.phone = phone
            profile.is_phone_verified = True
            profile.delivery_type = delivery_type
            if delivery_type == 'pickup':
                profile.pickup_point = pickup_point
            else:
                profile.address_text = address_text
            if lat is not None and lng is not None:
                profile.latitude = lat
                profile.longitude = lng
            profile.save()

            total_ordered = _fulfill_order_items(
                request,
                items_with_qty,
                mode=mode,
                phone=phone,
                delivery_type=delivery_type,
                delivery_address=final_address,
                latitude=lat,
                longitude=lng,
                payment_method=payment_method,
            )

            if mode == 'instant':
                request.session.pop('pending_buy_now', None)
            else:
                request.session['cart'] = {}
            request.session.pop('phone_otp_code', None)
            request.session.modified = True

            if total_ordered > 0:
                return redirect('shop:cart_detail')
            error_msg = "Tanlangan mahsulotlar omborda yetarli emas."

    return render(request, 'shop/checkout.html', {
        'checkout_items': checkout_items,
        'total_items': total_items,
        'total_price': total_price,
        'mode': mode,
        'profile': profile,
        'pickup_points': PICKUP_POINTS,
        'payment_choices': PAYMENT_METHOD_LABELS,
        'error_msg': error_msg,
    })


@login_required(login_url='shop:login')
def profile_view(request):
    """
    Foydalanuvchi profili: shaxsiy ma'lumotlar, telefon tasdiqlash,
    saqlangan manzil (xarita) va barcha buyurtmalar tarixi.
    """
    profile = _get_or_create_profile(request.user)

    if request.method == 'POST':
        first_name = (request.POST.get('first_name') or '').strip()
        email = (request.POST.get('email') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        delivery_type = request.POST.get('delivery_type', profile.delivery_type)
        if delivery_type not in ('home', 'pickup'):
            delivery_type = 'home'
        address_text = (request.POST.get('address_text') or '').strip()
        pickup_point = (request.POST.get('pickup_point') or '').strip()
        lat = _parse_float(request.POST.get('latitude'))
        lng = _parse_float(request.POST.get('longitude'))

        request.user.first_name = first_name
        request.user.email = email
        request.user.save(update_fields=['first_name', 'email'])

        if phone != profile.phone:
            profile.is_phone_verified = False
        profile.phone = phone
        profile.delivery_type = delivery_type
        profile.address_text = address_text
        profile.pickup_point = pickup_point
        if lat is not None and lng is not None:
            profile.latitude = lat
            profile.longitude = lng
        profile.save()

        messages.success(request, "Profil ma'lumotlari muvaffaqiyatli saqlandi!")
        return redirect('shop:profile')

    orders = request.user.orders.prefetch_related('items').all()
    return render(request, 'shop/profile.html', {
        'profile': profile,
        'orders': orders,
        'pickup_points': PICKUP_POINTS,
        'payment_labels': PAYMENT_METHOD_LABELS,
    })
