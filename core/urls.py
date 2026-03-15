"""core/urls.py"""
from django.urls import path
from .views import (
    AdminStatsView, AdminUserListView, AdminUserDetailView,
    AdminSuspendUserView, AdminActivateUserView,
    AdminCarListView, AdminLogsView
)

urlpatterns = [
    path('stats/',               AdminStatsView.as_view()),
    path('users/',               AdminUserListView.as_view()),
    path('users/<int:pk>/',      AdminUserDetailView.as_view()),
    path('users/<int:pk>/suspend/',  AdminSuspendUserView.as_view()),
    path('users/<int:pk>/activate/', AdminActivateUserView.as_view()),
    path('cars/',                AdminCarListView.as_view()),
    path('cars/<int:pk>/',       AdminCarListView.as_view()),
    path('logs/',                AdminLogsView.as_view()),
]
