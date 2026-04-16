"""
Transaction and supply chain event models.
"""
from django.db import models
from djongo import models as djongo_models
from apps.users.models import User

STATUS_CHOICES = [
    ('CREATED', 'Created'),
    ('IN_TRANSIT', 'In Transit'),
    ('AT_WAREHOUSE', 'At Warehouse'),
    ('AT_RETAIL', 'At Retail'),
    ('VERIFIED', 'Verified'),
    ('DISPUTED', 'Disputed'),
]


class SupplyChainEvent(models.Model):
    """
    Supply chain event model for tracking product movements.
    """
    _id = djongo_models.ObjectIdField()
    product_id = models.CharField(max_length=255)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='supply_chain_events')
    role = models.CharField(max_length=50, choices=[
        ('ADMIN', 'Administrator'),
        ('MANUFACTURER', 'Manufacturer'),
        ('DISTRIBUTOR', 'Distributor'),
        ('RETAILER', 'Retailer'),
        ('CUSTOMER', 'Customer'),
    ])
    location = models.CharField(max_length=255)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES)
    notes = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    blockchain_tx_hash = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'supply_chain_events'
        indexes = [
            models.Index(fields=['product_id']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['updated_by']),
        ]

    def __str__(self):
        return f"{self.product_id} - {self.status} at {self.location}"
