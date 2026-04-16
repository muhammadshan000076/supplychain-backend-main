"""
Serializers for product management.
"""
from rest_framework import serializers
from apps.products.models import Product


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product model."""
    manufacturer_name = serializers.CharField(source='manufacturer_id.name', read_only=True)

    class Meta:
        model = Product
        fields = [
            'product_id',
            'name',
            'batch_number',
            'manufacturer_id',
            'manufacturer_name',
            'qr_code_url',
            'blockchain_hash',
            'created_at',
        ]
        read_only_fields = ['product_id', 'qr_code_url', 'blockchain_hash', 'created_at']


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new products."""

    class Meta:
        model = Product
        fields = ['name', 'batch_number']

    def validate(self, data):
        """Validate product data."""
        if not data.get('name') or not data.get('batch_number'):
            raise serializers.ValidationError('Name and batch number are required.')
        return data


class ProductDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for product information."""
    manufacturer_name = serializers.CharField(source='manufacturer_id.name', read_only=True)
    manufacturer_email = serializers.CharField(source='manufacturer_id.email', read_only=True)

    class Meta:
        model = Product
        fields = [
            'product_id',
            'name',
            'batch_number',
            'manufacturer_id',
            'manufacturer_name',
            'manufacturer_email',
            'qr_code_url',
            'blockchain_hash',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields
