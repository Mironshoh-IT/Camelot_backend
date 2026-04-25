from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SiteSettings
from .serializers import SiteSettingsSerializer


class HomePageView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        site_settings, _ = SiteSettings.objects.get_or_create(pk=1, defaults={"hero_title": "Camelot"})
        serializer = SiteSettingsSerializer(site_settings, context={"request": request})
        return Response(serializer.data)
