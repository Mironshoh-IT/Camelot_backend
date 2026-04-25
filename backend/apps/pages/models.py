from django.db import models


class SiteSettings(models.Model):
    hero_title = models.CharField(max_length=300)
    hero_subtitle = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="site/", blank=True, null=True)
    about_text = models.TextField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_address = models.CharField(max_length=300, blank=True)
    stats_students = models.PositiveIntegerField(default=0)
    stats_courses = models.PositiveIntegerField(default=0)
    stats_teachers = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Banner(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=400, blank=True)
    image = models.ImageField(upload_to="banners/")
    link_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
