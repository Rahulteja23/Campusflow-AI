"""Run the HTTP request workflow in memory with synthetic users and no model calls."""

import json
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.requests import router
from app.database.connection import Base, get_db
from app.models.audit import AuditLog
from app.models.notification import Notification
from app.models.request import Request, RequestStatus
from app.models.user import User, UserRole
from app.models.workflow import WorkflowStep
from app.services.ai import classifier
from app.services.deps import get_current_user
from app.services.workflow.orchestrator import WORKFLOW_TEMPLATES


def _user(uid, department, role=UserRole.OFFICER):
    return User(
        id=uid,
        role=role,
        department=department,
        name=uid,
        email=f"{uid}@example.invalid",
        password_hash="unused",
    )


class RoutingWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(classifier.settings, "GEMINI_API_KEY", None))
        self.engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
        )
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as db:
            db.add_all(
                [
                    _user("student", "Engineering", UserRole.STUDENT),
                    _user("classmate", "Engineering", UserRole.STUDENT),
                    _user("academic", "Academic Administration"),
                    _user("finance", "Finance"),
                ]
            )
            db.commit()

        def temporary_db():
            with Session(self.engine) as db:
                yield db

        self.actor = "student"
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_db] = temporary_db
        app.dependency_overrides[get_current_user] = lambda: _user(
            self.actor, "Engineering", UserRole.STUDENT
        )
        self.client = self.enterContext(TestClient(app))

    def submit(self, description):
        response = self.client.post("/api/requests", json={"description": description})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["id"]

    def classify(self, uid):
        return self.client.post(f"/api/requests/{uid}/classify")

    def test_department_match_reaches_workflow_and_audit_trail(self):
        uid = self.submit("I need a refund of my fees")
        response = self.classify(uid)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(response.json()["fallback_used"])
        with Session(self.engine) as db:
            row = db.get(Request, uid)
            self.assertEqual(row.department, "Finance")
            self.assertEqual(row.assigned_officer, "finance")
            self.assertEqual(row.status, RequestStatus.PENDING_APPROVAL)
            self.assertIsNotNone(row.sla_deadline)
            self.assertEqual(json.loads(row.ai_analysis), response.json())
            steps = (
                db.query(WorkflowStep)
                .filter_by(request_id=uid)
                .order_by(WorkflowStep.step_order)
            )
            self.assertEqual(
                [step.step_name for step in steps],
                [step["step_name"] for step in WORKFLOW_TEMPLATES["Finance"]],
            )
            self.assertEqual(
                db.query(Notification)
                .filter_by(request_id=uid, user_id="student")
                .count(),
                1,
            )
            event = (
                db.query(AuditLog)
                .filter_by(request_id=uid, action="Request AI Classified")
                .one()
            )
            self.assertEqual(event.new_status, row.status.value)

    def test_missing_department_officer_leaves_request_unassigned(self):
        uid = self.submit("The hostel room needs maintenance")
        self.assertEqual(self.classify(uid).status_code, 200)
        with Session(self.engine) as db:
            row = db.get(Request, uid)
            self.assertEqual(row.department, "Hostel Administration")
            self.assertIsNone(row.assigned_officer)
            self.assertEqual(row.status, RequestStatus.ROUTED)

    def test_invalid_provider_reply_cannot_redirect_a_fee_request(self):
        uid = self.submit("The fee receipt is missing")
        with (
            patch.object(classifier.settings, "GEMINI_API_KEY", "mock"),
            patch.object(
                classifier,
                "_request_model",
                return_value='{"department":"Academic Administration"}',
            ),
            self.assertLogs(classifier.logger, level="WARNING"),
        ):
            response = self.classify(uid)
        self.assertTrue(response.json()["fallback_used"])
        with Session(self.engine) as db:
            self.assertEqual(db.get(Request, uid).assigned_officer, "finance")

    def test_classification_cannot_restart_a_processed_request(self):
        uid = self.submit("I need a transcript")
        self.assertEqual(self.classify(uid).status_code, 200)
        self.assertEqual(self.classify(uid).status_code, 409)
        with Session(self.engine) as db:
            self.assertEqual(
                db.query(Notification).filter_by(request_id=uid).count(), 1
            )

    def test_only_the_submitting_student_can_trigger_their_classification(self):
        uid = self.submit("Report a problem with my payment")
        self.actor = "classmate"
        self.assertEqual(self.classify(uid).status_code, 403)
        with Session(self.engine) as db:
            self.assertEqual(db.get(Request, uid).status, RequestStatus.SUBMITTED)
            self.assertEqual(
                db.query(WorkflowStep).filter_by(request_id=uid).count(), 0
            )
