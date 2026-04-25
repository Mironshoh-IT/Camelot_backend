from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "is_free", "download_count", "created_at"]
    list_filter = ["is_free"]
    search_fields = ["title", "author"]
