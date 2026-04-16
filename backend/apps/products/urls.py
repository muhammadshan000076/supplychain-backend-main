"""
URL configuration for products app.
"""
from django.urls import path
from apps.products import views

urlpatterns = [
    path('', views.list_products, name='list_products'),
    path('create', views.create_product, name='create_product'),
    path('<str:product_id>', views.get_product, name='get_product'),
    path('<str:product_id>/verify', views.verify_product, name='verify_product'),
]
