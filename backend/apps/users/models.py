"""
User models for the supply chain application.
"""
import bcrypt
from django.db import models
from djongo import models as djongo_models

ROLE_CHOICES = [
    ('ADMIN', 'Administrator'),
    ('MANUFACTURER', 'Manufacturer'),
    ('DISTRIBUTOR', 'Distributor'),
    ('RETAILER', 'Retailer'),
    ('CUSTOMER', 'Customer'),
]


class User(models.Model):
    """
    Custom User model for supply chain system.
    """
    _id = djongo_models.ObjectIdField()
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='CUSTOMER')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
        ]

    def set_password(self, raw_password):
        """Hash and set password."""
        salt = bcrypt.gensalt()
        self.password = bcrypt.hashpw(raw_password.encode('utf-8'), salt).decode('utf-8')
        self.save()

    def check_password(self, raw_password):
        """Check if provided password matches hashed password."""
        return bcrypt.checkpw(raw_password.encode('utf-8'), self.password.encode('utf-8'))

    def __str__(self):
        return f"{self.name} ({self.role})"
