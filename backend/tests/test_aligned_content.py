import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.questions import load_seed_questions,seed_questions
from app.db.database import connect
from scripts.check_aligned_bank import verify

BANK=load_seed_questions()
ALIGNED=[q for q in BANK if q.get('source')=='original-cb-aligned-v1']
ROOT=Path(__file__).resolve().parents[2]

@pytest.mark.parametrize('question',ALIGNED,ids=lambda q:q['id'])
def test_exact_and_symbolic_answer_verification(question): verify(question)

def test_curriculum_coverage_provenance_and_format():
    assert len(ALIGNED)==960
    assert len({q['familyId'] for q in ALIGNED})==120
    assert all(n==8 for n in Counter(q['familyId'] for q in ALIGNED).values())
    assert len({q['alignment']['skillId'] for q in ALIGNED})==19
    assert Counter(q['topic'] for q in ALIGNED)=={'algebra':336,'advanced-math':336,'data-analysis':144,'geometry-trig':144}
    assert 200<=sum(q['responseType']=='student-produced' for q in ALIGNED)<=250
    sources=json.loads((ROOT/'backend/data/official_sources.json').read_text(encoding='utf-8'))
    ids={s['id'] for s in sources['sources']}
    assert all(q['alignment']['sourceId'] in ids and q['alignment']['frameworkSourceId'] in ids for q in ALIGNED)
    assert all(s['url'].startswith('https://satsuite.collegeboard.org/') for s in sources['sources'])

def test_research_and_historical_content_remain_immutable():
    original=json.loads((ROOT/'docs/recovery/pre-alignment-281.json').read_text(encoding='utf-8'))
    current={q['id']:q for q in BANK}
    fields=('topic','difficulty','prompt','options','correctOptionId','explanationSteps','subtopic','expectedTimeSeconds')
    for q in original:
        assert all(current[q['id']][f]==q[f] for f in fields)
    forms=json.loads((ROOT/'backend/data/research_forms.json').read_text(encoding='utf-8'))
    reserved={qid for f in forms.values() for qid in f['questionIds']}
    assert {q['id'] for q in BANK if q['active'] and q.get('source')!='original-cb-aligned-v1'}==reserved

def test_selection_retires_old_items_but_keeps_history():
    with TestClient(app) as c:
        with connect() as db: old=dict(db.execute('SELECT * FROM questions WHERE id=?',('c65_alg_001',)).fetchone())
        seed_questions()
        with connect() as db:
            assert dict(db.execute('SELECT * FROM questions WHERE id=?',('c65_alg_001',)).fetchone())==old
            assert db.execute('SELECT active FROM question_catalog WHERE question_id=?',('c65_alg_001',)).fetchone()['active']==0
        qs=c.get('/api/questions').json(); assert len(qs)==960
        info=c.get('/api/question-bank').json(); assert info['activeCount']==1000 and info['familyCount']==120

def test_numeric_entry_equivalent_forms_and_rejection():
    q=next(q for q in ALIGNED if q['responseType']=='student-produced' and '/' in q['correctOptionId'] and Fraction(q['correctOptionId']).denominator in (2,4,5,8,10,16,20,40))
    with TestClient(app) as c:
        sid='numeric_'+uuid4().hex
        value=str(float(Fraction(q['correctOptionId'])))
        result=c.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':value,'timeSpentSeconds':30})
        assert result.status_code==200 and result.json()['attempt']['isCorrect']
        for bad in ['1/0','nan','Infinity','1e9','2+2','<script>']:
            assert c.post('/api/attempts',json={'studentId':sid,'questionId':q['id'],'selectedOptionId':bad,'timeSpentSeconds':30}).status_code==422

def test_sat_format_mix_and_family_diversity():
    keys={q['id']:q['correctOptionId'] for q in BANK}
    with TestClient(app) as c:
        sid='format_'+uuid4().hex
        first=c.post(f'/api/tests/{sid}',json={'mode':'sat'}).json()
        assert sum(q.get('responseType')=='student-produced' for q in first['questions'])==5
        assert len({q['familyId'] for q in first['questions']})==22
        second=c.post(f'/api/tests/{sid}/{first["id"]}/submit',json={'moduleIndex':0,'answers':{q['id']:keys[q['id']] for q in first['questions']}}).json()
        assert sum(q.get('responseType')=='student-produced' for q in second['questions'])==6
        assert len({q['familyId'] for q in second['questions']})==22
        assert not {q['familyId'] for q in first['questions']}.intersection(q['familyId'] for q in second['questions'])
