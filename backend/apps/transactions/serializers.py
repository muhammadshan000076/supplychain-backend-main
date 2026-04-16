"""
Serializers for supply chain events and reporting.
"""
from rest_framework import serializers
from apps.transactions.models import SupplyChainEvent


class SupplyChainEventSerializer(serializers.ModelSerializer):
    """Serializer for supply chain events."""
    updated_by_name = serializers.CharField(source='updated_by.name', read_only=True)

    class Meta:
        model = SupplyChainEvent
        fields = [
            'product_id',
            'updated_by',
            'updated_by_name',
            'role',
            'location',
            'status',
            'notes',
            'timestamp',
            'blockchain_tx_hash',
        ]
        read_only_fields = ['timestamp', 'blockchain_tx_hash']


class SupplyChainEventCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating supply chain events."""

    class Meta:
        model = SupplyChainEvent
        fields = ['status', 'location', 'notes']

    def validate(self, data):
        """Validate event data."""
        if not data.get('status') or not data.get('location'):
            raise serializers.ValidationError('Status and location are required.')
        return data


class ProductHistorySerializer(serializers.Serializer):
    """Serializer for product history response."""
    product_id = serializers.CharField()
    events = SupplyChainEventSerializer(many=True)
