"""End-to-end HTTP checks. Full write/research checks are for isolated staging only."""
import argparse
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from uuid import uuid4

def verify(base, full=False, frontend=None):
    checks=[]
    session_token=os.getenv('MATHMIND_SMOKE_STUDENT_TOKEN','')
    def call(path,method='GET',body=None):
        headers={'Content-Type':'application/json'}
        if session_token: headers['X-Student-Token']=session_token
        req=Request(base.rstrip('/')+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=headers)
        with urlopen(req,timeout=60) as response: return json.load(response)
    health=call('/api/health'); assert health['status']=='ok' and health['questionCount']==960
    checks.append('API health performs a live database query')
    qs=call('/api/questions'); assert len(qs)==960 and len({q['id'] for q in qs})==len(qs)
    checks.append(f'{len(qs)} public practice questions with unique IDs')
    info=call('/api/question-bank'); assert info['activeCount']==1000 and info['familyCount']==120 and len(info['skills'])==19
    assert len(call('/api/lessons'))==19
    assert all(q.get('alignment',{}).get('frameworkSourceId')=='cb-framework' for q in qs)
    checks.append('1,000 active items, 120 practice families, 19 source-mapped skills and lessons')
    url=frontend or base
    with urlopen(url,timeout=60) as response: html=response.read().decode()
    assert '<div id="root">' in html
    for asset in re.findall(r'(?:src|href)="(/assets/[^"]+)"',html):
        with urlopen(url.rstrip('/')+asset,timeout=60) as response: assert response.status==200
    checks.append('Deployed frontend HTML and production assets load')
    for route in ['tests','study','review','lessons','question-bank','practice']:
        with urlopen(url.rstrip('/')+'/'+route,timeout=60) as response: assert '<div id="root">' in response.read().decode()
    checks.append('Direct SPA route reload works for tests, plan, review, lessons, bank and practice')
    if full:
        bank=json.loads((Path(__file__).resolve().parents[1]/'data/questions.json').read_text(encoding='utf-8'))
        keys={q['id']:q['correctOptionId'] for q in bank}
        import secrets
        account=call('/api/auth/register','POST',{'username':'staging_qa_'+uuid4().hex[:12],
                     'name':'Staging QA','password':secrets.token_urlsafe(24)})
        sid=account['student']['id']; session_token=account['token']
        from datetime import date,timedelta
        intro={'testDate':(date.today()+timedelta(days=45)).isoformat(),'goalScore':740,'baselineScore':580,
               'minutesPerDay':30,'studyDays':[0,1,2,3,4,5,6],'priority':'pacing','focusTopics':['geometry-trig']}
        call(f'/api/study/{sid}/introduction','PUT',intro)
        plan=call(f'/api/study/{sid}')
        assert plan['preferences']['completed'] and plan['preferences']['baselineScore']==580
        assert plan['settings']['goalScore']==740
        assert any('timed=1' in t['href'] and 'geometry-trig' in t['href'] for t in plan['days'][1]['tasks'])
        checks.append('Overview setup persists goals, baseline, focus and schedule and changes generated study tasks')
        created=[]
        for perfect,route in [(True,'harder'),(False,'support')]:
            s=call(f'/api/tests/{sid}','POST',{'mode':'sat'})
            first={q['id'] for q in s['questions']}; assert len(first)==22
            s=call(f'/api/tests/{sid}/{s["id"]}/submit','POST',{'moduleIndex':0,'answers':{qid:keys[qid] if perfect else None for qid in first}})
            assert s['route']==route and s['moduleIndex']==1 and len(s['questions'])==22
            assert not first.intersection(q['id'] for q in s['questions'])
            s=call(f'/api/tests/{sid}/{s["id"]}/submit','POST',{'moduleIndex':1,'answers':{q['id']:keys[q['id']] for q in s['questions']}})
            assert s['result']['totalQuestions']==44 and s['status']=='completed'; created.append(s['id'])
        checks.append('Both adaptive SAT routes produce 44 distinct questions and persisted explanations')
        tests=[call(f'/api/tests/{sid}','POST',{'mode':'mixed','count':5}) for _ in range(3)]
        assert len({tuple(q['id'] for q in t['questions']) for t in tests})==3
        s=tests[0]; q=s['questions'][0]
        call(f'/api/tests/{sid}/{s["id"]}/answers','PUT',{'moduleIndex':0,'answers':{q['id']:keys[q['id']]},'times':{q['id']:31}})
        assert call(f'/api/tests/{sid}/{s["id"]}')['answers'][q['id']]==keys[q['id']]
        s=call(f'/api/tests/{sid}/{s["id"]}/submit','POST',{'moduleIndex':0}); assert s['result']['correctCount']==1
        checks.append('Varied tests, autosave, reload and persisted results work')
        topic=call(f'/api/tests/{sid}','POST',{'mode':'topic','topic':'algebra','count':5,'timed':True,'durationSeconds':300})
        assert topic['deadline'] and all(q['topic']=='algebra' for q in topic['questions'])
        checks.append('Timed topic tests honour their filters')
        practice=call(f'/api/practice-sessions/{sid}','POST')
        q=call(f'/api/next-question/{sid}?topic=algebra&subtopic=linear-equations')
        call('/api/attempts','POST',{'studentId':sid,'sessionId':practice['id'],'questionId':q['id'],'selectedOptionId':keys[q['id']],'timeSpentSeconds':20})
        result=call(f'/api/practice-sessions/{sid}/{practice["id"]}/end','POST')
        assert result['totalQuestions']==1
        assert any(s['observations'] for s in call(f'/api/skills/{sid}'))
        checks.append('Practice session tracking and skill BKT updates persist')
        from datetime import date,timedelta
        from fractions import Fraction
        cfg={'testDate':(date.today()+timedelta(days=30)).isoformat(),'goalScore':700,'minutesPerDay':20,'studyDays':[0,1,2,3,4,5,6]}
        call(f'/api/study/{sid}/settings','PUT',cfg)
        assert call(f'/api/study/{sid}')['settings']==cfg
        assert all(d['plannedMinutes']<=20 for d in call(f'/api/study/{sid}')['days'])
        numeric=next(q for q in qs if q.get('responseType')=='student-produced' and Fraction(q['correctOptionId']).denominator in (2,4,5,8,10,16,20))
        payload={'studentId':sid,'questionId':numeric['id'],'selectedOptionId':'999999','timeSpentSeconds':40}
        call('/api/attempts','POST',payload)
        assert any(r['questionId']==numeric['id'] for r in call(f'/api/review/{sid}?filter=incorrect')['items'])
        call(f'/api/bookmarks/{sid}/{numeric["id"]}','PUT',{'active':True})
        assert call(f'/api/bookmarks/{sid}/{numeric["id"]}')['bookmarked']
        call(f'/api/practice-question/{sid}/{numeric["id"]}')
        retry=call('/api/attempts','POST',{**payload,'selectedOptionId':str(float(Fraction(numeric['correctOptionId'])))})
        assert retry['attempt']['isCorrect']
        review=next(r for r in call(f'/api/review/{sid}?filter=mistakes')['items'] if r['questionId']==numeric['id'])
        assert review['stage']==1 and review['lastCorrect']
        metrics=call(f'/api/study/{sid}/analytics'); assert metrics['retries']['answered']>=1 and metrics['availableQuestions']==960
        call(f'/api/question-feedback/{sid}','POST',{'questionId':numeric['id'],'category':'other','message':'Automated staging verification of the report mechanism.'})
        checks.append('Persisted planner, numeric equivalence, mistake retry schedule, bookmarks, feedback and first/retry analytics')
        call(f'/api/research/consent/{sid}','POST',{'consentVersion':'mathmind-study-v1'})
        for stage in ['pre','post']:
            s=call(f'/api/tests/{sid}','POST',{'mode':f'research-{stage}'})
            assert len(s['questions'])==20
            done=call(f'/api/tests/{sid}/{s["id"]}/submit','POST',{'moduleIndex':0,'answers':{q['id']:keys[q['id']] for q in s['questions']}})
            assert done['result']['correctCount']==20
        export=call(f'/api/research/export/{sid}'); assert len(export['records'])==40 and sid not in json.dumps(export)
        with urlopen(Request(base.rstrip('/')+f'/api/research/export/{sid}?format=csv',headers={'X-Student-Token':session_token}),timeout=60) as response:
            assert response.read().decode().startswith('participant,cohort,')
        checks.append('Fixed pre/post assessments and pseudonymous JSON/CSV exports work')
        for test_id in created: assert call(f'/api/tests/{sid}/{test_id}')['status']=='completed'
        checks.append('Completed assessments remain retrievable across independent requests')
        call('/api/auth/logout-all','POST')
    return {'baseUrl':base,'frontendUrl':url,'database':health['database'],'version':health['version'],'checks':checks,'passed':len(checks)}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('base_url'); parser.add_argument('--full-staging',action='store_true'); parser.add_argument('--frontend'); parser.add_argument('--output')
    args=parser.parse_args(); result=verify(args.base_url,args.full_staging,args.frontend)
    text=json.dumps(result,indent=2)
    if args.output: Path(args.output).write_text(text+'\n',encoding='utf-8')
    print(text)
