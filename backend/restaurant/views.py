from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsOwnerOrCashier, IsOwnerOrReadOnly

from .models import RestaurantProfile, StaffMember
from .serializers import PublicProfileSerializer, RestaurantProfileSerializer, StaffMemberSerializer


class PublicProfileView(APIView):
    """GET /api/public/profile/ - restaurant details for the home page (no login)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        profile = RestaurantProfile.load()
        return Response(PublicProfileSerializer(profile).data)


class RestaurantProfileView(APIView):
    """
    /api/profile/  GET - full profile and billing settings (any logged-in user,
                         e.g. the cashier needs the VAT rate)
                   PUT/PATCH - change it (owner only)
    """

    permission_classes = [IsOwnerOrReadOnly]

    def get(self, request):
        return Response(RestaurantProfileSerializer(RestaurantProfile.load()).data)

    def put(self, request):
        return self.update(request, partial=False)

    def patch(self, request):
        return self.update(request, partial=True)

    def update(self, request, partial):
        serializer = RestaurantProfileSerializer(
            RestaurantProfile.load(), data=request.data, partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class StaffMemberViewSet(viewsets.ModelViewSet):
    """
    /api/staff/       GET list, POST create {"name": "...", "code": "1234"}
    /api/staff/<id>/  GET, PATCH (new name, new code, or is_active)

    Owner and cashier only. There is no DELETE: staff who leave are
    deactivated, because old orders still point to them.
    """

    queryset = StaffMember.objects.select_related('created_by')
    serializer_class = StaffMemberSerializer
    permission_classes = [IsOwnerOrCashier]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
