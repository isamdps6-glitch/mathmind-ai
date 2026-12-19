import json
from fractions import Fraction as F
from uuid import uuid4
from datetime import datetime, timezone, timedelta
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import connect
from app.services.questions import load_seed_questions, validate_bank, seed_questions
from app.services.testing import FORMS
from app.services.bkt import PARAMS, update_mastery
import app.core.auth as auth

BANK=load_seed_questions()
NEW=[q for q in BANK if q.get('source')=='original-2026']

@pytest.fixture
def client():
    with TestClient(app) as c: yield c

def student(): return 'check_'+uuid4().hex

def key(qid): return next(q['correctOptionId'] for q in BANK if q['id']==qid)

@pytest.mark.parametrize('q',NEW,ids=lambda q:q['id'])
def test_original_question_mathematics(q):
    v=q['validation']; p=v['parameters']; n=p[0]; kind=v['kind']
    # Independent closed-form solutions to every generated problem structure.
    expected={
        'linear':lambda:(F(p[3])-p[2])/p[1],
        'distribution':lambda:F(p[3]+p[1]*n,p[1]-p[2]),
        'system':lambda:F(p[1]+p[2],3),
        'inequality':lambda:F(p[2]-p[3],p[1]),
        'slope':lambda:F((p[2]+4*p[1])-p[2],(n+4)-n),
        'intercept':lambda:(p[1]*n-p[2])-p[1]*n,
        'rental':lambda:F((20+n+p[1]*p[2])-(20+n),p[1]),
        'parallel':lambda:2*p[2], 'budget':lambda:(12+7*n-(12+n))//3,
        'absolute':lambda:F(n+(n+6),2),
        'roots':lambda:((3*n+3)+int(((3*n+3)**2-4*(n+1)*(2*n+2))**.5))//2,
        'vertex':lambda:3*n+1, 'discriminant':lambda:2*p[1],
        'exponent':lambda:n+2, 'growth':lambda:100*n*2**(6//2),
        'rational':lambda:n+2, 'radical':lambda:p[1]**2-n,
        'composition':lambda:p[1]*3**2-n, 'reciprocal':lambda:p[1]**2-2,
        'nonlinear':lambda:n+1,
        'weighted':lambda:F(sum([4]*(n+2)+[10]*(n+1)),2*n+3),
        'missing':lambda:4*(n+8)-sum([5,n+6,2*n+7]),
        'percent':lambda:F(100+20*n)*F(75,100),
        'reverse':lambda:F(120+24*n)/F(120,100),
        'conditional':lambda:F(n+5,20+4*n),
        'without':lambda:F(2,n+5)*F(1,n+4),
        'rate':lambda:F(18*n,3)*8,'conversion':lambda:(n+2)*1000,
        'prediction':lambda:(6*n+11)-((n+2)*4+2*n),'margin':lambda:(50+n)+(n+2),
        'pythagoras':lambda:5*n,'trianglearea':lambda:F((n+4)*(2*n+6),2),
        'sector':lambda:F(60,360)*(6*n)**2,'similararea':lambda:7*(n+1)**2,
        'cylinder':lambda:(n+1)**2*(n+4),'complement':lambda:180-90-(20+7*n),
        'distance':lambda:13*n,'circleeq':lambda:n+4,'tangent':lambda:F(3*n,4*n),
        'arc':lambda:F(120,360)*2*(3*n),
    }[kind]()
    answer=next(o['text'] for o in q['options'] if o['id']==q['correctOptionId'])
    assert answer==str(expected)+v['suffix']
    assert F(v['answer'])==expected
    if q['subtopic']=='probability': assert all(0<=F(o['text'])<=1 for o in q['options'])

def test_bank_integrity_and_reserved_forms(client):
    validate_bank(BANK)
    qs=client.get('/api/questions').json()
    assert len(qs)>=200
    reserved={qid for form in FORMS.values() for qid in form['questionIds']}
    assert len(reserved)==40
    assert not reserved.intersection(q['id'] for q in qs)
    for topic in ['algebra','advanced-math','data-analysis','geometry-trig']:
        assert sum(q['topic']==topic for q in qs)>=40
    assert not any(q['id']=='adv_004' for q in qs)
    from app.core.config import ROOT_DIR
    demo=json.loads((ROOT_DIR.parent/'src/services/demoQuestions.json').read_text(encoding='utf-8'))
    assert {q['id'] for q in demo}=={q['id'] for q in qs}
    assert not reserved.intersection(q['id'] for q in demo)

@pytest.mark.parametrize('correct_first,route',[(True,'harder'),(False,'support')])
def test_sat_routing_results_and_retry(client,correct_first,route):
    sid=student()
    a=client.post(f'/api/tests/{sid}',json={'mode':'sat'}).json()
    assert len(a['questions'])==22 and a['moduleCount']==2
    from collections import Counter
    assert Counter(q['topic'] for q in a['questions'])=={'algebra':8,'advanced-math':8,'data-analysis':3,'geometry-trig':3}
    assert all('correctOptionId' not in q and 'explanationSteps' not in q for q in a['questions'])
    seconds=(datetime.fromisoformat(a['deadline'])-datetime.fromisoformat(a['serverNow'])).total_seconds()
    assert 2090<seconds<=2100
    payload={'moduleIndex':0,'answers':{q['id']:key(q['id']) if correct_first else None for q in a['questions']}}
    b=client.post(f'/api/tests/{sid}/{a["id"]}/submit',json=payload).json()
    assert b['route']==route and b['moduleIndex']==1
    assert sum(q['difficulty']=='hard' for q in b['questions']) >= 12 if correct_first else sum(q['difficulty']=='hard' for q in b['questions']) <= 6
    assert not {q['id'] for q in a['questions']}.intersection(q['id'] for q in b['questions'])
    assert client.post(f'/api/tests/{sid}/{a["id"]}/submit',json=payload).json()['moduleIndex']==1
    done=client.post(f'/api/tests/{sid}/{a["id"]}/submit',json={'moduleIndex':1}).json()
    assert done['status']=='completed' and done['result']['totalQuestions']==44
    assert len(done['result']['outcomes'])==44
    again=client.post(f'/api/tests/{sid}/{a["id"]}/submit',json={'moduleIndex':1}).json()
    assert again['result']==done['result']
    assert client.get(f'/api/dashboard/{sid}').json()['questionsCompleted']==44
    assert client.get(f'/api/sessions/{sid}').json()[0]['questionsAnswered']==(22 if correct_first else 0)

def test_varied_blueprint_and_saved_answers(client):
    sid=student()
    tests=[client.post(f'/api/tests/{sid}',json={'mode':'mixed','count':12}).json() for _ in range(4)]
    assert len({tuple(q['id'] for q in t['questions']) for t in tests})==4
    a=tests[0]; q=a['questions'][0]
    saved=client.put(f'/api/tests/{sid}/{a["id"]}/answers',json={'moduleIndex':0,'answers':{q['id']:key(q['id'])},'times':{q['id']:37}})
    assert saved.status_code==200
    reload=client.get(f'/api/tests/{sid}/{a["id"]}').json()
    assert reload['answers'][q['id']]==key(q['id']) and reload['times'][q['id']]==37
    bad=client.post(f'/api/tests/{sid}/{a["id"]}/submit',json={'moduleIndex':0,'answers':{q['id']:'invalid'}})
    assert bad.status_code==422
    assert client.get(f'/api/dashboard/{sid}').json()['questionsCompleted']==0

def test_timed_expiry_uses_only_previously_saved_answers(client):
    sid=student(); t=client.post(f'/api/tests/{sid}',json={'mode':'mixed','count':5,'timed':True,'durationSeconds':60}).json()
    with connect() as db:
        row=db.execute('SELECT state_json FROM learning_sessions WHERE id=?',(t['id'],)).fetchone()
        state=json.loads(row['state_json']); state['modules'][0]['deadline']=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
        db.execute('UPDATE learning_sessions SET state_json=? WHERE id=?',(json.dumps(state),t['id']))
    done=client.post(f'/api/tests/{sid}/{t["id"]}/submit',json={'moduleIndex':0,'answers':{q['id']:key(q['id']) for q in t['questions']}}).json()
    assert done['result']['correctCount']==0

def test_subtopic_bkt_isolated_and_exclusions(client):
    sid=student(); q=client.get(f'/api/next-question/{sid}?topic=algebra&subtopic=linear-equations').json()
    client.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':key(q['id']),'timeSpentSeconds':30})
    skills=client.get(f'/api/skills/{sid}').json()
    updated=[m for m in skills if m['observations']]
    assert len(updated)==1 and updated[0]['subtopic']=='linear-one'
    assert updated[0]['mastery']==pytest.approx(update_mastery(PARAMS.p_init,True))
    excluded=','.join(q['id'] for q in client.get('/api/questions').json() if q['topic']=='algebra')
    assert client.get(f'/api/next-question/{sid}?topic=algebra&exclude={excluded}').status_code==404

def test_legacy_records_seed_is_idempotent(client):
    sid=student(); client.post('/api/attempts',json={'studentId':sid,'questionId':'alg_001','selectedOptionId':'a','timeSpentSeconds':30})
    with connect() as db:
        before=dict(db.execute('SELECT * FROM questions WHERE id=?',('alg_001',)).fetchone())
    seed_questions(); seed_questions()
    with connect() as db:
        assert dict(db.execute('SELECT * FROM questions WHERE id=?',('alg_001',)).fetchone())==before
    assert client.get(f'/api/dashboard/{sid}').json()['questionsCompleted']==1

def test_session_authorization(client,monkeypatch):
    sid=student(); other=student(); s=client.post(f'/api/tests/{sid}',json={'mode':'mixed','count':5}).json()
    monkeypatch.setattr(auth,'REQUIRE_AUTH',True); monkeypatch.setattr(auth,'SECRET_KEY','testing')
    assert client.get(f'/api/tests/{sid}/{s["id"]}').status_code==403
    headers={'X-Student-Token':auth.make_student_token(other,'testing')}
    assert client.get(f'/api/tests/{other}/{s["id"]}',headers=headers).status_code==404

def test_fixed_research_and_pseudonymous_exports(client,monkeypatch):
    monkeypatch.setenv('MATHMIND_EXPORT_KEY','test-export-key')
    sid=student()
    assert client.post(f'/api/tests/{sid}',json={'mode':'research-pre'}).status_code==403
    assert client.post(f'/api/research/consent/{sid}',json={'consentVersion':'mathmind-study-v1'}).status_code==200
    assert client.post(f'/api/tests/{sid}',json={'mode':'research-post'}).status_code==409
    test=client.post(f'/api/tests/{sid}',json={'mode':'research-pre'}).json()
    again=client.post(f'/api/tests/{sid}',json={'mode':'research-pre'}).json()
    assert again['id']==test['id']
    assert [q['id'] for q in test['questions']]==FORMS['pre']['questionIds']
    before=client.get(f'/api/skills/{sid}').json()
    done=client.post(f'/api/tests/{sid}/{test["id"]}/submit',json={'moduleIndex':0,'answers':{q['id']:key(q['id']) for q in test['questions']}}).json()
    assert done['result']['correctCount']==20
    assert client.get(f'/api/skills/{sid}').json()==before
    assert client.post(f'/api/tests/{sid}',json={'mode':'research-pre'}).status_code==409
    export=client.get(f'/api/research/export/{sid}').text
    assert sid not in export and 'MathMind Student' not in export and 'email' not in export
    assert len(json.loads(export)['records'])==20
    assert client.get(f'/api/research/export/{sid}?format=csv').text.startswith('participant,cohort,')
    assert client.get('/api/research-admin/export').status_code==503
    monkeypatch.setenv('MATHMIND_RESEARCH_TOKEN','admin-test')
    assert client.get('/api/research-admin/export').status_code==403
    analytics=client.get('/api/research-admin/analytics',headers={'X-Research-Token':'admin-test'}).json()
    assert analytics['participants']>=1

def test_reserved_items_cannot_be_submitted_as_practice(client):
    sid=student(); qid=FORMS['pre']['questionIds'][0]
    assert client.post('/api/attempts',json={'studentId':sid,'questionId':qid,'selectedOptionId':key(qid),'timeSpentSeconds':20}).status_code==422

def test_practice_tracking_idempotency_and_close(client):
    sid=student(); s=client.post(f'/api/practice-sessions/{sid}').json()
    q=client.get(f'/api/next-question/{sid}').json()
    payload={'studentId':sid,'sessionId':s['id'],'questionId':q['id'],'selectedOptionId':key(q['id']),'timeSpentSeconds':25}
    first=client.post('/api/attempts',json=payload).json()
    retry=client.post('/api/attempts',json=payload).json()
    assert retry['attempt']['id']==first['attempt']['id']
    assert client.get(f'/api/sessions/{sid}').json()[0]['questionsAnswered']==1
    done=client.post(f'/api/practice-sessions/{sid}/{s["id"]}/end').json()
    assert done['correctCount']==1 and done['totalQuestions']==1
    assert client.post('/api/attempts',json=payload).status_code==409
    assert client.get(f'/api/tests/{sid}/{s["id"]}').status_code==422

def test_simultaneous_submissions_do_not_duplicate_attempts(client):
    from concurrent.futures import ThreadPoolExecutor
    sid=student(); s=client.post(f'/api/tests/{sid}',json={'mode':'mixed','count':5}).json()
    def submit(_): return client.post(f'/api/tests/{sid}/{s["id"]}/submit',json={'moduleIndex':0}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool: assert list(pool.map(submit,range(2)))==[200,200]
    assert client.get(f'/api/dashboard/{sid}').json()['questionsCompleted']==5

def test_concurrent_observations_preserve_both_bkt_updates(client):
    from concurrent.futures import ThreadPoolExecutor
    sid=student(); client.get(f'/api/dashboard/{sid}')
    def attempt(qid): return client.post('/api/attempts',json={'studentId':sid,'questionId':qid,'selectedOptionId':key(qid),'timeSpentSeconds':20}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool: assert list(pool.map(attempt,['cbv1_a-two-sides_01','cbv1_a-two-sides_02']))==[200,200]
    skill=next(s for s in client.get(f'/api/skills/{sid}').json() if s['topic']=='algebra' and s['subtopic']=='linear-one')
    assert skill['observations']==2
    assert skill['mastery']==pytest.approx(update_mastery(update_mastery(PARAMS.p_init,True),True))

def test_topic_filter_and_validation(client):
    sid=student()
    s=client.post(f'/api/tests/{sid}',json={'mode':'topic','topic':'geometry-trig','count':10}).json()
    assert len(s['questions'])==10 and {q['topic'] for q in s['questions']}=={'geometry-trig'}
    assert s['deadline'] is None
    assert client.post(f'/api/tests/{sid}',json={'mode':'topic'}).status_code==422
    assert client.post(f'/api/tests/{sid}',json={'mode':'sat','topic':'algebra'}).status_code==422

def test_conventional_practice_uses_fixed_rotation(client):
    sid=student(); client.get(f'/api/dashboard/{sid}')
    with connect() as db: db.execute('UPDATE students SET cohort=? WHERE id=?',('conventional',sid))
    seen=[]
    for topic in ['algebra','advanced-math','data-analysis','geometry-trig']:
        q=client.get(f'/api/next-question/{sid}?exclude={",".join(seen)}').json()
        assert q['topic']==topic and q['difficulty']=='medium'
        seen.append(q['id'])
        client.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':key(q['id']),'timeSpentSeconds':20})
