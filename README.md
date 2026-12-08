# ElectroStore (TechMarket) — Elektronika Online Do'koni

Japan Digital University (JDU) Django amaliy loyihasi.

## 1. Loyiha Rejasi

### Mavzu
Zamonaviy elektronika va gadjetlar (smartfonlar, noutbuklar, quloqchinlar, planshetlar, aqlli soatlar va aksessuarlar) onlayn do'koni.

### Asosiy Modellar (`shop/models.py`)
1. **`Category`** — Mahsulot kategoriyalari:
   - `name` (`CharField`) — Kategoriya nomi
   - `description` (`TextField`) — Qisqa tavsif
2. **`Product`** — Asosiy mahsulot modeli (`Category` bilan `ForeignKey` orqali bog'langan):
   - `category` (`ForeignKey` -> `Category`)
   - `name` (`CharField`) — Mahsulot nomi
   - `price` (`DecimalField`) — Narxi
   - `stock` (`IntegerField`) — Ombordagi soni
   - `image` (`ImageField`) — Mahsulot rasmi
   - Metodlar: `__str__()`, `is_in_stock()`

### Sahifalar va Yo'nalishlar (`shop/urls.py`, `lesson_2/urls.py`)
- `/` va `/products/` — Mahsulotlar katalogi (FBV, `select_related('category')` + kategoriya filtri)
- `/cbv/` — Mahsulotlar katalogi (`ListView` CBV)
- `/products/<id>/` — Mahsulot batafsil sahifasi (`Detail` view)
- `/products/create/` — Yangi mahsulot qo'shish formasi (`@login_required` bilan himoyalangan)
- `/about/` — Loyiha, JDU hamkorligi va media taqdimoti (`{% static %}` bilan)
- `/register/`, `/login/`, `/logout/` — Foydalanuvchi autentifikatsiyasi
- `/api/shop/` va `/api/shop/<id>/` — Django REST Framework API (`ProductSerializer`, `ProductViewSet`)
- `/admin/` — Django Admin boshqaruv paneli

### Foydalanuvchi Rollari
1. **Mehmon (Anonymous User):**
   - Katalog va mahsulot batafsil sahifalarini ko'radi, kategoriyalar bo'yicha filtrlaydi.
   - Ro'yxatdan o'tishi (`/register/`) yoki tizimga kirishi (`/login/`) mumkin.
2. **Ro'yxatdan o'tgan foydalanuvchi (Authenticated User):**
   - `@login_required` bilan himoyalangan `/products/create/` sahifasi orqali yangi mahsulot qo'shishi mumkin.
3. **Administrator (`is_staff` / `is_superuser`):**
   - `/admin/` paneli orqali barcha mahsulotlar, kategoriyalar va foydalanuvchilarni boshqaradi.

---

## 2. Loyihani Ishga Tushirish

```bash
source myvenv/bin/activate
cd lesson
python manage.py migrate
python manage.py runserver
```

## 3. Testlarni Ishga Tushirish (`pytest`)

```bash
cd lesson
pytest -v
```
