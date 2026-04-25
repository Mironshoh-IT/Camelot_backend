from django.contrib import admin

from .models import TeacherProfile


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "specialization", "experience_years", "rating", "students_count", "is_featured"]
    list_filter = ["is_featured"]
    search_fields = ["user__first_name", "user__last_name", "specialization"]
