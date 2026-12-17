"""Per-student access control.

The v1 API identified students purely by an id in the URL/body, with no
authentication. That is acceptable for a mock/demo deployment, but it means any
caller could read or write any student's records - unsafe once real participant
data exists.

This module adds an opt-in, enforceable control. When ``REQUIRE_AUTH`` is set,
every student-scoped request must carry an ``X-Student-Token`` header whose
value is the HMAC-SHA256 of the student id under ``SECRET_KEY``. A caller can
therefore only act as a student whose token they have been issued, which
isolates each participant's data from the others.

Tokens are minted out-of-band with :func:`make_student_token` (e.g. a small
admin script) and handed to each participant's client. No token store is needed
because the HMAC is verifiable from the secret alone.
"""
import hmac
from hashlib import sha256

from fastapi import Header, HTTPException

from app.core.config import REQUIRE_AUTH, SECRET_KEY


def make_student_token(student_id: str, secret: str | None = None) -> str:
    """Return the token a given student must present."""
    key = (secret if secret is not None else SECRET_KEY).encode("utf-8")
    return hmac.new(key, student_id.encode("utf-8"), sha256).hexdigest()


def authorize_student(student_id: str, token: str | None) -> None:
    """Raise HTTPException unless ``token`` authorises ``student_id``.

    No-op when auth is disabled, preserving the demo and local test behaviour.
    """
    if not REQUIRE_AUTH:
        return
    if not SECRET_KEY:
        # Fail closed: auth is required but the server is misconfigured.
        raise HTTPException(500, "Server auth is required but MATHMIND_SECRET_KEY is not set")
    expected = make_student_token(student_id)
    if not token or not hmac.compare_digest(token, expected):
        raise HTTPException(403, "Provided token does not authorise this student")


def require_student(student_id: str, x_student_token: str | None = Header(default=None)) -> str:
    """FastAPI dependency for path-parameter student-scoped endpoints."""
    authorize_student(student_id, x_student_token)
    return student_id
