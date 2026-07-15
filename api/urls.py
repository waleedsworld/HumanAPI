from rest_framework.routers import DefaultRouter

from .views import (
    UserProfileViewSet,
    SkillPathViewSet,
    CourseViewSet,
    CourseEnrollmentViewSet,
    JobSkillApplicationViewSet,
    QuizViewSet,
    QuizSubmissionViewSet,
    RealTimeInteractionViewSet,
    SystemConfigurationViewSet,
)

router = DefaultRouter()
router.register(r"user-profiles", UserProfileViewSet)
router.register(r"skill-paths", SkillPathViewSet)
router.register(r"courses", CourseViewSet)
router.register(r"course-enrollments", CourseEnrollmentViewSet)
router.register(r"job-skill-applications", JobSkillApplicationViewSet)
router.register(r"quizzes", QuizViewSet)
router.register(r"quiz-submissions", QuizSubmissionViewSet)
router.register(r"real-time-interactions", RealTimeInteractionViewSet)
router.register(r"system-configurations", SystemConfigurationViewSet)

# The project urlconf already mounts this module under `api/`, so the router
# lives at the root here -> endpoints resolve to `/api/<resource>/` (not the old
# doubled-up `/api/api/<resource>/`).
urlpatterns = router.urls
