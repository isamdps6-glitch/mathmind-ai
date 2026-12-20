"""Isolated accounts: Argon2id passwords, opaque revocable sessions, offline recovery.

No existing student is claimed by matching a username, display name or email.
Registration always creates a new random student ID. Only token digests persist.
"""
import hashlib
import secrets
import time
from datetime import datetime, timezone
from uuid import uuid4
from threading import BoundedSemaphore

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import HTTPException

from app.db.database import connect, IS_POSTGRES

PASSWORDS = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)
HASH_WORKERS = BoundedSemaphore(4)
DUMMY_HASH = PASSWORDS.hash(secrets.token_urlsafe(32))
SESSION_SECONDS = 8 * 60 * 60


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def verify_password(encoded, password):
    try:
        with HASH_WORKERS:
            return PASSWORDS.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def hash_password(password):
    with HASH_WORKERS:
        return PASSWORDS.hash(password)


def rate_limit(action, ip, username='', limit=30, window=900):
    """Atomic fixed windows shared by workers/restarts, without storing IP text."""
    now = time.time()
    period = int(now // window)
    key = digest(f'{action}:{ip}:{username}:{period}')
    with connect() as db:
        row = db.execute('''INSERT INTO account_rate_limits(bucket_key,hits,expires_at)
            VALUES (?,1,?) ON CONFLICT(bucket_key) DO UPDATE SET hits=account_rate_limits.hits+1
            RETURNING hits''', (key, (period + 1) * window)).fetchone()
    if row['hits'] > limit:
        raise HTTPException(429, 'Too many attempts. Please try again later.',
                            headers={'Retry-After': str(max(1, int((period + 1) * window - now)))})


def profile(row):
    return {'id': row['student_id'], 'username': row['username'], 'name': row['name'],
            'email': '', 'gradeLevel': row['grade_level'], 'cohort': row['cohort'],
            'joinedAt': row['joined_at']}


ACCOUNT_QUERY = '''SELECT a.*,s.name,s.grade_level,s.cohort,s.joined_at
                   FROM student_accounts a JOIN students s ON s.id=a.student_id'''


def session_account(token):
    if not token or len(token) > 200 or not token.startswith('acct_'):
        raise HTTPException(401, 'Your session has expired. Please sign in again.')
    with connect() as db:
        row = db.execute('''SELECT s.id AS student_id,a.username,s.name,s.grade_level,s.cohort,
            s.joined_at,t.expires_at AS session_expires_at FROM account_sessions t
            JOIN students s ON s.id=t.student_id LEFT JOIN student_accounts a ON a.student_id=s.id
            WHERE t.token_hash=? AND t.revoked=0 AND t.expires_at>?''', (digest(token), time.time())).fetchone()
    if not row:
        raise HTTPException(401, 'Your session has expired. Please sign in again.')
    return row


def issue_session(db, student_id):
    token = 'acct_' + secrets.token_urlsafe(32)
    now = time.time()
    db.execute('INSERT INTO account_sessions VALUES (?,?,?,?,0)', (digest(token), student_id, now, now + SESSION_SECONDS))
    return {'token': token, 'expiresAt': now + SESSION_SECONDS}


def register(username, password, name):
    from app.services.learning import TOPICS
    from app.services.bkt import PARAMS
    student_id = 'stu_' + uuid4().hex
    recovery = secrets.token_urlsafe(32)
    password_hash = hash_password(password)
    stamp = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute('INSERT INTO students VALUES (?,?,?,?,?,?)', (student_id, name, '', 'Grade 11', stamp, 'adaptive'))
        db.execute('INSERT OR IGNORE INTO student_accounts VALUES (?,?,?,?,?)',
                   (username, student_id, password_hash, digest(recovery), stamp))
        row = db.execute(ACCOUNT_QUERY + ' WHERE a.username=?', (username,)).fetchone()
        if row['student_id'] != student_id:
            # Raising rolls back the newly allocated student as well.
            raise HTTPException(409, 'That username is already in use. Choose another or sign in.')
        for topic in TOPICS:
            db.execute('INSERT INTO mastery VALUES (?,?,?,?,0)', (student_id, topic, PARAMS.p_init, PARAMS.p_init))
        return {**issue_session(db, student_id), 'student': profile(row), 'recoveryCode': recovery}


def login(username, password):
    with connect() as db:
        row = db.execute(ACCOUNT_QUERY + ' WHERE a.username=?', (username,)).fetchone()
        valid = verify_password(row['password_hash'] if row else DUMMY_HASH, password)
        if not row or not valid:
            raise HTTPException(401, 'Username or password is incorrect.')
        if PASSWORDS.check_needs_rehash(row['password_hash']):
            db.execute('UPDATE student_accounts SET password_hash=? WHERE username=?', (hash_password(password), username))
        return {**issue_session(db, row['student_id']), 'student': profile(row)}


def recover(username, recovery, password):
    encoded = hash_password(password)
    replacement = secrets.token_urlsafe(32)
    with connect() as db:
        # Serialize one-use recovery on both backends.
        if not IS_POSTGRES:
            db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT * FROM student_accounts WHERE username=?' + (' FOR UPDATE' if IS_POSTGRES else ''), (username,)).fetchone()
        if not row or not secrets.compare_digest(row['recovery_hash'], digest(recovery)):
            raise HTTPException(401, 'Username or recovery code is incorrect.')
        db.execute('UPDATE student_accounts SET password_hash=?,recovery_hash=? WHERE username=?', (encoded, digest(replacement), username))
        db.execute('UPDATE account_sessions SET revoked=1 WHERE student_id=?', (row['student_id'],))
    return {'recovered': True, 'recoveryCode': replacement}


def logout(token, all_sessions=False):
    row = session_account(token)
    with connect() as db:
        if all_sessions:
            db.execute('UPDATE account_sessions SET revoked=1 WHERE student_id=?', (row['student_id'],))
        else:
            db.execute('UPDATE account_sessions SET revoked=1 WHERE token_hash=?', (digest(token),))
    return {'signedOut': True}
