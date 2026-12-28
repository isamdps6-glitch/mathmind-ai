from fastapi.testclient import TestClient
from app.main import app
from uuid import uuid4

def test_process_probe_does_not_wake_database_but_api_health_still_checks_it(monkeypatch):
    import app.main as main_module
    with TestClient(app, raise_server_exceptions=False) as client:
        def unavailable_database():
            raise RuntimeError('Database deliberately unavailable for probe test')
        monkeypatch.setattr(main_module, 'connect', unavailable_database)
        assert client.get('/healthz').status_code == 200
        assert client.get('/api/health').status_code == 500
        monkeypatch.setenv('MATHMIND_MAINTENANCE', 'true')
        assert client.get('/healthz').status_code == 200


def test_maintenance_freezes_all_data_routes_but_keeps_real_health_available(monkeypatch):
    from app.db.database import connect
    with TestClient(app) as client:
        baseline = client.get('/api/health').json()['questionCount']
        student_id = f'stu_migration_{uuid4().hex}'
        with connect() as db:
            initial_students = db.execute('SELECT COUNT(*) AS total FROM students').fetchone()['total']
            initial_attempts = db.execute('SELECT COUNT(*) AS total FROM attempts').fetchone()['total']
        monkeypatch.setenv('MATHMIND_MAINTENANCE', 'true')
        from app.core.config import CORS_ORIGINS
        maintenance = client.get('/api/questions', headers={'Origin': CORS_ORIGINS[0]})
        assert maintenance.status_code == 503
        assert maintenance.headers['Access-Control-Allow-Origin'] == CORS_ORIGINS[0]
        health = client.get('/api/health')
        assert health.status_code == 200
        assert health.json()['status'] == 'maintenance'
        assert health.json()['questionCount'] == baseline
        for method,path in [('GET', f'/api/dashboard/{student_id}'), ('GET','/api/questions'), ('POST','/api/attempts'), ('POST','/api/auth/register'), ('PUT', f'/api/study/{student_id}'), ('DELETE','/api/auth/logout')]:
            response = client.request(method,path,json={})
            assert response.status_code == 503
            assert response.headers['Retry-After'] == '30'
            assert response.headers['Cache-Control'] == 'no-store'
        with connect() as db:
            assert db.execute('SELECT COUNT(*) AS total FROM students').fetchone()['total'] == initial_students
            assert db.execute('SELECT COUNT(*) AS total FROM attempts').fetchone()['total'] == initial_attempts
        monkeypatch.delenv('MATHMIND_MAINTENANCE')
        assert client.get('/api/health').json()['status'] == 'ok'
        assert len(client.get('/api/questions').json()) == baseline

def test_health_counts_only_active_public_practice_questions():
    from app.db.database import connect
    with TestClient(app) as client:
        baseline = client.get('/api/health').json()['questionCount']
        assert baseline == len(client.get('/api/questions').json())
        with connect() as db:
            public = db.execute('SELECT question_id FROM question_catalog WHERE active=1 AND research_only=0 LIMIT 1').fetchone()['question_id']
            research = db.execute('SELECT question_id FROM question_catalog WHERE active=1 AND research_only=1 LIMIT 1').fetchone()['question_id']
        try:
            with connect() as db:
                db.execute('UPDATE question_catalog SET active=0 WHERE question_id=?', (research,))
            assert client.get('/api/health').json()['questionCount'] == baseline
            with connect() as db:
                db.execute('UPDATE question_catalog SET active=0 WHERE question_id=?', (public,))
            assert client.get('/api/health').json()['questionCount'] == baseline - 1
        finally:
            with connect() as db:
                db.execute('UPDATE question_catalog SET active=1 WHERE question_id=?', (research,))
                db.execute('UPDATE question_catalog SET active=1 WHERE question_id=?', (public,))

