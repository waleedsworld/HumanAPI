from rest_framework import viewsets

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
