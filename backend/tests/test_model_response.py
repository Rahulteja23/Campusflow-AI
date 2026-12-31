"""Model integration tests using synthetic replies. No network or real key."""

import asyncio
import json
import unittest
from unittest.mock import patch

from app.services.ai import classifier

DECISION = {
    "intent": "Fee reimbursement",
    "category": "Finance",
    "department": "Finance",
    "priority": "HIGH",
    "urgency_score": 0.87,
    "sla_hours": 24,
    "required_documents": ["Receipt"],
    "required_action": "Check payment records",
    "confidence": 0.83,
}
VALID = json.dumps(DECISION)


class ResponseTests(unittest.TestCase):
    def test_valid_json_and_markdown(self):
        for text in (VALID, f"```json\n{VALID}\n```", f"```\n{VALID}\n```"):
            with self.subTest(text=text):
                result = classifier._parse_response(text)
                self.assertEqual(
                    result.model_dump(), {**DECISION, "fallback_used": False}
                )

    def test_all_fields_required(self):
        for key in DECISION:
            with self.subTest(field=key), self.assertRaises(ValueError):
                classifier._parse_response(
                    json.dumps({k: v for k, v in DECISION.items() if k != key})
                )

    def test_invalid_fields(self):
        for patch_data in (
            {"intent": " "},
            {"required_action": ""},
            {"category": "Unsupported"},
            {"department": "Hostel Administration"},
            {"priority": "ASAP"},
            {"sla_hours": 72},
            {"sla_hours": "24"},
            {"sla_hours": 24.0},
            {"urgency_score": -0.01},
            {"urgency_score": True},
            {"urgency_score": float("nan")},
            {"confidence": 1.01},
            {"confidence": "0.9"},
            {"confidence": float("inf")},
            {"required_documents": "Receipt"},
            {"required_documents": [" "]},
            {"fallback_used": False},
        ):
            with self.subTest(fields=patch_data), self.assertRaises(ValueError):
                classifier._parse_response(json.dumps({**DECISION, **patch_data}))

    def test_invalid_envelopes(self):
        duplicate = VALID[:-1] + ', "priority":"HIGH"}'
        for text in (
            "{}",
            "[]",
            "null",
            "invalid",
            duplicate,
            f"notes\n```json\n{VALID}\n```",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                classifier._parse_response(text)


class ClassifierTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.object(classifier.settings, "GEMINI_API_KEY", "mock"))
        self.model = self.enterContext(patch.object(classifier, "_request_model"))

    async def test_accept_complete_model_reply(self):
        self.model.return_value = VALID
        result = await classifier.classify_request('I was charged "twice".')
        self.assertFalse(result.fallback_used)
        self.assertEqual(result.category, "Finance")
        self.assertEqual(result.confidence, 0.83)
        self.model.assert_awaited_once()

    async def test_invalid_reply_uses_original_request(self):
        self.model.return_value = "{}"
        with self.assertLogs(classifier.logger, level="WARNING"):
            result = await classifier.classify_request("Hostel room maintenance")
        self.assertTrue(result.fallback_used)
        self.assertEqual(result.category, "Hostel")
        self.assertEqual(result.confidence, 0.75)

    async def test_provider_error_does_not_log_input(self):
        self.model.side_effect = RuntimeError("private test phrase")
        with self.assertLogs(classifier.logger, level="WARNING") as logs:
            result = await classifier.classify_request(
                "My exam results include a private test phrase"
            )
        self.assertTrue(result.fallback_used)
        self.assertEqual(result.category, "Examination")
        self.assertNotIn("private test phrase", " ".join(logs.output))

    async def test_deadline_cancels_slow_call(self):
        cancelled = asyncio.Event()

        async def slow_model(prompt):
            try:
                await asyncio.sleep(60)
            finally:
                cancelled.set()

        self.model.side_effect = slow_model
        with (
            patch.object(classifier, "MODEL_TIMEOUT_SECONDS", 0.02),
            self.assertLogs(classifier.logger, level="WARNING"),
        ):
            result = await classifier.classify_request("My internship")
        self.assertTrue(cancelled.is_set())
        self.assertTrue(result.fallback_used)
        self.assertEqual(result.category, "Placement")
