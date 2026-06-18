"""
End-to-end-ish API tests. They hit the real DRF router the same way a client
would, so they catch routing regressions (like the old doubled `/api/api/` bug)
as well as serializer/model wiring.
"""
from rest_framework import status
from rest_framework.test import APITestCase

from ..models import Course, UserProfile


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
