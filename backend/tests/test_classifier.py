"""Synthetic cases for the local rules. No model key or external API needed."""
import unittest
from unittest.mock import patch

from app.services.ai.classifier import _fallback_classify, classify_request, settings


class RoutingTests(unittest.TestCase):
    def test_word_boundaries_and_intents(self):
        for message, label in [
            ("Placement", "Placement"),
            ("Library access", "General"),
            ("I have feedback", "General"),
            ("My AC is noisy.", "Hostel"),
            ("The hostel fan stopped", "Hostel"),
            ("I need my transcripts.", "Certificate"),
            ("Wrong fees", "Finance"),
            ("Missing  hall   ticket", "Examination"),
            ("My internship starts next month", "Placement"),
            ("Exam results", "Examination"),
        ]:
            with self.subTest(message=message):
                self.assertEqual(_fallback_classify(message).category, label)

    def test_priority_boundaries(self):
        for message, score, priority in [
            ("Fee refund", 0.65, "MEDIUM"),
            ("Urgent fee refund", 0.85, "HIGH"),
            ("Fee emergency", 0.90, "CRITICAL"),
            ("Urgent placement interview tomorrow", 0.99, "CRITICAL"),
        ]:
            with self.subTest(message=message):
                result = _fallback_classify(message)
                self.assertEqual((result.urgency_score, result.priority), (score, priority))


class NoKeyTests(unittest.IsolatedAsyncioTestCase):
    async def test_offline_path(self):
        with patch.object(settings, "GEMINI_API_KEY", None):
            result = await classify_request("placement")
        self.assertTrue(result.fallback_used)
        self.assertEqual(result.category, "Placement")
