"""Persistent study planning and review; scheduling is a transparent fixed heuristic."""
import json
import math
from datetime import datetime,timezone,date,timedelta
from uuid import uuid4
from app.db.database import connect,IS_POSTGRES
from app.core.config import ROOT_DIR
from app.services.learning import ensure_student,skill_estimates
from app.services.questions import active_rows,question_row,row_to_question

def stamp(): return datetime.now(timezone.utc)

def update_review(db,student,qid,aid,correct,created):
    previous=db.execute('SELECT * FROM review_items WHERE student_id=? AND question_id=?',(student,qid)).fetchone()
    if correct and not previous: return
    stage=min(4,previous['stage']+1) if correct else 0
    wrongs=(previous['wrong_count'] if previous else 0)+int(not correct)
    due=(datetime.fromisoformat(created)+timedelta(days=[1,3,7,14,30][stage])).isoformat()
    db.execute('INSERT INTO review_items VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(student_id,question_id) DO UPDATE SET '
               'last_attempt_id=excluded.last_attempt_id,due_at=excluded.due_at,stage=excluded.stage,wrong_count=excluded.wrong_count,'
               'last_correct=excluded.last_correct,updated_at=excluded.updated_at',
               (student,qid,aid,due,stage,wrongs,int(correct),created))

def restore_historical_reviews(student):
    """Build missing review rows from immutable history; never replay BKT."""
    with connect() as db:
        # Serialize with new attempts so a delayed backfill cannot replace a
        # freshly scheduled retry. Existing review rows are always authoritative.
        if IS_POSTGRES: db.execute('SELECT id FROM students WHERE id=? FOR UPDATE',(student,)).fetchone()
        else: db.execute('UPDATE students SET id=id WHERE id=?',(student,))
        existing={r['question_id'] for r in db.execute('SELECT question_id FROM review_items WHERE student_id=?',(student,)).fetchall()}
        rows=db.execute('SELECT a.* FROM attempts a LEFT JOIN question_catalog c ON c.question_id=a.question_id '
            'WHERE a.student_id=? AND a.selected_option_id IS NOT NULL AND (c.research_only=0 OR c.question_id IS NULL) '
            'ORDER BY a.created_at,a.id',(student,)).fetchall()
        candidates={r['question_id'] for r in rows if not r['is_correct']} - existing
        for row in rows:
            if row['question_id'] in candidates:
                update_review(db,student,row['question_id'],row['id'],bool(row['is_correct']),row['created_at'])

def review_list(student,filter='due',limit=50,offset=0):
    ensure_student(student)
    restore_historical_reviews(student)
    with connect() as db:
        reserved={r['question_id'] for r in db.execute('SELECT question_id FROM question_catalog WHERE research_only=1').fetchall()}
        reviews={r['question_id']:r for r in db.execute('SELECT * FROM review_items WHERE student_id=?',(student,)).fetchall()}
        bookmarks={r['question_id'] for r in db.execute('SELECT question_id FROM question_bookmarks WHERE student_id=? AND active=1',(student,)).fetchall()}
        seen={r['question_id'] for r in db.execute('SELECT DISTINCT question_id FROM attempts WHERE student_id=? AND selected_option_id IS NOT NULL',(student,)).fetchall()}
        rows=active_rows(db)
        ids={r['id'] for r in rows}
        rows += [question_row(db,qid) for qid in reviews.keys()|bookmarks if qid not in ids and qid not in reserved]
    current=stamp().isoformat(); items=[]
    for q in rows:
        if not q or q['id'] in reserved: continue
        item=reviews.get(q['id']); bookmarked=q['id'] in bookmarks
        if filter=='due' and (not item or item['due_at']>current): continue
        if filter=='incorrect' and (not item or item['last_correct']): continue
        if filter=='mistakes' and not item: continue
        if filter=='bookmarked' and not bookmarked: continue
        if filter=='unseen' and q['id'] in seen: continue
        info=row_to_question(q)
        items.append({'questionId':q['id'],'prompt':q['prompt'],'topic':q['topic'],'subtopic':q['subtopic'],
                      'difficulty':q['difficulty'],'responseType':info.get('responseType','multiple-choice'),
                      'bookmarked':bookmarked,'dueAt':item['due_at'] if item else None,
                      'wrongCount':item['wrong_count'] if item else 0,'stage':item['stage'] if item else None,
                      'lastCorrect':bool(item['last_correct']) if item else None,'seen':q['id'] in seen,'archived':q['id'] not in ids})
    items.sort(key=lambda q:(q['dueAt'] or '9999',q['questionId']))
    return {'items':items[offset:offset+limit],'total':len(items),'filter':filter,'offset':offset}

