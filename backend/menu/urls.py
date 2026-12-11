from django.urls import path

from . import views

urlpatterns = [
    path('public/menu/', views.PublicMenuView.as_view(), name='public-menu'),
]
