from rest_framework import serializers

from .models import TeacherProfile


class TeacherProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    avatar = serializers.ImageField(source="user.avatar", read_only=True)
    courses_count = serializers.SerializerMethodField()

    class Meta:
        model = TeacherProfile
        fields = [
            "id",
            "full_name",
            "avatar",
            "specialization",
            "experience_years",
            "rating",
            "students_count",
            "courses_count",
            "is_featured",
            "linkedin_url",
            "instagram_url",
        ]

    def get_courses_count(self, obj):
        return obj.user.courses_taught.filter(is_published=True).count()
