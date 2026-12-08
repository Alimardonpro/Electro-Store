from rest_framework import serializers
from shop.models import Product


class ProductSerializer(serializers.ModelSerializer):
    """
    4-topshiriq: Product modeli uchun ModelSerializer
    """
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'category', 'category_name', 'price', 'stock', 'sold_count', 'image']
