"""cars/urls.py"""
from django.urls import path
from .views import CarListCreateView, CarDetailView, SearchCarView, SearchByQRView

urlpatterns = [
    path('',         CarListCreateView.as_view()),
    path('<int:pk>/', CarDetailView.as_view()),
    path('search/',  SearchCarView.as_view()),
    path('search-qr/', SearchByQRView.as_view()),
]
