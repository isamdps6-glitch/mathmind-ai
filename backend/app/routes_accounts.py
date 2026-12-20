from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from app.core.auth import authorize_student
from app.db.database import connect
from app.services import accounts

router = APIRouter(prefix='/api/auth', tags=['Student accounts'])


class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r'^[A-Za-z0-9_.-]+$')
    password: str = Field(min_length=15, max_length=128)

    @field_validator('username')
    @classmethod
    def canonical_username(cls, value):
        return value.lower()


class Registration(Credentials):
    name: str = Field(min_length=1, max_length=80)

    @field_validator('name')
    @classmethod
    def clean_name(cls, value):
        if not value.strip():
            raise ValueError('Enter a display name')
        return value.strip()


class Recovery(Credentials):
    recoveryCode: str = Field(min_length=20, max_length=128)


def limits(request, action, username, registering=False):
    ip = request.client.host if request.client else 'unknown'
    # Allow a classroom on a shared network; username limits remain independent.
    accounts.rate_limit(action + ':ip', ip, limit=60 if registering else 300, window=3600 if registering else 900)
    accounts.rate_limit(action + ':user', '', username, limit=5 if registering else 10)


@router.post('/register', status_code=201)
def register(payload: Registration, request: Request):
    limits(request, 'register', payload.username, registering=True)
    return accounts.register(payload.username, payload.password, payload.name)


@router.post('/login')
def login(payload: Credentials, request: Request):
    limits(request, 'login', payload.username)
    return accounts.login(payload.username, payload.password)


@router.post('/recover')
def recover(payload: Recovery, request: Request):
    limits(request, 'recover', payload.username)
    return accounts.recover(payload.username, payload.recoveryCode, payload.password)


@router.get('/me')
def me(x_student_token: str | None = Header(default=None)):
    row = accounts.session_account(x_student_token)
    return {'student': accounts.profile(row), 'expiresAt': row['session_expires_at'], 'participant': row['username'] is None}


@router.post('/logout')
def logout(x_student_token: str | None = Header(default=None)):
    return accounts.logout(x_student_token)


@router.post('/logout-all')
def logout_all(x_student_token: str | None = Header(default=None)):
    return accounts.logout(x_student_token, all_sessions=True)


class Profile(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    gradeLevel: str = Field(pattern=r'^(Grade (9|10|11|12)|First year)$')


@router.put('/profile')
def update_profile(payload: Profile, x_student_token: str | None = Header(default=None)):
    row = accounts.session_account(x_student_token)
    if row['username'] is None:
        raise HTTPException(403, 'Your study administrator manages this participant profile.')
    if not payload.name.strip():
        raise HTTPException(422, 'Enter a display name')
    with connect() as db:
        db.execute('UPDATE students SET name=?,grade_level=? WHERE id=?', (payload.name.strip(), payload.gradeLevel, row['student_id']))
    return me(x_student_token)


class Participant(BaseModel):
    studentId: str = Field(min_length=1, max_length=100)
    token: str = Field(min_length=1, max_length=200)


@router.post('/participant')
def participant(payload: Participant, request: Request):
    limits(request, 'participant', payload.studentId)
    # This endpoint must never convert the local test/demo bypass into a login.
    from app.core.auth import SECRET_KEY, make_student_token
    import hmac
    if not SECRET_KEY or not hmac.compare_digest(payload.token.encode(), make_student_token(payload.studentId).encode()):
        raise HTTPException(403, 'Participant credentials are incorrect.')
    authorize_student(payload.studentId, payload.token)
    with connect() as db:
        row = db.execute('SELECT * FROM students WHERE id=?', (payload.studentId,)).fetchone()
        if not row:
            raise HTTPException(403, 'Ask your research administrator to provision this participant first.')
        return {**accounts.issue_session(db, row['id']),
                'student': {'id': row['id'], 'name': row['name'], 'gradeLevel': row['grade_level'],
                            'email': '', 'cohort': row['cohort'], 'joinedAt': row['joined_at']}, 'participant': True}
