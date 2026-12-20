"""Account lifecycle and every student data surface, on SQLite and PostgreSQL CI."""
import time
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core import auth
from app.db.database import connect, init_db, IS_POSTGRES
from app.services import accounts

PASSWORD = 'test-account-passphrase-2026'


@pytest.fixture
def client(monkeypatch):
    import app.core.config as config
    monkeypatch.setattr(config, 'ALLOW_UNAUTHENTICATED_DEMO', False)
    monkeypatch.setattr(auth, 'ALLOW_UNAUTHENTICATED_DEMO', False)
    monkeypatch.setattr(auth, 'REQUIRE_AUTH', False)
    with TestClient(app) as value:
        with connect() as db:
            db.execute('DELETE FROM account_rate_limits')
        yield value


def register(client, name=None):
    username = name or 'qa_' + uuid4().hex[:20]
    result = client.post('/api/auth/register', json={'username': username, 'name': 'Test learner', 'password': PASSWORD})
    assert result.status_code == 201, result.text
    return result.json()


def headers(account):
    return {'X-Student-Token': account['token']}


def test_register_login_refresh_profile_and_no_shared_history(client):
    account = register(client)
    student_id = account['student']['id']
    assert student_id != 'stu_001'
    assert account['expiresAt'] - time.time() == pytest.approx(8*3600, abs=10)
    assert client.get('/api/auth/me', headers=headers(account)).json()['student']['id'] == student_id
    with connect() as db:
        assert db.execute('SELECT COUNT(*) n FROM attempts WHERE student_id=?', (student_id,)).fetchone()['n'] == 0
        assert all(row['probability'] == .25 for row in db.execute('SELECT * FROM mastery WHERE student_id=?', (student_id,)).fetchall())
        stored = db.execute('SELECT * FROM student_accounts WHERE student_id=?', (student_id,)).fetchone()
        assert stored['password_hash'].startswith('$argon2id$')
        assert stored['recovery_hash'] != account['recoveryCode']
        assert not db.execute('SELECT * FROM account_sessions WHERE token_hash=?', (account['token'],)).fetchone()
    updated = client.put('/api/auth/profile', headers=headers(account), json={'name': 'New nickname', 'gradeLevel': 'Grade 12'})
    assert updated.status_code == 200
    logged_in = client.post('/api/auth/login', json={'username': account['student']['username'].upper(), 'password': PASSWORD}).json()
    assert logged_in['student']['name'] == 'New nickname'
    assert logged_in['student']['id'] == student_id
    assert logged_in['token'] != account['token']


@pytest.mark.parametrize('method,path,body', [
    ('get','/api/dashboard/{id}',None), ('get','/api/insights/{id}',None),
    ('get','/api/sessions/{id}',None), ('get','/api/skills/{id}',None),
    ('get','/api/next-question/{id}',None), ('get','/api/study/{id}',None),
    ('get','/api/study/{id}/analytics',None), ('get','/api/review/{id}',None),
    ('get','/api/bookmarks/{id}/alg_001',None),
    ('get','/api/practice-question/{id}/alg_001',None),
    ('get','/api/research/consent/{id}',None), ('get','/api/research/export/{id}',None),
    ('post','/api/tests/{id}',{'mode':'mixed','count':5}),
    ('post','/api/practice-sessions/{id}',None),
    ('post','/api/research/consent/{id}',{'consentVersion':'mathmind-study-v1'}),
    ('put','/api/bookmarks/{id}/alg_001',{'active':True}),
    ('put','/api/study/{id}/settings',{'goalScore':720}),
    ('put','/api/study/{id}/introduction',{'goalScore':720}),
    ('post','/api/study/{id}/official-scores',{'score':600,'date':'2026-01-01','source':'Bluebook official practice'}),
    ('post','/api/question-feedback/{id}',{'questionId':'alg_001','category':'wording','message':'QA isolation test'}),
])
def test_all_student_surfaces_reject_anonymous_and_other_account(client, method, path, body):
    victim, other = register(client), register(client)
    path = path.format(id=victim['student']['id'])
    kwargs = {'json':body} if body is not None else {}
    assert client.request(method, path, **kwargs).status_code == 403
    assert client.request(method, path, headers=headers(other), **kwargs).status_code == 403
    assert client.get('/api/health').json()['studentAuth'] == 'accounts_required'


