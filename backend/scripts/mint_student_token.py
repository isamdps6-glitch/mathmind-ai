"""Mint a per-student access token for the data-isolation gate.

Usage (from the backend/ directory, with the production secret set):

    MATHMIND_SECRET_KEY=... python -m scripts.mint_student_token stu_001

The printed value is given to that participant's client as VITE_STUDENT_TOKEN
(frontend) or the X-Student-Token header. It only authorises the named student.
"""
import os
import sys
from hashlib import sha256
import hmac


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python -m scripts.mint_student_token <student_id>", file=sys.stderr)
        return 2
    secret = os.getenv("MATHMIND_SECRET_KEY", "").strip()
    if not secret:
        print("error: set MATHMIND_SECRET_KEY to the production secret first", file=sys.stderr)
        return 1
    student_id = sys.argv[1]
    token = hmac.new(secret.encode("utf-8"), student_id.encode("utf-8"), sha256).hexdigest()
    print(token)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
