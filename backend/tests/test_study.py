import json
from datetime import date, datetime, timedelta, timezone
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import connect
from app.services.questions import load_seed_questions
from app.services.testing import FORMS
from app.services.bkt import PARAMS, update_mastery
import app.core.auth as auth

BANK={q['id']:q for q in load_seed_questions()}
Q=BANK['cbv1_a-two-sides_01']

@pytest.fixture
def client():
    with TestClient(app) as c: yield c

def student(): return 'study_'+uuid4().hex

def attempt(c,sid,correct=True,session=None):
    wrong=next(o['id'] for o in Q['options'] if o['id']!=Q['correctOptionId'])
    payload={'studentId':sid,'questionId':Q['id'],'selectedOptionId':Q['correctOptionId'] if correct else wrong,'timeSpentSeconds':45}
    if session: payload['sessionId']=session
    res=c.post('/api/attempts',json=payload)
    assert res.status_code==200,res.text
    return res.json()

def test_review_schedule_retries_and_idempotent_attempts(client):
    sid=student(); session=client.post(f'/api/practice-sessions/{sid}').json()['id']
    first=attempt(client,sid,False,session)
    assert attempt(client,sid,False,session)['attempt']['id']==first['attempt']['id']
    item=client.get(f'/api/review/{sid}?filter=mistakes').json()['items'][0]
    assert item['wrongCount']==1 and item['stage']==0 and not item['lastCorrect']
    due=datetime.fromisoformat(item['dueAt']); made=datetime.fromisoformat(first['attempt']['createdAt'])
    assert due-made==timedelta(days=1)
    assert client.get(f'/api/review/{sid}?filter=due').json()['total']==0
    with connect() as db:
        db.execute('UPDATE review_items SET due_at=? WHERE student_id=?',((datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat(),sid))
    assert client.get(f'/api/review/{sid}?filter=due').json()['total']==1
    assert client.get(f'/api/next-question/{sid}?filter=due').json()['id']==Q['id']
    second=attempt(client,sid)
    item=client.get(f'/api/review/{sid}?filter=mistakes').json()['items'][0]
    assert item['stage']==1 and item['lastCorrect'] and item['wrongCount']==1
    assert datetime.fromisoformat(item['dueAt'])-datetime.fromisoformat(second['attempt']['createdAt'])==timedelta(days=3)
    assert client.get(f'/api/review/{sid}?filter=incorrect').json()['total']==0
    metrics=client.get(f'/api/study/{sid}/analytics').json()
    assert metrics['firstAttempts']['answered']==1 and metrics['firstAttempts']['accuracy']==0
    assert metrics['retries']['answered']==1 and metrics['retries']['accuracy']==1
    assert metrics['uniqueQuestions']==1 and metrics['availableQuestions']==960
    assert metrics['skills'][0]['seconds']==90
    assert client.get(f'/api/review/{sid}?filter=unseen&limit=1500').json()['total']==959
    attempt(client,sid,False)
    item=client.get(f'/api/review/{sid}?filter=incorrect').json()['items'][0]
    assert item['stage']==0 and item['wrongCount']==2

def test_plan_persists_settings_budget_and_external_scores(client):
    sid=student(); before=client.get(f'/api/study/{sid}').json()
    assert before['coldStart'] and before['days'][0]['tasks'][0]['kind']=='diagnostic'
    cfg={'testDate':(date.today()+timedelta(days=10)).isoformat(),'goalScore':730,'minutesPerDay':10,'studyDays':[0,1,2,3,4,5,6]}
    saved=client.put(f'/api/study/{sid}/settings',json=cfg)
    assert saved.status_code==200,saved.text
    plan=client.get(f'/api/study/{sid}').json()
    assert plan['settings']==cfg and len(plan['days'])==7
    assert all(0<d['plannedMinutes']<=10 for d in plan['days'])
    assert 'count=5' in plan['days'][0]['tasks'][0]['href']
    payload={'score':650,'date':date.today().isoformat(),'source':'Bluebook official practice'}
    assert client.post(f'/api/study/{sid}/official-scores',json=payload).status_code==201
    metrics=client.get(f'/api/study/{sid}/analytics').json()
    assert metrics['officialScores'][0]['verification']=='user-reported'
    assert metrics['officialScores'][0]['score']==650
    assert not any(k in metrics for k in ['predictedScore','satScore'])
    for bad in [{'goalScore':801},{'studyDays':[0,0]},{'studyDays':[7]},{'minutesPerDay':9},{'testDate':'2020-01-01'}]:
        assert client.put(f'/api/study/{sid}/settings',json={**cfg,**bad}).status_code==422
    assert client.post(f'/api/study/{sid}/official-scores',json={**payload,'date':(date.today()+timedelta(days=1)).isoformat()}).status_code==422

def test_bookmarks_feedback_and_archived_history_isolation(client):
    sid=student(); other=student()
    assert client.put(f'/api/bookmarks/{sid}/{Q["id"]}',json={'active':True}).status_code==200
    assert client.get(f'/api/review/{sid}?filter=bookmarked').json()['total']==1
    assert client.get(f'/api/review/{other}?filter=bookmarked').json()['total']==0
    assert client.get(f'/api/next-question/{sid}?filter=bookmarked').json()['id']==Q['id']
    assert client.put(f'/api/bookmarks/{sid}/{Q["id"]}',json={'active':False}).status_code==200
    assert client.get(f'/api/review/{sid}?filter=bookmarked').json()['total']==0
    old='c65_alg_001'
    assert client.get(f'/api/practice-question/{sid}/{old}').status_code==404
    client.post('/api/attempts',json={'studentId':sid,'questionId':old,'selectedOptionId':BANK[old]['correctOptionId'],'timeSpentSeconds':20})
    assert client.get(f'/api/practice-question/{sid}/{old}').status_code==200
    assert client.get(f'/api/practice-question/{other}/{old}').status_code==404
    reserved=FORMS['pre']['questionIds'][0]
    assert client.get(f'/api/practice-question/{sid}/{reserved}').status_code==404
    assert client.put(f'/api/bookmarks/{sid}/{reserved}',json={'active':True}).status_code==404
    res=client.post(f'/api/question-feedback/{sid}',json={'questionId':Q['id'],'category':'wording','message':'Please check the units in this item.'})
    assert res.status_code==201
    with connect() as db:
        row=db.execute('SELECT * FROM question_feedback WHERE id=?',(res.json()['id'],)).fetchone()
        assert row['student_id']==sid and row['category']=='wording' and row['question_id']==Q['id']
    assert client.get(f'/api/question-feedback/{sid}').status_code in (404,405)

@pytest.mark.parametrize('method,path,body',[
    ('GET','/api/study/{}',None),('PUT','/api/study/{}/settings',{}),('GET','/api/study/{}/analytics',None),
    ('POST','/api/study/{}/official-scores',{'score':600,'date':'2026-01-01','source':'Bluebook official practice'}),
    ('GET','/api/review/{}',None),('GET',f'/api/practice-question/{{}}/{Q["id"]}',None),
    ('PUT',f'/api/bookmarks/{{}}/{Q["id"]}',{'active':True}),('GET',f'/api/bookmarks/{{}}/{Q["id"]}',None),
    ('POST','/api/question-feedback/{}',{'questionId':Q['id'],'category':'other','message':'Please check this question.'})])
def test_study_endpoints_enforce_student_tokens(client,monkeypatch,method,path,body):
    sid=student(); other=student()
    monkeypatch.setattr(auth,'REQUIRE_AUTH',True); monkeypatch.setattr(auth,'SECRET_KEY','study-test-key')
    assert client.request(method,path.format(sid),json=body).status_code==403
    wrong={'X-Student-Token':auth.make_student_token(other)}
    assert client.request(method,path.format(sid),json=body,headers=wrong).status_code==403
    correct={'X-Student-Token':auth.make_student_token(sid)}
    assert client.request(method,path.format(sid),json=body,headers=correct).status_code<400

def test_consented_calibration_and_exports_use_first_attempts(client,monkeypatch):
    monkeypatch.setenv('MATHMIND_RESEARCH_TOKEN','calibration-test')
    monkeypatch.setenv('MATHMIND_EXPORT_KEY','study-export-key')
    headers={'X-Research-Token':'calibration-test'}
    assert client.get('/api/research-admin/calibration').status_code==403
    before=client.get('/api/research-admin/calibration',headers=headers).json()['observations']
    sid=student(); attempt(client,sid)
    assert client.get('/api/research-admin/calibration',headers=headers).json()['observations']==before
    client.post(f'/api/research/consent/{sid}',json={'consentVersion':'mathmind-study-v1'})
    q=BANK['cbv1_a-two-sides_02']
    payload={'studentId':sid,'questionId':q['id'],'selectedOptionId':q['correctOptionId'],'timeSpentSeconds':35}
    client.post('/api/attempts',json=payload); client.post('/api/attempts',json=payload)
    stats=client.get('/api/research-admin/calibration',headers=headers).json()
    assert stats['observations']==before+1 and sum(b['count'] for b in stats['bins'])==stats['observations']
    export=client.get(f'/api/research/export/{sid}').json()
    assert len(export['records'])==2 and sid not in json.dumps(export)
    first,retry=export['records']
    prior=update_mastery(PARAMS.p_init,True)
    assert first['firstAttempt'] and not retry['firstAttempt']
    assert first['masteryPrior']==pytest.approx(prior)
    assert first['predictedCorrect']==pytest.approx(prior*(1-PARAMS.p_slip)+(1-prior)*PARAMS.p_guess)
    assert 'firstAttempt' in client.get(f'/api/research/export/{sid}?format=csv').text
    assert len(client.get('/api/lessons').json())==19

def test_adaptive_selection_balances_exploration_and_due_review(client):
    sid=student()
    attempt(client,sid,False)
    for _ in range(2): attempt(client,sid)
    explored=client.get(f'/api/next-question/{sid}').json()
    assert explored['selectionReason']=='adaptive:skill-exploration'
    attempt(client,sid)
    with connect() as db:
        db.execute('UPDATE review_items SET due_at=? WHERE student_id=?',((datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat(),sid))
    chosen=client.get(f'/api/next-question/{sid}').json()
    assert chosen['id']==Q['id'] and chosen['selectionReason']=='adaptive:spaced-review'
    attempt(client,sid)
    with connect() as db:
        evidence=db.execute('SELECT policy FROM attempt_evidence e JOIN attempts a ON a.id=e.attempt_id WHERE a.student_id=? ORDER BY a.created_at DESC LIMIT 1',(sid,)).fetchone()
    assert evidence['policy']=='adaptive:spaced-review'