def test_attempt_session_and_plan_isolation(client):
    a, b = register(client), register(client)
    aid, bid = a['student']['id'], b['student']['id']
    payload = {'studentId': aid,'questionId':'alg_001','selectedOptionId':'a','timeSpentSeconds':20}
    assert client.post('/api/attempts',json=payload,headers=headers(b)).status_code == 403
    assert client.post('/api/attempts',json=payload,headers=headers(a)).status_code == 200
    session = client.post(f'/api/tests/{aid}',json={'mode':'mixed','count':5},headers=headers(a)).json()
    for method, suffix, body in [('GET','',None),('PUT','/answers',{'moduleIndex':0}),('POST','/submit',{'moduleIndex':0})]:
        for sid in [aid,bid]:
            assert client.request(method,f'/api/tests/{sid}/{session["id"]}{suffix}',headers=headers(b),json=body).status_code in {403,404}
    client.put(f'/api/bookmarks/{aid}/alg_001',json={'active':True},headers=headers(a)).raise_for_status()
    assert not client.get(f'/api/bookmarks/{bid}/alg_001',headers=headers(b)).json()['bookmarked']
    client.put(f'/api/study/{aid}/settings',json={'goalScore':780},headers=headers(a)).raise_for_status()
    assert client.get(f'/api/study/{bid}',headers=headers(b)).json()['settings']['goalScore'] != 780
    with connect() as db:
        assert db.execute('SELECT COUNT(*) n FROM attempts WHERE student_id=?',(bid,)).fetchone()['n'] == 0


def test_recovery_single_use_and_revokes_every_session(client):
    account = register(client)
    username = account['student']['username']
    second = client.post('/api/auth/login',json={'username':username,'password':PASSWORD}).json()
    reset = {'username':username,'password':'new-long-password-2026','recoveryCode':account['recoveryCode']}
    recovered = client.post('/api/auth/recover',json=reset)
    assert recovered.status_code == 200
    assert recovered.json()['recoveryCode'] != account['recoveryCode']
    for session in [account,second]:
        assert client.get('/api/auth/me',headers=headers(session)).status_code == 401
    assert client.post('/api/auth/recover',json=reset).status_code == 401
    assert client.post('/api/auth/login',json={'username':username,'password':PASSWORD}).status_code == 401
    assert client.post('/api/auth/login',json={'username':username,'password':reset['password']}).status_code == 200


def test_concurrent_recovery_only_consumed_once(client):
    account = register(client)
    def reset():
        try:
            accounts.recover(account['student']['username'],account['recoveryCode'],'another-long-password')
            return 200
        except Exception as exc:
            return getattr(exc,'status_code',500)
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _:reset(),range(2))) == [200,401]


def test_expiry_logout_logout_all_and_no_cache(client):
    a = register(client)
    response = client.get('/api/auth/me',headers=headers(a))
    assert response.headers['cache-control'] == 'no-store'
    second = client.post('/api/auth/login',json={'username':a['student']['username'],'password':PASSWORD}).json()
    client.post('/api/auth/logout',headers=headers(a)).raise_for_status()
    assert client.get('/api/auth/me',headers=headers(a)).status_code == 401
    assert client.get('/api/auth/me',headers=headers(second)).status_code == 200
    client.post('/api/auth/logout-all',headers=headers(second)).raise_for_status()
    assert client.get('/api/auth/me',headers=headers(second)).status_code == 401
    fresh = client.post('/api/auth/login',json={'username':a['student']['username'],'password':PASSWORD}).json()
    with connect() as db:
        db.execute('UPDATE account_sessions SET expires_at=? WHERE token_hash=?',(time.time()-1,accounts.digest(fresh['token'])))
    assert client.get('/api/dashboard/'+a['student']['id'],headers=headers(fresh)).status_code == 401


