"""
URL configuration for users app.
"""
from django.urls import path
from apps.users import views

urlpatterns = [
    path('register', views.register, name='register'),
    path('login', views.login, name='login'),
    path('profile', views.profile, name='profile'),
]
