"""accounts/urls/auth_urls.py"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.views.auth_views import (
    SendOTPView, VerifyOTPView, RegisterView,
    LoginView, LogoutView, ResendOTPView
)

urlpatterns = [
    path('send-otp/',   SendOTPView.as_view()),
    path('verify-otp/', VerifyOTPView.as_view()),
    path('resend-otp/', ResendOTPView.as_view()),
    path('register/',   RegisterView.as_view()),
    path('login/',      LoginView.as_view()),
    path('logout/',     LogoutView.as_view()),
    path('refresh/',    TokenRefreshView.as_view()),
]
