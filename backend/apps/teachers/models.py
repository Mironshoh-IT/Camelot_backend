from django.db import models

from apps.users.models import User


class TeacherProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
        limit_choices_to={"role": "teacher"},
    )
    specialization = models.CharField(max_length=200)
    experience_years = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    students_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.specialization}"
