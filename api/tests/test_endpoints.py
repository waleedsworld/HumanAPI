"""
Endpoint tests for the resources not already exercised by ``test_routing`` plus
the cross-cutting DRF behaviours every viewset inherits (pagination, ordering,
filtering by foreign key). These drive the real router the way a client would.
"""
from rest_framework import status
from rest_framework.test import APITestCase

from ..models import (
    Course,
    Quiz,
    RealTimeInteraction,
    SystemConfiguration,
    UserProfile,
)


class SkillPathEndpointTests(APITestCase):
    url = "/api/skill-paths/"

    def setUp(self):
        self.user = UserProfile.objects.create(name="Learner")

    def test_create_and_filter_by_user(self):
        created = self.client.post(
            self.url,
            {
                "user": self.user.id,
                "path_name": "Backend",
                "path_description": "APIs and databases",
            },
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        other = UserProfile.objects.create(name="Other")
        response = self.client.get(self.url, {"user": other.id})
        self.assertEqual(response.json()["count"], 0)

        response = self.client.get(self.url, {"user": self.user.id})
        self.assertEqual(response.json()["count"], 1)


class CourseEnrollmentEndpointTests(APITestCase):
    url = "/api/course-enrollments/"

    def setUp(self):
        self.user = UserProfile.objects.create(name="Learner")
        self.course = Course.objects.create(
            name="C", description="d", content="c"
        )

    def test_create_and_ordering_by_progress(self):
        self.client.post(
            self.url,
            {"user": self.user.id, "course": self.course.id, "progress": 40},
            format="json",
        )
        second_course = Course.objects.create(
            name="C2", description="d", content="c"
        )
        self.client.post(
            self.url,
            {"user": self.user.id, "course": second_course.id, "progress": 10},
            format="json",
        )
        response = self.client.get(self.url, {"ordering": "progress"})
        results = response.json()["results"]
        self.assertEqual([r["progress"] for r in results], [10, 40])

    def test_filter_by_is_completed(self):
        self.client.post(
            self.url,
            {
                "user": self.user.id,
                "course": self.course.id,
                "is_completed": True,
            },
            format="json",
        )
        response = self.client.get(self.url, {"is_completed": "true"})
        self.assertEqual(response.json()["count"], 1)
        response = self.client.get(self.url, {"is_completed": "false"})
        self.assertEqual(response.json()["count"], 0)


class JobSkillApplicationEndpointTests(APITestCase):
    url = "/api/job-skill-applications/"

    def setUp(self):
        self.user = UserProfile.objects.create(name="Applicant")

    def test_create_and_search(self):
        self.client.post(
            self.url,
            {
                "user": self.user.id,
                "job_title": "Data Engineer",
                "job_description": "Pipelines",
            },
            format="json",
        )
        self.client.post(
            self.url,
            {
                "user": self.user.id,
                "job_title": "Frontend Dev",
                "job_description": "React",
            },
            format="json",
        )
        response = self.client.get(self.url, {"search": "Data"})
        self.assertEqual(response.json()["count"], 1)


class QuizEndpointTests(APITestCase):
    url = "/api/quizzes/"

    def setUp(self):
        self.course = Course.objects.create(
            name="C", description="d", content="c"
        )

    def test_create_with_json_choices_and_filter_by_course(self):
        created = self.client.post(
            self.url,
            {
                "course": self.course.id,
                "question_text": "What is 2+2?",
                "answer_choices": ["3", "4", "5"],
                "correct_answer": "4",
            },
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(created.json()["answer_choices"], ["3", "4", "5"])

        response = self.client.get(self.url, {"course": self.course.id})
        self.assertEqual(response.json()["count"], 1)


class QuizSubmissionEndpointTests(APITestCase):
    url = "/api/quiz-submissions/"

    def test_create_and_order_by_score(self):
        user = UserProfile.objects.create(name="Taker")
        course = Course.objects.create(name="C", description="d", content="c")
        quiz = Quiz.objects.create(
            course=course,
            question_text="q",
            answer_choices=["a"],
            correct_answer="a",
        )
        for score in (5, 1, 3):
            self.client.post(
                self.url,
                {
                    "user": user.id,
                    "quiz": quiz.id,
                    "submitted_answers": ["a"],
                    "score": score,
                },
                format="json",
            )
        response = self.client.get(self.url, {"ordering": "-score"})
        scores = [r["score"] for r in response.json()["results"]]
        self.assertEqual(scores, [5, 3, 1])


class RealTimeInteractionEndpointTests(APITestCase):
    url = "/api/real-time-interactions/"

    def test_create_and_filter_by_type(self):
        user = UserProfile.objects.create(name="Chatter")
        self.client.post(
            self.url,
            {
                "user": user.id,
                "interaction_type": "voice",
                "interaction_data": "audio-blob",
            },
            format="json",
        )
        RealTimeInteraction.objects.create(
            user=user, interaction_type="text", interaction_data="hi"
        )
        response = self.client.get(self.url, {"interaction_type": "voice"})
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["results"][0]["interaction_type"], "voice"
        )


class SystemConfigurationEndpointTests(APITestCase):
    url = "/api/system-configurations/"

    def test_crud_and_search(self):
        created = self.client.post(
            self.url,
            {"config_name": "max_retries", "config_value": "3"},
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        config_id = created.json()["id"]

        SystemConfiguration.objects.create(
            config_name="timeout", config_value="30"
        )
        response = self.client.get(self.url, {"search": "retries"})
        self.assertEqual(response.json()["count"], 1)

        deleted = self.client.delete(f"{self.url}{config_id}/")
        self.assertEqual(deleted.status_code, status.HTTP_204_NO_CONTENT)


class PaginationTests(APITestCase):
    url = "/api/user-profiles/"

    def test_page_size_capped_at_25(self):
        UserProfile.objects.bulk_create(
            [UserProfile(name=f"User {i}") for i in range(30)]
        )
        response = self.client.get(self.url)
        body = response.json()
        self.assertEqual(body["count"], 30)
        # PAGE_SIZE is 25 in settings.REST_FRAMEWORK.
        self.assertEqual(len(body["results"]), 25)
        self.assertIsNotNone(body["next"])

        page_two = self.client.get(self.url, {"page": 2})
        self.assertEqual(len(page_two.json()["results"]), 5)
