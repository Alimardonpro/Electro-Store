import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lesson_2.settings')
django.setup()

from django.db import connection, reset_queries
from shop.models import Product

def test_select_related():
    print("=" * 65)
    print("🔍 select_related() REAL TESTI (N+1 MUAMMOSI)")
    print("=" * 65)

    # -------------------------------------------------------------
    # 1. select_related ISHLATILMAGAN HOLAT
    # -------------------------------------------------------------
    reset_queries()
    products_no_opt = list(Product.objects.all())
    for p in products_no_opt:
        cat = p.category.name if p.category else "Kategoriyasiz"

    queries_count_no_opt = len(connection.queries)

    print("\n❌ 1-HOLAT: select_related('category') YO'Q")
    print(f"   • Mahsulotlar soni: {len(products_no_opt)} ta")
    print(f"   • Bazaga yuborilgan SQL so'rovlar: {queries_count_no_opt} ta!")
    print("   👉 Har bir mahsulot uchun alohida SELECT yuborildi (N+1 muammosi).")

    # -------------------------------------------------------------
    # 2. select_related('category') ISHLATILGAN HOLAT
    # -------------------------------------------------------------
    reset_queries()
    products_opt = list(Product.objects.select_related('category').all())
    for p in products_opt:
        cat = p.category.name if p.category else "Kategoriyasiz"

    queries_count_opt = len(connection.queries)

    print("\n✅ 2-HOLAT: select_related('category') BOR")
    print(f"   • Mahsulotlar soni: {len(products_opt)} ta")
    print(f"   • Bazaga yuborilgan SQL so'rovlar: {queries_count_opt} ta!")
    print("   👉 Mahsulot va uning kategoriyasi bitta SQL LEFT OUTER JOIN orqali olindi!")

    print("\n📊 BAJARILGAN YAGONA SQL SO'ROV:")
    print("   " + connection.queries[0]['sql'])
    print("\n" + "=" * 65)
    print(f"⚡ NATIJA: So'rovlar soni {queries_count_no_opt} tadan {queries_count_opt} taga qisqardi! ({queries_count_no_opt}x tezroq)")
    print("=" * 65)

if __name__ == '__main__':
    test_select_related()
