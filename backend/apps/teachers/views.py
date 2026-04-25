from rest_framework import viewsets

from .models import TeacherProfile
from .serializers import TeacherProfileSerializer


class TeacherProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TeacherProfile.objects.select_related("user").all()
    serializer_class = TeacherProfileSerializer
