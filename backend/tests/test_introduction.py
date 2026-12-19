from datetime import date,timedelta
from uuid import uuid4
from fastapi.testclient import TestClient
import pytest
from app.main import app
from app.db.database import connect
import app.core.auth as auth

def payload(priority='balanced'):
    return {'testDate':(date.today()+timedelta(days=45)).isoformat(),'goalScore':740,'minutesPerDay':30,'studyDays':[0,1,2,3,4,5,6],
            'baselineScore':580,'priority':priority,'focusTopics':['geometry-trig']}

@pytest.mark.parametrize('priority',['balanced','foundations','pacing'])
def test_introduction_persists_and_changes_the_generated_routine(priority):
    sid='intro_'+uuid4().hex
    with TestClient(app) as c:
        assert not c.get(f'/api/study/{sid}').json()['preferences']['completed']
        res=c.put(f'/api/study/{sid}/introduction',json=payload(priority))
        assert res.status_code==200,res.text
        plan=c.get(f'/api/study/{sid}').json()
        assert plan['preferences']=={'completed':True,'priority':priority,'baselineScore':580,'focusTopics':['geometry-trig']}
        assert plan['settings']['goalScore']==740
        assert all(d['plannedMinutes']<=30 for d in plan['days'])
        tasks=plan['days'][1]['tasks']
        lesson=next(t for t in tasks if t['kind']=='lesson')
        drill=next(t for t in tasks if t['kind']=='drill')
        assert 'geometry-trig' in drill['href']
        assert ('timed=1' in drill['href'])==(priority=='pacing')
        assert lesson['minutes']==(6 if priority=='foundations' else 3)
        c.put(f'/api/study/{sid}/introduction',json=payload(priority))
        with connect() as db:
            assert db.execute('SELECT COUNT(*) n FROM study_preferences WHERE student_id=?',(sid,)).fetchone()['n']==1
            assert db.execute('SELECT COUNT(*) n FROM attempts WHERE student_id=?',(sid,)).fetchone()['n']==0
            assert db.execute('SELECT COUNT(*) n FROM official_practice_scores WHERE student_id=?',(sid,)).fetchone()['n']==0
        assert not c.get(f'/api/study/intro_other_{uuid4().hex}').json()['preferences']['completed']
        for bad in [{'goalScore':900},{'baselineScore':100},{'priority':'magic'},{'focusTopics':['calculus']},{'studyDays':[]}]:
            assert c.put(f'/api/study/{sid}/introduction',json={**payload(priority),**bad}).status_code==422
        assert c.get(f'/api/study/{sid}').json()['preferences']==plan['preferences']

def test_introduction_uses_existing_authentication_gate(monkeypatch):
    sid='private_'+uuid4().hex
    monkeypatch.setattr(auth,'REQUIRE_AUTH',True); monkeypatch.setattr(auth,'SECRET_KEY','intro-test-key')
    with TestClient(app) as c:
        assert c.put(f'/api/study/{sid}/introduction',json=payload()).status_code==403
        assert c.put(f'/api/study/{sid}/introduction',json=payload(),headers={'X-Student-Token':auth.make_student_token('another')}).status_code==403
        assert c.put(f'/api/study/{sid}/introduction',json=payload(),headers={'X-Student-Token':auth.make_student_token(sid)}).status_code==200
