from rest_framework import generics, permissions

from .models import Application
from .serializers import ApplicationCreateSerializer


class ApplicationCreateView(generics.CreateAPIView):
    queryset = Application.objects.all()
    serializer_class = ApplicationCreateSerializer
    permission_classes = [permissions.AllowAny]