def bookmark(student,qid,active):
    ensure_student(student)
    if not practice_question(student,qid): return False
    with connect() as db:
        q=question_row(db,qid)
        if not q: return False
        catalog=db.execute('SELECT research_only FROM question_catalog WHERE question_id=?',(qid,)).fetchone()
        if catalog and catalog['research_only']: return False
        db.execute('INSERT INTO question_bookmarks VALUES (?,?,?,?) ON CONFLICT(student_id,question_id) DO UPDATE SET active=excluded.active,updated_at=excluded.updated_at',
                   (student,qid,int(active),stamp().isoformat()))
    return True

def practice_question(student,qid):
    ensure_student(student)
    with connect() as db:
        q=question_row(db,qid)
        catalog=db.execute('SELECT * FROM question_catalog WHERE question_id=?',(qid,)).fetchone()
        attempted=db.execute('SELECT id FROM attempts WHERE student_id=? AND question_id=?',(student,qid)).fetchone()
    if not q or not catalog or catalog['research_only'] or not(catalog['active'] or attempted): return None
    return row_to_question(q)

def settings(student,payload=None):
    ensure_student(student)
    with connect() as db:
        if payload is not None:
            db.execute('INSERT INTO study_settings VALUES (?,?,?,?,?) ON CONFLICT(student_id) DO UPDATE SET '
                       'test_date=excluded.test_date,goal_score=excluded.goal_score,minutes_per_day=excluded.minutes_per_day,study_days_json=excluded.study_days_json',
                       (student,payload.get('testDate'),payload['goalScore'],payload['minutesPerDay'],json.dumps(payload['studyDays'])))
        row=db.execute('SELECT * FROM study_settings WHERE student_id=?',(student,)).fetchone()
    return {'testDate':row['test_date'] if row else None,'goalScore':row['goal_score'] if row else 700,
            'minutesPerDay':row['minutes_per_day'] if row else 25,'studyDays':json.loads(row['study_days_json']) if row else [0,2,4,6]}

def progress_analytics(student):
    ensure_student(student)
    with connect() as db:
        rows=db.execute('SELECT a.*,c.subtopic FROM attempts a LEFT JOIN question_catalog c ON c.question_id=a.question_id '
                        'WHERE a.student_id=? AND a.selected_option_id IS NOT NULL AND (c.research_only=0 OR c.question_id IS NULL) ORDER BY a.created_at,a.id',(student,)).fetchall()
        scores=db.execute('SELECT score,taken_on,source FROM official_practice_scores WHERE student_id=? ORDER BY taken_on DESC',(student,)).fetchall()
        available=db.execute('SELECT COUNT(*) n FROM question_catalog WHERE active=1 AND research_only=0').fetchone()['n']
        available_ids={r['id'] for r in active_rows(db)}
    seen=set(); first=[]; retry=[]; by_skill={}; trend={}
    for row in rows:
        is_first=row['question_id'] not in seen
        (first if is_first else retry).append(row); seen.add(row['question_id'])
        skill=row['subtopic'] or row['topic']; b=by_skill.setdefault(skill,{'subtopic':skill,'topic':row['topic'],'answered':0,'correct':0,'seconds':0,'firstAnswered':0,'firstCorrect':0,'retryAnswered':0,'retryCorrect':0})
        b['answered']+=1; b['correct']+=row['is_correct']; b['seconds']+=row['time_spent_seconds']
        b['firstAnswered' if is_first else 'retryAnswered']+=1; b['firstCorrect' if is_first else 'retryCorrect']+=row['is_correct']
        t=trend.setdefault(row['created_at'][:10],{'date':row['created_at'][:10],'answered':0,'correct':0,'firstAnswered':0,'firstCorrect':0})
        t['answered']+=1; t['correct']+=row['is_correct']; t['firstAnswered']+=int(is_first); t['firstCorrect']+=row['is_correct']*int(is_first)
    def summary(group): return {'answered':len(group),'accuracy':sum(r['is_correct'] for r in group)/len(group) if group else None,
                                'averageSeconds':sum(r['time_spent_seconds'] for r in group)/len(group) if group else None}
    return {'firstAttempts':summary(first),'retries':summary(retry),'uniqueQuestions':len(seen & available_ids),'historicalUniqueQuestions':len(seen),'availableQuestions':available,
            'skills':list(by_skill.values()),'trend':list(trend.values())[-30:],
            'officialScores':[{'score':r['score'],'date':r['taken_on'],'source':r['source'],'verification':'user-reported'} for r in scores],
            'scoreNotice':'Goals and user-entered official practice scores are shown as external anchors. Practice accuracy is not converted to a SAT score.'}

def preferences(student):
    with connect() as db: row=db.execute('SELECT detail_json FROM study_preferences WHERE student_id=?',(student,)).fetchone()
    return json.loads(row['detail_json']) if row else {'completed':False,'priority':'balanced','focusTopics':[],'baselineScore':None}

