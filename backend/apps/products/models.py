"""
Product models for the supply chain application.
"""
import uuid
from django.db import models
from djongo import models as djongo_models
from apps.users.models import User


class Product(models.Model):
    """
    Product model for the supply chain system.
    """
    _id = djongo_models.ObjectIdField()
    product_id = models.CharField(max_length=255, unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=255)
    batch_number = models.CharField(max_length=255)
    manufacturer_id = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    qr_code_url = models.CharField(max_length=500, blank=True, null=True)
    blockchain_hash = models.CharField(max_length=500, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        indexes = [
            models.Index(fields=['product_id']),
            models.Index(fields=['manufacturer_id']),
            models.Index(fields=['batch_number']),
        ]

    def __str__(self):
        return f"{self.name} - {self.product_id}"