def test_duplicate_username_is_atomic_and_validation(client):
    a = register(client)
    with connect() as db:
        before = db.execute('SELECT COUNT(*) n FROM students').fetchone()['n']
    assert client.post('/api/auth/register',json={'username':a['student']['username'].upper(),'name':'Other','password':PASSWORD}).status_code == 409
    with connect() as db:
        assert db.execute('SELECT COUNT(*) n FROM students').fetchone()['n'] == before
    for username,password in [('bad space',PASSWORD),('abc','short'),('a',PASSWORD)]:
        invalid = client.post('/api/auth/register',json={'username':username,'name':'QA','password':password})
        assert invalid.status_code == 422
        assert password not in invalid.text


def test_wrong_password_unknown_user_and_rate_limits(client):
    a = register(client)
    for _ in range(10):
        response = client.post('/api/auth/login',json={'username':a['student']['username'],'password':'wrong-long-password'})
        assert response.status_code == 401
    limited = client.post('/api/auth/login',json={'username':a['student']['username'],'password':PASSWORD})
    assert limited.status_code == 429 and int(limited.headers['retry-after']) > 0
    unknown = client.post('/api/auth/login',json={'username':'unknown_qa_'+uuid4().hex[:8],'password':PASSWORD})
    assert unknown.status_code == 401 and unknown.json() == response.json()
    # HMAC credentials are never accepted for account-only profile/session APIs.
    assert client.get('/api/auth/me',headers={'X-Student-Token':'invalid'}).status_code == 401


def test_subsecond_expiry_boundary_is_precise_on_both_databases(client, monkeypatch):
    account = register(client)
    expiry = 1_800_000_010.25
    with connect() as db:
        db.execute('UPDATE account_sessions SET expires_at=? WHERE token_hash=?', (expiry, accounts.digest(account['token'])))
    monkeypatch.setattr(accounts.time, 'time', lambda: expiry - .01)
    assert client.get('/api/auth/me', headers=headers(account)).status_code == 200
    monkeypatch.setattr(accounts.time, 'time', lambda: expiry)
    assert client.get('/api/auth/me', headers=headers(account)).status_code == 401


def test_legacy_participant_preserved_without_assigning_history(client,monkeypatch):
    monkeypatch.setattr(auth,'SECRET_KEY','synthetic-qa-only-secret')
    student_id = 'legacy_'+uuid4().hex
    from app.services.learning import ensure_student
    ensure_student(student_id)
    token = auth.make_student_token(student_id)
    response = client.post('/api/auth/participant',json={'studentId':student_id,'token':token})
    assert response.status_code == 200 and response.json()['participant']
    session = response.json()
    assert client.get('/api/auth/me',headers=headers(session)).json()['participant']
    client.post('/api/auth/logout',headers=headers(session)).raise_for_status()
    assert client.get('/api/auth/me',headers=headers(session)).status_code == 401
    assert client.get('/api/dashboard/'+student_id,headers={'X-Student-Token':token}).status_code == 200
    account = register(client)
    assert client.get('/api/dashboard/'+student_id,headers=headers(account)).status_code == 403
    assert client.post('/api/auth/participant',json={'studentId':student_id,'token':'bad'}).status_code == 403
    assert client.get('/api/research-admin/export',headers=headers(account)).status_code in {403,503}


@pytest.mark.skipif(not IS_POSTGRES, reason='PostgreSQL early-auth-column migration')
def test_widen_early_auth_timestamps_preserves_records_and_sessions(client):
    account = register(client)
    with connect() as db:
        before = {table: db.execute(f'SELECT COUNT(*) n FROM {table}').fetchone()['n']
                  for table in ['students','attempts','mastery','student_accounts','account_sessions']}
        db.execute('ALTER TABLE account_sessions ALTER COLUMN created_at TYPE REAL, ALTER COLUMN expires_at TYPE REAL')
        db.execute('ALTER TABLE account_rate_limits ALTER COLUMN expires_at TYPE REAL')
    init_db()
    with connect() as db:
        after = {table: db.execute(f'SELECT COUNT(*) n FROM {table}').fetchone()['n'] for table in before}
        assert before == after
        types = db.execute("SELECT data_type FROM information_schema.columns WHERE table_schema=current_schema() AND table_name='account_sessions' AND column_name IN ('created_at','expires_at')").fetchall()
        assert len(types) == 2 and all(row['data_type']=='double precision' for row in types)
    assert client.get('/api/auth/me',headers=headers(account)).status_code == 200
