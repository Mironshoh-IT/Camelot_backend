from rest_framework import serializers

from .models import Answer, Question, Test, TestAttempt


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ["id", "text"]


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "text", "question_type", "order", "points", "answers"]


class TestListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Test
        fields = ["id", "title", "description", "duration_minutes", "pass_percentage"]


class TestDetailSerializer(TestListSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta(TestListSerializer.Meta):
        fields = TestListSerializer.Meta.fields + ["questions"]


class TestAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestAttempt
        fields = ["id", "student", "test", "score", "is_passed", "started_at", "finished_at", "answers_data"]
        read_only_fields = ["score", "is_passed", "started_at", "finished_at"]
