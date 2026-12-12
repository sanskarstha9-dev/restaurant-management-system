from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('staff', views.StaffMemberViewSet, basename='staff')

urlpatterns = [
    path('public/profile/', views.PublicProfileView.as_view(), name='public-profile'),
    path('profile/', views.RestaurantProfileView.as_view(), name='profile'),
    path('staff/check-code/', views.CheckStaffCodeView.as_view(), name='check-staff-code'),
    path('', include(router.urls)),
]
