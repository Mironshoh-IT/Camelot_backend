from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Test, TestAttempt
from .serializers import TestDetailSerializer, TestListSerializer


class TestViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Test.objects.filter(is_published=True).prefetch_related("questions__answers")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return TestDetailSerializer
        return TestListSerializer

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def submit(self, request, pk=None):
        test = self.get_object()
        student = request.user
        answers_data = request.data.get("answers", {})

        attempts_count = TestAttempt.objects.filter(student=student, test=test).count()
        if attempts_count >= test.max_attempts:
            return Response({"detail": "Maksimal urinishlar soni tugadi."}, status=status.HTTP_403_FORBIDDEN)

        total_points = 0
        earned_points = 0
        for question in test.questions.prefetch_related("answers"):
            total_points += question.points
            correct_ids = set(question.answers.filter(is_correct=True).values_list("id", flat=True))
            submitted_ids = set(answers_data.get(str(question.id), []))
            if correct_ids == submitted_ids:
                earned_points += question.points

        score = (earned_points / total_points * 100) if total_points > 0 else 0
        is_passed = score >= test.pass_percentage

        attempt = TestAttempt.objects.create(
            student=student,
            test=test,
            score=score,
            is_passed=is_passed,
            finished_at=timezone.now(),
            answers_data=answers_data,
        )

        return Response({"score": score, "is_passed": is_passed, "attempt_id": attempt.id}, status=status.HTTP_201_CREATED)
