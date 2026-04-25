from rest_framework import serializers

from .models import Banner, SiteSettings


class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ["id", "title", "subtitle", "image", "link_url", "order"]


class SiteSettingsSerializer(serializers.ModelSerializer):
    banners = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = [
            "hero_title",
            "hero_subtitle",
            "hero_image",
            "about_text",
            "contact_phone",
            "contact_email",
            "contact_address",
            "stats_students",
            "stats_courses",
            "stats_teachers",
            "banners",
        ]

    def get_banners(self, obj):
        banners = Banner.objects.filter(is_active=True)
        return BannerSerializer(banners, many=True, context=self.context).data