def save_introduction(student,payload):
    ensure_student(student)
    details={k:payload[k] for k in ('priority','focusTopics','baselineScore')}
    details['completed']=True
    with connect() as db:
        db.execute('INSERT INTO study_settings VALUES (?,?,?,?,?) ON CONFLICT(student_id) DO UPDATE SET test_date=excluded.test_date,goal_score=excluded.goal_score,minutes_per_day=excluded.minutes_per_day,study_days_json=excluded.study_days_json',
            (student,payload['testDate'],payload['goalScore'],payload['minutesPerDay'],json.dumps(payload['studyDays'])))
        db.execute('INSERT INTO study_preferences VALUES (?,?) ON CONFLICT(student_id) DO UPDATE SET detail_json=excluded.detail_json',(student,json.dumps(details)))

def skill_name(skill):
    lessons=json.loads((ROOT_DIR/'data/lessons.json').read_text(encoding='utf-8'))
    return next((l['title'] for l in lessons if l['id']==skill),skill.replace('-',' '))

def study_plan(student):
    cfg=settings(student); estimates=skill_estimates(student); metrics=progress_analytics(student)
    weak=sorted(estimates,key=lambda m:(m['mastery'],m['observations']))
    prefs=preferences(student)
    if prefs['focusTopics']:
        weak=sorted(weak,key=lambda m:m['topic'] not in prefs['focusTopics'])
    due=review_list(student,'due',limit=1)['total']; days=[]; today=date.today()
    cold=metrics['firstAttempts']['answered']<5
    for offset in range(14):
        day=today+timedelta(days=offset)
        if day.weekday() not in cfg['studyDays'] or cfg['testDate'] and day>date.fromisoformat(cfg['testDate']): continue
        index=len(days); target=weak[index%len(weak)] if weak else None; budget=cfg['minutesPerDay']; tasks=[]
        if index==0 and cold:
            count=5 if budget<20 else 12; minutes=min(budget,8 if count==5 else 19)
            tasks.append({'kind':'diagnostic','title':f'Take a {count}-question diagnostic','minutes':minutes,'href':f'/tests?mode=diagnostic&count={count}'})
            budget-=minutes
        if due and budget>=4:
            minutes=min(budget//2, min(due,5)*2)
            tasks.append({'kind':'review','title':'Review due mistakes','minutes':minutes,'href':'/review?filter=due'}); budget-=minutes
        if target and budget>=5:
            lesson_minutes=min(6,budget-2) if prefs['priority']=='foundations' else 3
            tasks.append({'kind':'lesson','title':'Learn: '+skill_name(target['subtopic']),'minutes':lesson_minutes,'href':'/lessons?skill='+target['subtopic']}); budget-=lesson_minutes
        if target and budget>=2:
            count=max(1,budget*60//95)
            pacing=prefs['priority']=='pacing' and budget>=8
            href=(f'/tests?mode=topic&topic={target["topic"]}&subtopic={target["subtopic"]}&count={max(5,min(12,count))}&timed=1&seconds={budget*60}' if pacing else f'/practice?topic={target["topic"]}&subtopic={target["subtopic"]}')
            tasks.append({'kind':'drill','title':('Timed practice: ' if pacing else f'Practise {count} '+('question: ' if count==1 else 'questions: '))+skill_name(target['subtopic']),'minutes':budget,
                          'href':href})
        days.append({'date':day.isoformat(),'tasks':tasks,'plannedMinutes':sum(t['minutes'] for t in tasks)})
        if len(days)==7: break
    return {'settings':cfg,'preferences':prefs,'days':days,'dueReviews':due,'coldStart':cold,'analytics':metrics,
            'notice':'A flexible heuristic plan based on observed skill evidence and your available time; it is not a prediction of your SAT score.'}

def calibration():
    with connect() as db:
        rows=db.execute('SELECT e.predicted_correct,a.is_correct,e.policy FROM attempt_evidence e JOIN attempts a ON a.id=e.attempt_id '
                        'JOIN research_participants p ON p.student_id=a.student_id WHERE a.created_at>=p.enrolled_at '
                        'AND e.first_attempt=1 AND e.predicted_correct IS NOT NULL').fetchall()
    bins=[]
    for low in [0,.2,.4,.6,.8]:
        group=[r for r in rows if min(4,int(r['predicted_correct']*5))==round(low*5)]
        bins.append({'lower':low,'upper':round(low+.2,1),'count':len(group),
                     'meanPrediction':sum(r['predicted_correct'] for r in group)/len(group) if group else None,
                     'observedAccuracy':sum(r['is_correct'] for r in group)/len(group) if group else None})
    return {'observations':len(rows),'brierScore':sum((r['predicted_correct']-r['is_correct'])**2 for r in rows)/len(rows) if rows else None,
            'logLoss':-sum(r['is_correct']*math.log(max(1e-9,r['predicted_correct']))+(1-r['is_correct'])*math.log(max(1e-9,1-r['predicted_correct'])) for r in rows)/len(rows) if rows else None,
            'bins':bins,'notice':'Descriptive calibration diagnostics on consented first attempts only. Parameters are uncalibrated; targeted practice and small samples limit interpretation.'}