def test_api_flow():
    with TestClient(app) as client:
        assert client.get('/api/health').status_code == 200
        qs=client.get('/api/questions').json()
        assert len(qs) >= 12
        q=client.get('/api/next-question/stu_test').json()
        assert q['id'] and q['responseType'] in {'multiple-choice','student-produced'}
        assert len(q['options'])==(0 if q['responseType']=='student-produced' else 4)
        selected=q
        student_id=f'stu_test_attempt_{uuid4().hex}'
        payload={'studentId':student_id,'questionId':selected['id'],'selectedOptionId':selected['correctOptionId'],'timeSpentSeconds':30}
        response=client.post('/api/attempts',json=payload)
        assert response.status_code == 200, response.text
        assert response.json()['attempt']['isCorrect'] is True
        data=client.get(f'/api/dashboard/{student_id}').json()
        assert data['questionsCompleted'] == 1
        assert data['overallAccuracy'] == 1


def test_next_question_skips_already_attempted_question():
    with TestClient(app) as client:
        student_id = f"stu_repeat_{uuid4().hex}"
        response = client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'b',
            'timeSpentSeconds': 25,
        })
        assert response.status_code == 200, response.text
        next_q = client.get(f'/api/next-question/{student_id}?topic=algebra').json()
        assert next_q['id'] != 'alg_001'
        assert next_q['topic'] == 'algebra'


def test_next_question_honours_session_exclusions():
    with TestClient(app) as client:
        student_id = f"stu_exclude_{uuid4().hex}"
        next_q = client.get(f'/api/next-question/{student_id}?topic=algebra&exclude=alg_001').json()
        assert next_q['id'] != 'alg_001'
        assert next_q['topic'] == 'algebra'


def test_wrong_answer_is_classified_from_authored_distractor_metadata():
    # alg_001 correct option is 'a'; distractor 'c' is tagged "conceptual".
    with TestClient(app) as client:
        student_id = f"stu_cls_{uuid4().hex}"
        res = client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'c',
            'timeSpentSeconds': 40,
        })
        assert res.status_code == 200, res.text
        body = res.json()
        assert body['attempt']['isCorrect'] is False
        assert body['attempt']['errorCategory'] == 'conceptual'
        assert body['classificationMethod'] == 'authored_distractor_metadata'


def test_correct_answer_has_no_error_category():
    with TestClient(app) as client:
        student_id = f"stu_correct_{uuid4().hex}"
        res = client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'a',
            'timeSpentSeconds': 30,
        }).json()
        assert res['attempt']['isCorrect'] is True
        assert res['attempt']['errorCategory'] is None
        assert res['classificationMethod'] == 'unclassified'


def test_mastery_updates_and_persists_across_requests():
    with TestClient(app) as client:
        student_id = f"stu_mastery_{uuid4().hex}"
        before = client.get(f'/api/dashboard/{student_id}').json()
        algebra_before = next(m for m in before['masteryByTopic'] if m['topic'] == 'algebra')

        correct = client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'a',
            'timeSpentSeconds': 30,
        }).json()
        assert correct['updatedMastery']['mastery'] > algebra_before['mastery']

        # The updated estimate is read back from SQLite on the next request.
        after = client.get(f'/api/dashboard/{student_id}').json()
        algebra_after = next(m for m in after['masteryByTopic'] if m['topic'] == 'algebra')
        assert algebra_after['mastery'] == correct['updatedMastery']['mastery']
        assert algebra_after['questionsAttempted'] == 1


def test_insights_counts_only_classified_errors():
    with TestClient(app) as client:
        student_id = f"stu_insights_{uuid4().hex}"
        client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'c',  # conceptual distractor
            'timeSpentSeconds': 40,
        })
        insights = client.get(f'/api/insights/{student_id}').json()
        assert insights['errorBreakdown']['conceptual'] >= 1
        assert any(m['errorCategory'] == 'conceptual' for m in insights['misconceptions'])


def test_research_reports_no_study_data():
    with TestClient(app) as client:
        research = client.get('/api/research').json()
        assert research['summary']['participants'] == 0
        assert research['prePostComparison'] == []
        assert 'dataStatus' in research and research['dataStatus']


def test_invalid_option_is_rejected():
    with TestClient(app) as client:
        student_id = f"stu_badopt_{uuid4().hex}"
        res = client.post('/api/attempts', json={
            'studentId': student_id,
            'questionId': 'alg_001',
            'selectedOptionId': 'zzz',
            'timeSpentSeconds': 10,
        })
        assert res.status_code == 422
