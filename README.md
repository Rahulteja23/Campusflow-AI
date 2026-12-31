# CampusFlow AI

A student describes a problem in plain language. The portal assigns a department and priority, starts a workflow and records the decision so the student and staff can track it. This four-person project uses **FastAPI, SQLite, React and TypeScript**.

[Student form](frontend/src/pages/student/SubmitRequest.tsx) · [Request API](backend/app/api/requests.py) · [Classifier](backend/app/services/ai/classifier.py) · [Workflow templates](backend/app/services/workflow/orchestrator.py) · [Tests](backend/tests)

## Follow a request through the system

Take the message *“I need a refund of my fees.”* Local rules select Finance. The API creates the Finance workflow, records a deadline and sends an in-app notification. Only an officer in Finance is eligible for assignment. If there is no match, the request stays in the routed queue without an assigned officer.

```mermaid
flowchart TD
    A["Student submits a request"] --> B{"Model configured?"}
    B -->|Yes| C["Check model output"]
    B -->|No| D["Local keyword rules"]
    C -->|Invalid or unavailable| D
    C -->|Valid| E["Save decision and deadline"]
    D --> E
    E --> F["Create workflow and notify student"]
    F --> G{"Matching officer?"}
    G -->|Yes| H["Pending approval"]
    G -->|No| I["Await assignment"]
```

## Run the backend checks

Use a fresh Python 3.12 environment. Run these commands from the repository root. The tests use synthetic inputs, simulated model replies and an in-memory SQLite database. They need no API key, browser or seed data.

```bash
cd backend
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
```

| Check | Expected behavior |
|---|---|
| [Local rules](backend/tests/test_classifier.py) | “Placement” avoids the hostel AC rule. “Feedback” avoids the fee rule. Urgent fee refunds cross the HIGH threshold at 0.85. |
| [Model responses](backend/tests/test_model_response.py) | Missing fields, mismatched departments, invalid scores and provider timeouts trigger local routing. An empty object cannot supply a confidence score. |
| [Request workflow](backend/tests/test_routing_workflow.py) | A fee request reaches the Finance officer even when an academic officer appears first. The test reads back workflow steps, deadline, audit record and notification. |

The [GitHub Actions workflow](.github/workflows/route-checks.yml) runs these checks on the review branch and on pull requests to main.

## How classification works

- **Offline.** Without a key, the classifier counts whole-word and phrase matches. Ties favor the first matching rule. Unmatched requests go to General for review. Rule confidence values are fixed heuristics.
- **Optional model.** The adapter uses the Gemini SDK. To try it, configure `GEMINI_API_KEY` and a model available to your account in `GEMINI_MODEL` outside version control. With a key, the request text goes to the provider. Use synthetic examples. Live model availability and accuracy are unverified.
- **Validation.** The provider has a 12-second deadline. A reply must include the complete decision, a permitted category and department pair, a valid priority and deadline, and finite scores in the range 0–1. On failure, the classifier reuses the original request and sets `fallback_used` to true.

## What this prototype demonstrates

The tests check application behavior with simulated provider responses. They cannot establish routing accuracy on real campus requests. The [workflow service](backend/app/services/workflow/mock_orchestrator.py) runs locally. There is no live NewgenONE connection. Officer selection currently uses the first matching ID, with no load balancing. Departments without an officer need manual follow-up.

The [student dashboard](frontend/src/pages/student/Dashboard.tsx), [officer queue](frontend/src/pages/officer/RequestsList.tsx) and [admin audit history](frontend/src/pages/admin/AuditHistory.tsx) provide role-specific views. API tests replace the signed-in user with a synthetic user and exercise the request routes directly. They leave authentication and the browser UI outside the test scope.

## Team

| Team member | Role |
|---|---|
| Rahul Teja | Team lead and developer, AI/ML and full-stack development |
| Sudeeksha | Lead custodian, project development and collaboration |
| Prachetha | Lead custodian, project development and collaboration |
| Srujan | Lead custodian, project development and collaboration |

This project is intended for educational, experimental and demonstration use. Keep secrets and student data out of source control.
