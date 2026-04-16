"""
URL configuration for transactions app.
"""
from django.urls import path
from apps.transactions import views

urlpatterns = [
    path('products', views.products_report, name='products_report'),
    path('transactions', views.transactions_report, name='transactions_report'),
]
