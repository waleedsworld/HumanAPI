"""
Model-level tests: field defaults and the human-readable ``__str__`` used all
over the admin and in log messages. These never touch the HTTP layer, so they
stay fast and pin down the model contract directly.
"""
from django.test import TestCase

from ..models import (
    Course,
    CourseEnrollment,
    JobSkillApplication,
    Quiz,
    QuizSubmission,
    RealTimeInteraction,
    SkillPath,
    SystemConfiguration,
    UserProfile,
)


class DefaultsTests(TestCase):
    def test_user_profile_boolean_defaults(self):
        user = UserProfile.objects.create(name="Grace Hopper")
        self.assertFalse(user.english_language_knowledge)
        self.assertFalse(user.basic_computing_knowledge)
        # auto_now_add / auto_now fields are populated on save.
        self.assertIsNotNone(user.created_at)
        self.assertIsNotNone(user.updated_at)

    def test_skill_path_defaults_incomplete(self):
        user = UserProfile.objects.create(name="Learner")
        path = SkillPath.objects.create(
            user=user, path_name="Frontend", path_description="HTML/CSS/JS"
        )
        self.assertFalse(path.is_completed)

    def test_course_default_difficulty_is_basic(self):
        course = Course.objects.create(
            name="Intro", description="d", content="c"
        )
        self.assertEqual(course.difficulty_level, "basic")

    def test_enrollment_progress_defaults_to_zero(self):
        user = UserProfile.objects.create(name="Learner")
        course = Course.objects.create(name="C", description="d", content="c")
        enrollment = CourseEnrollment.objects.create(user=user, course=course)
        self.assertEqual(enrollment.progress, 0)
        self.assertFalse(enrollment.is_completed)

    def test_job_application_defaults(self):
        user = UserProfile.objects.create(name="Applicant")
        app = JobSkillApplication.objects.create(
            user=user, job_title="Dev", job_description="Build things"
        )
        self.assertFalse(app.task_submitted)
        self.assertIsNone(app.submission)
        self.assertIsNone(app.feedback)

    def test_quiz_submission_score_defaults_to_zero(self):
        user = UserProfile.objects.create(name="Taker")
        course = Course.objects.create(name="C", description="d", content="c")
        quiz = Quiz.objects.create(
            course=course,
            question_text="2+2?",
            answer_choices=["3", "4"],
            correct_answer="4",
        )
        submission = QuizSubmission.objects.create(
            user=user, quiz=quiz, submitted_answers=["4"]
        )
        self.assertEqual(submission.score, 0)

    def test_interaction_default_type_is_text(self):
        user = UserProfile.objects.create(name="Chatter")
        interaction = RealTimeInteraction.objects.create(
            user=user, interaction_data="hello"
        )
        self.assertEqual(interaction.interaction_type, "text")


class StrTests(TestCase):
    def setUp(self):
        self.user = UserProfile.objects.create(name="Alan Turing")
        self.course = Course.objects.create(
            name="Computability", description="d", content="c"
        )

    def test_user_profile_str(self):
        self.assertEqual(str(self.user), "Alan Turing")

    def test_skill_path_str(self):
        path = SkillPath.objects.create(
            user=self.user, path_name="Math", path_description="d"
        )
        self.assertEqual(str(path), "Alan Turing - Math")

    def test_course_str(self):
        self.assertEqual(str(self.course), "Computability")

    def test_enrollment_str(self):
        enrollment = CourseEnrollment.objects.create(
            user=self.user, course=self.course
        )
        self.assertEqual(str(enrollment), "Alan Turing - Computability")

    def test_job_application_str(self):
        app = JobSkillApplication.objects.create(
            user=self.user, job_title="Cryptographer", job_description="d"
        )
        self.assertEqual(str(app), "Alan Turing - Cryptographer")

    def test_quiz_str(self):
        quiz = Quiz.objects.create(
            course=self.course,
            question_text="q",
            answer_choices=["a"],
            correct_answer="a",
        )
        self.assertEqual(str(quiz), "Quiz for Computability")

    def test_quiz_submission_str(self):
        quiz = Quiz.objects.create(
            course=self.course,
            question_text="q",
            answer_choices=["a"],
            correct_answer="a",
        )
        submission = QuizSubmission.objects.create(
            user=self.user, quiz=quiz, submitted_answers=["a"]
        )
        self.assertEqual(str(submission), "Alan Turing - Computability Quiz")

    def test_system_configuration_str(self):
        config = SystemConfiguration.objects.create(
            config_name="feature_flag", config_value="on"
        )
        self.assertEqual(str(config), "Config: feature_flag")
