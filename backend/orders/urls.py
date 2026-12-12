from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('tables', views.DiningTableViewSet, basename='table')
router.register('orders', views.OrderViewSet, basename='order')
router.register('order-items', views.OrderItemViewSet, basename='order-item')

urlpatterns = [
    path('', include(router.urls)),
]
