import json
import os
import urllib.request
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from shop.models import Category, Product


class Command(BaseCommand):
    help = "Tashqi DummyJSON REST API orqali yangi elektronika mahsulotlari, kategoriyalar va rasmlarni yuklab oladi."

    HEADERS = {"User-Agent": "Mozilla/5.0"}

    def fetch_json(self, url):
        req = urllib.request.Request(url, headers=self.HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def download_image(self, img_url, filename):
        media_dir = Path(settings.MEDIA_ROOT) / "products"
        media_dir.mkdir(parents=True, exist_ok=True)
        dest = media_dir / filename
        if not dest.exists():
            req = urllib.request.Request(img_url, headers=self.HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                dest.write_bytes(resp.read())
        return f"products/{filename}"

    def handle(self, *args, **options):
        self.stdout.write("🌐 Tashqi API (dummyjson.com) dan mahsulotlar yuklanmoqda...")

        # Yangi va mavjud kategoriyalarni tayyorlash (8 xil gadjet turi)
        category_defs = {
            "Smartfonlar": "Apple iPhone, Samsung Galaxy, Xiaomi, Oppo va zamonaviy smartfonlar",
            "Quloqchinlar va AirPods": "Apple AirPods, AirPods Max, Sony va simsiz quloqchinlar",
            "Noutbuklar va MacBook": "Apple MacBook Pro, Asus Zenbook, Dell XPS va noutbuklar",
            "Planshetlar (iPad)": "Apple iPad Pro, iPad Mini, Samsung Galaxy Tab planshetlari",
            "Aqlli soatlar (Smart Watch)": "Apple Watch, Samsung Galaxy Watch, Garmin va aqlli soatlar",
            "Smart Home va Karnaylar": "Apple HomePod, Amazon Echo, aqlli uy qurilmalari va karnaylar",
            "Kameralar va Foto-Video": "Raqamli kameralar, studiya chiroqlari, monopod va foto-video texnika",
            "Aksessuarlar va Quvvatlagichlar": "MagSafe, tezkor zaryadlovchilar, g'iloflar va kompyuter aksessuarlari",
        }

        cats = {}
        for name, desc in category_defs.items():
            cat, _ = Category.objects.get_or_create(name=name, defaults={"description": desc})
            cats[name] = cat

        # DummyJSON endpointlari va ularni mos kategoriyalarga ajratish
        api_sources = [
            ("https://dummyjson.com/products/category/smartphones?limit=20", "Smartfonlar"),
            ("https://dummyjson.com/products/category/laptops?limit=10", "Noutbuklar va MacBook"),
            ("https://dummyjson.com/products/category/tablets?limit=10", "Planshetlar (iPad)"),
            ("https://dummyjson.com/products/category/mobile-accessories?limit=20", None),
        ]

        created_count = 0
        updated_count = 0

        for url, default_cat_name in api_sources:
            data = self.fetch_json(url)
            for item in data.get("products", []):
                title = item["title"]
                title_low = title.lower()

                # Smart kategoriya taqsimoti (mobile-accessories ichidagi turlarni ajratish)
                if default_cat_name:
                    cat_name = default_cat_name
                elif any(k in title_low for k in ("airpod", "earphone", "headphone", "buds")):
                    cat_name = "Quloqchinlar va AirPods"
                elif "watch" in title_low:
                    cat_name = "Aqlli soatlar (Smart Watch)"
                elif any(k in title_low for k in ("echo", "homepod", "speaker")):
                    cat_name = "Smart Home va Karnaylar"
                elif any(k in title_low for k in ("camera", "selfie", "monopod", "lamp")):
                    cat_name = "Kameralar va Foto-Video"
                else:
                    cat_name = "Aksessuarlar va Quvvatlagichlar"

                # USD narxini so'mga o'girish (taxminan 12,800 so'm kursda)
                uzs_price = round((float(item["price"]) * 12800) / 10000) * 10000
                uzs_price = max(uzs_price, 150000)
                price_dec = Decimal(f"{uzs_price:.2f}")
                stock_val = max(int(item.get("stock", 5)), 1)

                thumb_url = item.get("thumbnail")
                ext = ".webp" if thumb_url and ".webp" in thumb_url else ".jpg"
                filename = f"api_{slugify(title)}{ext}"
                img_path = self.download_image(thumb_url, filename) if thumb_url else None

                obj, created = Product.objects.update_or_create(
                    name=title,
                    defaults={
                        "category": cats[cat_name],
                        "price": price_dec,
                        "stock": stock_val,
                        "image": img_path,
                    },
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        # Yangi qo'shilgan Smart Home va Kameralar bo'limlarida ham kamida 6-7 tadan mahsulot bo'lishi uchun
        extra_catalog = {
            "Smart Home va Karnaylar": [
                ("Apple HomePod (2-avlod)", Decimal("4150000.00"), 7, "https://images.unsplash.com/photo-1543512214-318c7553f230?auto=format&fit=crop&w=800&q=80"),
                ("JBL Charge 5 Bluetooth Karnay", Decimal("2150000.00"), 12, "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=800&q=80"),
                ("Marshall Stanmore III Karnay", Decimal("4850000.00"), 5, "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=800&q=80"),
                ("Google Nest Hub (2nd Gen)", Decimal("1350000.00"), 9, "https://images.unsplash.com/photo-1558089687-f282ffcbc126?auto=format&fit=crop&w=800&q=80"),
                ("Xiaomi Smart Speaker IR Control", Decimal("650000.00"), 15, "https://images.unsplash.com/photo-1589003077984-894e133dabab?auto=format&fit=crop&w=800&q=80"),
            ],
            "Kameralar va Foto-Video": [
                ("Sony Alpha A7 IV Mirrorless", Decimal("29500000.00"), 3, "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=800&q=80"),
                ("Canon EOS R6 Mark II", Decimal("27800000.00"), 4, "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?auto=format&fit=crop&w=800&q=80"),
                ("DJI Osmo Pocket 3 Creator Combo", Decimal("8450000.00"), 6, "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?auto=format&fit=crop&w=800&q=80"),
                ("GoPro HERO13 Black Action", Decimal("5650000.00"), 10, "https://images.unsplash.com/photo-1564466809058-bf4114d55352?auto=format&fit=crop&w=800&q=80"),
            ],
        }

        for cat_name, items in extra_catalog.items():
            for title, price_dec, stock_val, img_url in items:
                filename = f"api_{slugify(title)}.jpg"
                img_path = self.download_image(img_url, filename)
                obj, created = Product.objects.update_or_create(
                    name=title,
                    defaults={
                        "category": cats[cat_name],
                        "price": price_dec,
                        "stock": stock_val,
                        "image": img_path,
                    },
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ API import yakunlandi! Yangi qo'shildi: {created_count} ta, yangilandi: {updated_count} ta."
            )
        )
        for cat in Category.objects.all():
            self.stdout.write(f"  • {cat.name}: {cat.products.count()} ta mahsulot")
        self.stdout.write(self.style.SUCCESS(f"📦 Jami mahsulotlar: {Product.objects.count()} ta"))
