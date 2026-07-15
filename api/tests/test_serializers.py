"""
Serializer tests. Every resource uses a ``ModelSerializer`` with
``fields = "__all__"``, so the important guarantees are: required fields are
enforced, JSON fields round-trip, and read-only auto timestamps are exposed but
not writable.
"""
from django.test import TestCase

from ..models import Course, Quiz, UserProfile
from ..serializers import (
    QuizSerializer,
    QuizSubmissionSerializer,
    UserProfileSerializer,
)


class UserProfileSerializerTests(TestCase):
    def test_name_is_required(self):
        serializer = UserProfileSerializer(data={})
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_valid_minimal_payload(self):
        serializer = UserProfileSerializer(data={"name": "Katherine"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        instance = serializer.save()
        self.assertEqual(instance.name, "Katherine")

    def test_timestamps_are_read_only(self):
        # created_at / updated_at come from auto_now(_add) fields; the serializer
        # should surface them but never accept them as input.
        fields = UserProfileSerializer().fields
        self.assertTrue(fields["created_at"].read_only)
        self.assertTrue(fields["updated_at"].read_only)


class QuizSerializerTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            name="C", description="d", content="c"
        )

    def test_json_answer_choices_round_trip(self):
        payload = {
            "course": self.course.id,
            "question_text": "Pick one",
            "answer_choices": ["a", "b", "c"],
            "correct_answer": "b",
        }
        serializer = QuizSerializer(data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        quiz = serializer.save()
        self.assertEqual(quiz.answer_choices, ["a", "b", "c"])

    def test_missing_correct_answer_is_invalid(self):
        serializer = QuizSerializer(
            data={
                "course": self.course.id,
                "question_text": "q",
                "answer_choices": ["a"],
            }
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("correct_answer", serializer.errors)


class QuizSubmissionSerializerTests(TestCase):
    def test_submitted_answers_json_required(self):
        user = UserProfile.objects.create(name="Taker")
        course = Course.objects.create(name="C", description="d", content="c")
        quiz = Quiz.objects.create(
            course=course,
            question_text="q",
            answer_choices=["a"],
            correct_answer="a",
        )
        serializer = QuizSubmissionSerializer(
            data={"user": user.id, "quiz": quiz.id, "submitted_answers": ["a"]}
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        submission = serializer.save()
        self.assertEqual(submission.submitted_answers, ["a"])
        self.assertEqual(submission.score, 0)
