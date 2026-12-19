from datetime import datetime,timedelta,timezone
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import connect
from app.services.questions import load_seed_questions

def test_existing_attempts_restore_mistakes_without_changing_mastery_or_history():
    bank={q['id']:q for q in load_seed_questions()}; q=bank['c65_alg_001']; sid='historical_'+uuid4().hex
    wrong=next(o['id'] for o in q['options'] if o['id']!=q['correctOptionId'])
    with TestClient(app) as c:
        for selected in [wrong,q['correctOptionId']]:
            assert c.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':selected,'timeSpentSeconds':30}).status_code==200
        with connect() as db:
            rows=db.execute('SELECT * FROM attempts WHERE student_id=? ORDER BY created_at',(sid,)).fetchall()
            old=datetime.now(timezone.utc)-timedelta(days=8)
            for i,row in enumerate(rows):
                db.execute('UPDATE attempts SET created_at=? WHERE id=?',((old+timedelta(days=i)).isoformat(),row['id']))
            # Represents an installation with old attempts and no new review table rows.
            db.execute('DELETE FROM review_items WHERE student_id=?',(sid,))
            history=[dict(r) for r in db.execute('SELECT * FROM attempts WHERE student_id=? ORDER BY created_at',(sid,)).fetchall()]
            mastery=[dict(r) for r in db.execute('SELECT * FROM mastery WHERE student_id=? ORDER BY topic',(sid,)).fetchall()]
        data=c.get(f'/api/review/{sid}?filter=due').json()
        assert data['total']==1
        item=data['items'][0]
        assert item['questionId']==q['id'] and item['archived'] and item['lastCorrect'] and item['stage']==1 and item['wrongCount']==1
        assert datetime.fromisoformat(item['dueAt'])==old+timedelta(days=4)
        assert c.get(f'/api/practice-question/{sid}/{q["id"]}').status_code==200
        assert c.get(f'/api/review/{sid}?filter=mistakes').json()['items'][0]==item
        with connect() as db:
            assert [dict(r) for r in db.execute('SELECT * FROM attempts WHERE student_id=? ORDER BY created_at',(sid,)).fetchall()]==history
            assert [dict(r) for r in db.execute('SELECT * FROM mastery WHERE student_id=? ORDER BY topic',(sid,)).fetchall()]==mastery
        retry=c.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':q['correctOptionId'],'timeSpentSeconds':20})
        assert retry.status_code==200
        assert c.get(f'/api/review/{sid}?filter=mistakes').json()['items'][0]['stage']==2
