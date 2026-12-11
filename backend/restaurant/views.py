from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RestaurantProfile
from .serializers import PublicProfileSerializer


class PublicProfileView(APIView):
    """GET /api/public/profile/ - restaurant details for the home page (no login)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        profile = RestaurantProfile.load()
        return Response(PublicProfileSerializer(profile).data)
