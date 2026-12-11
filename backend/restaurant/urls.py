from django.urls import path

from . import views

urlpatterns = [
    path('public/profile/', views.PublicProfileView.as_view(), name='public-profile'),
]
