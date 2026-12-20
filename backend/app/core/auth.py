"""Mandatory student ownership checks using opaque account sessions.

Individually issued HMAC research credentials remain supported server-side.
Their browser sign-in exchanges them for an expiring, revocable session.
Only explicitly disposable local fixtures may opt into the demo bypass.
"""
import hmac
from hashlib import sha256

from fastapi import Header, HTTPException

from app.core.config import REQUIRE_AUTH, SECRET_KEY, ALLOW_UNAUTHENTICATED_DEMO


def make_student_token(student_id: str, secret: str | None = None) -> str:
    """Return the token a given student must present."""
    key = (secret if secret is not None else SECRET_KEY).encode("utf-8")
    return hmac.new(key, student_id.encode("utf-8"), sha256).hexdigest()


def authorize_student(student_id: str, token: str | None) -> None:
    """Raise HTTPException unless ``token`` authorises ``student_id``.

    The default is fail closed. REQUIRE_AUTH is retained for legacy configuration;
    setting it false never disables account isolation on a deployed application.
    """
    if token and token.startswith('acct_'):
        from app.services.accounts import session_account
        account = session_account(token)
        if account['student_id'] != student_id:
            raise HTTPException(403, "This account cannot access another student's records")
        return
    if not REQUIRE_AUTH and ALLOW_UNAUTHENTICATED_DEMO:
        return
    if not token:
        raise HTTPException(403, "Sign in to access your learning records")
    if not SECRET_KEY and REQUIRE_AUTH:
        # Fail closed: auth is required but the server is misconfigured.
        raise HTTPException(500, "Server auth is required but MATHMIND_SECRET_KEY is not set")
    expected = make_student_token(student_id) if SECRET_KEY else ''
    if not SECRET_KEY or not hmac.compare_digest(token.encode(), expected.encode()):
        raise HTTPException(403, "Provided token does not authorise this student")


def require_student(student_id: str, x_student_token: str | None = Header(default=None)) -> str:
    """FastAPI dependency for path-parameter student-scoped endpoints."""
    authorize_student(student_id, x_student_token)
    return student_id
