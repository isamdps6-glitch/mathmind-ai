"""Participant data-isolation tests.

Auth is OFF by default (demo mode), so these tests flip it on by monkeypatching
the values bound inside ``app.core.auth`` and confirm that a student's records
can only be reached with that student's own token.
"""
from uuid import uuid4

import app.core.auth as auth
from app.core.auth import make_student_token
from app.main import app
from fastapi.testclient import TestClient

SECRET = "test-secret-key"


def _enable_auth(monkeypatch):
    monkeypatch.setattr(auth, "REQUIRE_AUTH", True)
    monkeypatch.setattr(auth, "SECRET_KEY", SECRET)


def test_dashboard_requires_matching_token(monkeypatch):
    _enable_auth(monkeypatch)
    student_id = f"stu_auth_{uuid4().hex}"
    token = make_student_token(student_id, SECRET)
    with TestClient(app) as client:
        # No token -> rejected.
        assert client.get(f"/api/dashboard/{student_id}").status_code == 403
        # Correct token -> allowed.
        ok = client.get(f"/api/dashboard/{student_id}", headers={"X-Student-Token": token})
        assert ok.status_code == 200


def test_student_cannot_use_another_students_token(monkeypatch):
    _enable_auth(monkeypatch)
    victim = f"stu_victim_{uuid4().hex}"
    attacker = f"stu_attacker_{uuid4().hex}"
    attacker_token = make_student_token(attacker, SECRET)
    with TestClient(app) as client:
        # Attacker's token must not unlock the victim's dashboard.
        res = client.get(f"/api/dashboard/{victim}", headers={"X-Student-Token": attacker_token})
        assert res.status_code == 403


def test_attempt_requires_token_for_its_student(monkeypatch):
    _enable_auth(monkeypatch)
    student_id = f"stu_attempt_{uuid4().hex}"
    token = make_student_token(student_id, SECRET)
    payload = {"studentId": student_id, "questionId": "alg_001", "selectedOptionId": "a", "timeSpentSeconds": 20}
    with TestClient(app) as client:
        assert client.post("/api/attempts", json=payload).status_code == 403
        ok = client.post("/api/attempts", json=payload, headers={"X-Student-Token": token})
        assert ok.status_code == 200, ok.text


def test_auth_disabled_by_default_allows_demo_access():
    # Default configuration (no monkeypatch) leaves the public demo usable.
    assert auth.REQUIRE_AUTH is False
    student_id = f"stu_demo_{uuid4().hex}"
    with TestClient(app) as client:
        assert client.get(f"/api/dashboard/{student_id}").status_code == 200
