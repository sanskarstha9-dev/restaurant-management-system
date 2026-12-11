from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

# The router makes the list/detail URLs for each ViewSet for us.
router = DefaultRouter()
router.register('menu/categories', views.CategoryViewSet, basename='category')
router.register('menu/items', views.MenuItemViewSet, basename='menuitem')

urlpatterns = [
    path('public/menu/', views.PublicMenuView.as_view(), name='public-menu'),
    path('', include(router.urls)),
]
