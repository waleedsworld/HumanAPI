"""
End-to-end-ish API tests. They hit the real DRF router the same way a client
would, so they catch routing regressions (like the old doubled `/api/api/` bug)
as well as serializer/model wiring.
"""
from rest_framework import status
from rest_framework.test import APITestCase

from ..models import (
    Course,
    CourseEnrollment,
    JobSkillApplication,
    Quiz,
    QuizSubmission,
    SkillPath,
    UserProfile,
)


class RoutingTests(APITestCase):
    def test_api_root_lists_resources(self):
        """The router root lives at /api/ (not /api/api/)."""
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("user-profiles", response.json())

    def test_old_double_prefix_is_gone(self):
        """The historical /api/api/ path must 404 now that the bug is fixed."""
        response = self.client.get("/api/api/user-profiles/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_landing_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["name"], "HumanAPI")


class UserProfileTests(APITestCase):
    url = "/api/user-profiles/"

    def test_create_and_list(self):
        payload = {
            "name": "John Doe",
            "english_language_knowledge": True,
            "basic_computing_knowledge": True,
        }
        create = self.client.post(self.url, payload, format="json")
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)

        listing = self.client.get(self.url)
        self.assertEqual(listing.status_code, status.HTTP_200_OK)
        body = listing.json()
        # Responses are paginated -> {count, next, previous, results}.
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["results"][0]["name"], "John Doe")

    def test_search(self):
        UserProfile.objects.create(name="Ada Lovelace")
        UserProfile.objects.create(name="Alan Turing")
        response = self.client.get(self.url, {"search": "Ada"})
        self.assertEqual(response.json()["count"], 1)

    def test_filter_boolean(self):
        UserProfile.objects.create(name="Speaks English", english_language_knowledge=True)
        UserProfile.objects.create(name="Does Not", english_language_knowledge=False)
        response = self.client.get(self.url, {"english_language_knowledge": "true"})
        self.assertEqual(response.json()["count"], 1)


class CourseTests(APITestCase):
    url = "/api/courses/"

    def test_crud_lifecycle(self):
        created = self.client.post(
            self.url,
            {
                "name": "Python Basics",
                "description": "Intro course",
                "difficulty_level": "basic",
                "content": "Lesson one",
            },
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        course_id = created.json()["id"]

        detail = f"{self.url}{course_id}/"
        patched = self.client.patch(detail, {"difficulty_level": "advanced"}, format="json")
        self.assertEqual(patched.status_code, status.HTTP_200_OK)
        self.assertEqual(patched.json()["difficulty_level"], "advanced")

        deleted = self.client.delete(detail)
        self.assertEqual(deleted.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Course.objects.count(), 0)


class QuizSubmitActionTests(APITestCase):
    """Covers the auto-grading `submit` action on the Quiz endpoint."""

    def setUp(self):
        self.user = UserProfile.objects.create(name="Grace Hopper")
        self.course = Course.objects.create(
            name="Logic 101", description="d", content="c"
        )
        self.quiz = Quiz.objects.create(
            course=self.course,
            question_text="2 + 2 = ?",
            answer_choices=["3", "4", "5"],
            correct_answer="4",
        )
        self.url = f"/api/quizzes/{self.quiz.id}/submit/"

    def test_correct_answer_scores_full_marks(self):
        response = self.client.post(
            self.url,
            {"user": self.user.id, "submitted_answers": ["4"]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["score"], 100)
        self.assertEqual(QuizSubmission.objects.count(), 1)

    def test_wrong_answer_scores_zero_with_feedback(self):
        response = self.client.post(
            self.url,
            {"user": self.user.id, "submitted_answers": ["5"]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["score"], 0)
        self.assertIn("Expected", body["feedback"])

    def test_bare_answer_is_accepted_and_matched_case_insensitively(self):
        # A single non-list answer with different casing/whitespace still grades.
        response = self.client.post(
            self.url,
            {"user": self.user.id, "submitted_answers": "  4  "},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()["score"], 100)


class UserSummaryActionTests(APITestCase):
    """Covers the aggregated `summary` action on the UserProfile endpoint."""

    def test_summary_rolls_up_user_activity(self):
        user = UserProfile.objects.create(name="Katherine Johnson")
        course = Course.objects.create(name="Orbits", description="d", content="c")
        CourseEnrollment.objects.create(
            user=user, course=course, progress=80, is_completed=True
        )
        SkillPath.objects.create(
            user=user, path_name="Math", path_description="d", is_completed=True
        )
        quiz = Quiz.objects.create(
            course=course, question_text="q", answer_choices=["a"], correct_answer="a"
        )
        QuizSubmission.objects.create(
            user=user, quiz=quiz, submitted_answers=["a"], score=90
        )
        JobSkillApplication.objects.create(
            user=user, job_title="Analyst", job_description="d", task_submitted=True
        )

        response = self.client.get(f"/api/user-profiles/{user.id}/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["courses"]["completed"], 1)
        self.assertEqual(body["courses"]["average_progress"], 80.0)
        self.assertEqual(body["skill_paths"]["completed"], 1)
        self.assertEqual(body["quizzes"]["average_score"], 90.0)
        self.assertEqual(body["job_applications"]["tasks_submitted"], 1)

    def test_summary_handles_user_with_no_activity(self):
        user = UserProfile.objects.create(name="Empty")
        response = self.client.get(f"/api/user-profiles/{user.id}/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["courses"]["enrolled"], 0)
        self.assertIsNone(body["quizzes"]["average_score"])
