from django.contrib import admin

from .models import Answer, Question, Test, TestAttempt


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 1


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "duration_minutes", "max_attempts", "pass_percentage", "is_published"]
    list_filter = ["is_published"]
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["test", "order", "question_type", "points"]
    inlines = [AnswerInline]


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ["student", "test", "score", "is_passed", "started_at", "finished_at"]
    list_filter = ["is_passed"]
