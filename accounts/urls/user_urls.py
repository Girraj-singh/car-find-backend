"""accounts/urls/user_urls.py - Updated: removed blocks/flats endpoints"""
from django.urls import path
from accounts.views.user_views import (
    ProfileView, MobileListCreateView, MobileDetailView, ChangePasswordView
)

urlpatterns = [
    path('profile/',              ProfileView.as_view()),
    path('mobiles/',              MobileListCreateView.as_view()),
    path('mobiles/<int:pk>/',     MobileDetailView.as_view()),
    path('change-password/',      ChangePasswordView.as_view()),
]
