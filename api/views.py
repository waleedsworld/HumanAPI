from django.db.models import Avg
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    UserProfile,
    SkillPath,
    Course,
    CourseEnrollment,
    JobSkillApplication,
    Quiz,
    QuizSubmission,
    RealTimeInteraction,
    SystemConfiguration,
)
from .serializers import (
    UserProfileSerializer,
    SkillPathSerializer,
    CourseSerializer,
    CourseEnrollmentSerializer,
    JobSkillApplicationSerializer,
    QuizSerializer,
    QuizSubmissionSerializer,
    QuizAnswerSerializer,
    RealTimeInteractionSerializer,
    SystemConfigurationSerializer,
)

# Every viewset below inherits the project-wide filter backends (DjangoFilterBackend,
# SearchFilter, OrderingFilter) and pagination from settings.REST_FRAMEWORK. The
# per-viewset attributes just declare *which* fields each of those tools may touch.


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all().order_by("-created_at")
    serializer_class = UserProfileSerializer
    filterset_fields = ["english_language_knowledge", "basic_computing_knowledge"]
    search_fields = ["name"]
    ordering_fields = ["created_at", "updated_at", "name"]

    @action(detail=True, methods=["get"])
    def summary(self, request, pk=None):
        """Return a rolled-up learning snapshot for a single user.

        Aggregates the data scattered across enrollments, skill paths, quiz
        submissions and job applications into one read-only dashboard payload,
        so clients don't have to fan out to several endpoints and stitch the
        numbers together themselves. Reached at
        ``GET /api/user-profiles/{pk}/summary/``.
        """
        user = self.get_object()

        enrollments = CourseEnrollment.objects.filter(user=user)
        submissions = QuizSubmission.objects.filter(user=user)
        skill_paths = SkillPath.objects.filter(user=user)
        applications = JobSkillApplication.objects.filter(user=user)

        average_progress = enrollments.aggregate(v=Avg("progress"))["v"]
        average_quiz_score = submissions.aggregate(v=Avg("score"))["v"]

        return Response(
            {
                "user_id": user.id,
                "name": user.name,
                "courses": {
                    "enrolled": enrollments.count(),
                    "completed": enrollments.filter(is_completed=True).count(),
                    "average_progress": round(average_progress, 1) if average_progress is not None else None,
                },
                "skill_paths": {
                    "total": skill_paths.count(),
                    "completed": skill_paths.filter(is_completed=True).count(),
                },
                "quizzes": {
                    "attempted": submissions.count(),
                    "average_score": round(average_quiz_score, 1) if average_quiz_score is not None else None,
                },
                "job_applications": {
                    "total": applications.count(),
                    "tasks_submitted": applications.filter(task_submitted=True).count(),
                },
            }
        )


class SkillPathViewSet(viewsets.ModelViewSet):
    queryset = SkillPath.objects.all().order_by("-created_at")
    serializer_class = SkillPathSerializer
    filterset_fields = ["user", "is_completed"]
    search_fields = ["path_name", "path_description"]
    ordering_fields = ["created_at", "updated_at"]


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by("-created_at")
    serializer_class = CourseSerializer
    filterset_fields = ["difficulty_level"]
    search_fields = ["name", "description"]
    ordering_fields = ["created_at", "name"]


class CourseEnrollmentViewSet(viewsets.ModelViewSet):
    queryset = CourseEnrollment.objects.all().order_by("-start_date")
    serializer_class = CourseEnrollmentSerializer
    filterset_fields = ["user", "course", "is_completed"]
    ordering_fields = ["start_date", "progress"]


class JobSkillApplicationViewSet(viewsets.ModelViewSet):
    queryset = JobSkillApplication.objects.all().order_by("-applied_on")
    serializer_class = JobSkillApplicationSerializer
    filterset_fields = ["user", "task_submitted"]
    search_fields = ["job_title", "job_description"]
    ordering_fields = ["applied_on"]


class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.all().order_by("-created_at")
    serializer_class = QuizSerializer
    filterset_fields = ["course"]
    search_fields = ["question_text"]
    ordering_fields = ["created_at"]

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Answer a quiz and get it graded automatically.

        Accepts ``{"user": <id>, "submitted_answers": [...]}`` and persists a
        QuizSubmission whose score/feedback are derived server-side from the
        quiz's ``correct_answer`` (see ``Quiz.grade``). This spares clients from
        posting a pre-computed — and therefore forgeable — score. Reached at
        ``POST /api/quizzes/{pk}/submit/``.
        """
        quiz = self.get_object()
        payload = QuizAnswerSerializer(data=request.data)
        payload.is_valid(raise_exception=True)

        answers = payload.validated_data["submitted_answers"]
        score, is_correct = quiz.grade(answers)
        feedback = "Correct answer." if is_correct else f"Incorrect. Expected: {quiz.correct_answer}."

        submission = QuizSubmission.objects.create(
            user=payload.validated_data["user"],
            quiz=quiz,
            submitted_answers=answers,
            score=score,
            feedback=feedback,
        )
        return Response(
            QuizSubmissionSerializer(submission).data,
            status=status.HTTP_201_CREATED,
        )


class QuizSubmissionViewSet(viewsets.ModelViewSet):
    queryset = QuizSubmission.objects.all().order_by("-id")
    serializer_class = QuizSubmissionSerializer
    filterset_fields = ["user", "quiz"]
    ordering_fields = ["score", "id"]


class RealTimeInteractionViewSet(viewsets.ModelViewSet):
    queryset = RealTimeInteraction.objects.all().order_by("-timestamp")
    serializer_class = RealTimeInteractionSerializer
    filterset_fields = ["user", "interaction_type"]
    ordering_fields = ["timestamp"]


class SystemConfigurationViewSet(viewsets.ModelViewSet):
    queryset = SystemConfiguration.objects.all().order_by("config_name")
    serializer_class = SystemConfigurationSerializer
    search_fields = ["config_name", "config_value"]
    ordering_fields = ["last_updated", "config_name"]
