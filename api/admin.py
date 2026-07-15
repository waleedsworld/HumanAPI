from django.contrib import admin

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


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "english_language_knowledge", "basic_computing_knowledge", "created_at")
    list_filter = ("english_language_knowledge", "basic_computing_knowledge")
    search_fields = ("name",)


@admin.register(SkillPath)
class SkillPathAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "path_name", "is_completed", "created_at")
    list_filter = ("is_completed",)
    search_fields = ("path_name", "user__name")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "difficulty_level", "created_at")
    list_filter = ("difficulty_level",)
    search_fields = ("name",)


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "course", "progress", "is_completed", "start_date")
    list_filter = ("is_completed",)
    search_fields = ("user__name", "course__name")


@admin.register(JobSkillApplication)
class JobSkillApplicationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "job_title", "task_submitted", "applied_on")
    list_filter = ("task_submitted",)
    search_fields = ("job_title", "user__name")


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("id", "course", "correct_answer", "created_at")
    search_fields = ("question_text", "course__name")


@admin.register(QuizSubmission)
class QuizSubmissionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "quiz", "score")
    search_fields = ("user__name",)


@admin.register(RealTimeInteraction)
class RealTimeInteractionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "interaction_type", "timestamp")
    list_filter = ("interaction_type",)
    search_fields = ("user__name",)


@admin.register(SystemConfiguration)
class SystemConfigurationAdmin(admin.ModelAdmin):
    list_display = ("id", "config_name", "last_updated")
    search_fields = ("config_name",)
