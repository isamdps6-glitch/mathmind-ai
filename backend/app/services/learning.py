from datetime import datetime, timezone, date
from app.db.database import connect, IS_POSTGRES
from app.services.bkt import update_mastery, PARAMS
from app.services.questions import row_to_question
from uuid import uuid4
import json

TOPICS = ["algebra", "advanced-math", "data-analysis", "geometry-trig"]
ERRORS = ["conceptual", "calculation", "misinterpretation", "time-pressure"]

def ensure_student(student_id: str):
    now = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO students(id,name,email,grade_level,joined_at,cohort) VALUES (?,?,?,?,?,?)",
                   (student_id, "MathMind Student", "", "Grade 11", now, "adaptive"))
        for topic in TOPICS:
            db.execute("INSERT OR IGNORE INTO mastery(student_id,topic,probability,previous_probability,observations) VALUES (?,?,?,?,0)",
                       (student_id, topic, PARAMS.p_init, PARAMS.p_init))

def mastery_rows(student_id: str):
    ensure_student(student_id)
    with connect() as db:
        rows = db.execute("SELECT * FROM mastery WHERE student_id=?", (student_id,)).fetchall()
        acc = {r["topic"]: r for r in db.execute("SELECT topic, AVG(is_correct) acc, COUNT(*) n FROM attempts WHERE student_id=? GROUP BY topic", (student_id,)).fetchall()}
    result=[]
    for r in rows:
        a=acc.get(r["topic"])
        n=int(a["n"]) if a else 0
        accuracy=float(a["acc"]) if a else 0.0
        # UI evidence-count proxy; this is not posterior uncertainty from BKT.
        result.append({"topic":r["topic"],"mastery":r["probability"],"delta":r["probability"]-r["previous_probability"],
                       "accuracy":accuracy,"questionsAttempted":n,"confidence":min(0.95, r['observations']/(r['observations']+5))})
    return result

def record_attempt(payload: dict):
    ensure_student(payload['studentId'])
    with connect() as db:
        return record_attempt_in_transaction(db, payload)

def record_attempt_in_transaction(db, payload: dict, update_bkt=True):
    """Called in the owning session transaction, so retries cannot double-count."""
    student_id=payload['studentId']
    if IS_POSTGRES:
        # Different sessions for one learner must apply BKT observations in a
        # serial order, rather than both updating from the same old prior.
        db.execute('SELECT id FROM students WHERE id=? FOR UPDATE',(student_id,)).fetchone()
    q=db.execute('SELECT * FROM questions WHERE id=?',(payload['questionId'],)).fetchone()
    if not q: raise ValueError('Unknown question id')
    selected=payload.get('selectedOptionId')
    if selected is not None and selected not in {o['id'] for o in json.loads(q['options_json'])}:
        raise ValueError('Selected option does not belong to this question')
    sid=payload.get('sessionId')
    if sid:
        previous=db.execute('SELECT a.* FROM session_attempts s JOIN attempts a ON a.id=s.attempt_id WHERE s.session_id=? AND s.question_id=?',(sid,q['id'])).fetchone()
        if previous:
            return {'attempt':attempt_public(previous),'correctOptionId':q['correct_option_id'],
                    'explanationSteps':json.loads(q['explanation_json'])}
    correct=selected==q['correct_option_id']
    category=None if correct or selected is None else json.loads(q['distractor_labels_json']).get(selected)
    now=datetime.now(timezone.utc).isoformat()
    aid='att_'+uuid4().hex
    seconds=max(0,min(86400,int(payload.get('timeSpentSeconds',0))))
    db.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?)',
               (aid,student_id,q['id'],q['topic'],q['difficulty'],selected,int(correct),seconds,category,now))
    if sid: db.execute('INSERT INTO session_attempts VALUES (?,?,?)',(sid,q['id'],aid))
    catalog=db.execute('SELECT subtopic FROM question_catalog WHERE question_id=?',(q['id'],)).fetchone()
    skill=catalog['subtopic'] if catalog else q['topic']
    updated=None
    if update_bkt and selected is not None:
        # Skip unanswered items: absence of a response is not evidence of a misconception.
        db.execute('INSERT OR IGNORE INTO mastery VALUES (?,?,?,?,0)',(student_id,q['topic'],PARAMS.p_init,PARAMS.p_init))
        m=db.execute('SELECT * FROM mastery WHERE student_id=? AND topic=?',(student_id,q['topic'])).fetchone()
        prior=float(m['probability']); updated=update_mastery(prior,correct)
        db.execute('UPDATE mastery SET previous_probability=?, probability=?, observations=observations+1 WHERE student_id=? AND topic=?',
                   (prior,updated,student_id,q['topic']))
        db.execute('INSERT OR IGNORE INTO skill_mastery VALUES (?,?,?,?,?,0)',(student_id,q['topic'],skill,PARAMS.p_init,PARAMS.p_init))
        sm=db.execute('SELECT * FROM skill_mastery WHERE student_id=? AND topic=? AND subtopic=?',(student_id,q['topic'],skill)).fetchone()
        db.execute('UPDATE skill_mastery SET previous_probability=?, probability=?, observations=observations+1 WHERE student_id=? AND topic=? AND subtopic=?',
                   (sm['probability'],update_mastery(sm['probability'],correct),student_id,q['topic'],skill))
    attempt={'id':aid,'studentId':student_id,'questionId':q['id'],'topic':q['topic'],'difficulty':q['difficulty'],
             'selectedOptionId':selected,'isCorrect':correct,'timeSpentSeconds':seconds,'errorCategory':category,'createdAt':now}
    return {'attempt':attempt,'correctOptionId':q['correct_option_id'],'explanationSteps':json.loads(q['explanation_json']),
            'updatedMastery':{'topic':q['topic'],'mastery':updated} if updated is not None else None,
            'classificationMethod':'authored_distractor_metadata' if category else 'unclassified'}

def attempt_public(row):
    names={'student_id':'studentId','question_id':'questionId','selected_option_id':'selectedOptionId',
           'is_correct':'isCorrect','time_spent_seconds':'timeSpentSeconds','error_category':'errorCategory','created_at':'createdAt'}
    return {names.get(k,k):bool(row[k]) if k=='is_correct' else row[k] for k in row.keys()}

def choose_question(student_id: str, topic=None, exclude=None):
    """Choose for the weakest topic, avoiding attempted questions where possible.

    Difficulty is a transparent heuristic over the current BKT estimate. The
    selector prefers unseen questions at the target difficulty, then widens to
    other difficulties before repeating an already-attempted question. The
    ``exclude`` argument supports additional session-level exclusions.
    """
    return choose_skill_question(student_id,topic,exclude)

def skill_estimates(student_id):
    ensure_student(student_id)
    from app.services.questions import active_rows
    with connect() as db:
        skills={(r['topic'],r['subtopic']) for r in active_rows(db)}
        observed={(r['topic'],r['subtopic']):r for r in db.execute('SELECT * FROM skill_mastery WHERE student_id=?',(student_id,)).fetchall()}
    return [{'topic':t,'subtopic':s,'mastery':observed[(t,s)]['probability'] if (t,s) in observed else PARAMS.p_init,
             'observations':observed[(t,s)]['observations'] if (t,s) in observed else 0,
             'delta':observed[(t,s)]['probability']-observed[(t,s)]['previous_probability'] if (t,s) in observed else 0}
            for t,s in sorted(skills)]

def choose_skill_question(student_id, topic=None, exclude=None, subtopic=None):
    from app.services.questions import active_rows
    from random import SystemRandom
    estimates={(m['topic'],m['subtopic']):m for m in skill_estimates(student_id)}
    with connect() as db:
        rows=active_rows(db)
        cohort=db.execute('SELECT cohort FROM students WHERE id=?',(student_id,)).fetchone()['cohort']
        seen={r['question_id']:r['last_seen'] for r in db.execute(
            'SELECT question_id, MAX(created_at) last_seen FROM attempts WHERE student_id=? GROUP BY question_id',(student_id,)).fetchall()}
    pool=[r for r in rows if (not topic or r['topic']==topic) and (not subtopic or r['subtopic']==subtopic) and r['id'] not in set(exclude or [])]
    if not pool: raise ValueError('No questions remain for these filters')
    SystemRandom().shuffle(pool)
    def rank(q):
        m=estimates[(q['topic'],q['subtopic'])]
        desired=0 if m['mastery']<.45 else 1 if m['mastery']<.72 else 2
        if cohort=='conventional':
            rotation=topic or TOPICS[len(seen)%len(TOPICS)]
            return (q['id'] in seen,q['topic']!=rotation,q['difficulty']!='medium',seen.get(q['id'],''))
        return (q['id'] in seen,m['mastery'],abs(['easy','medium','hard'].index(q['difficulty'])-desired),seen.get(q['id'],''))
    return row_to_question(min(pool,key=rank))

def dashboard(student_id: str):
    ensure_student(student_id)
    with connect() as db:
        student=db.execute("SELECT * FROM students WHERE id=?",(student_id,)).fetchone()
        attempts=db.execute("SELECT * FROM attempts WHERE student_id=? ORDER BY created_at",(student_id,)).fetchall()
    mastery=mastery_rows(student_id)
    total=len(attempts); correct=sum(r["is_correct"] for r in attempts)
    dates=sorted({r["created_at"][:10] for r in attempts})
    streak=0
    today=date.today()
    for d in reversed(dates):
        day=date.fromisoformat(d)
        if (today-day).days==streak or (streak==0 and (today-day).days==1): streak+=1
        else: break
    # Group observed attempts by date for a simple, explicitly attempt-derived trend.
    by_day={}
    for a in attempts:
        day=a["created_at"][:10]; by_day.setdefault(day,[]).append(a["is_correct"])
    trend=[{"date":d,"accuracy":sum(v)/len(v),"questionsAnswered":len(v)} for d,v in sorted(by_day.items())]
    diffs=[]
    for diff in ["easy","medium","hard"]:
        group=[a for a in attempts if a["difficulty"]==diff]
        diffs.append({"difficulty":diff,"accuracy":sum(a["is_correct"] for a in group)/len(group) if group else 0,"attempted":len(group)})
    recs=[]
    for m in sorted(mastery,key=lambda x:x["mastery"])[:2]:
        recs.append({"id":f"rec_{m['topic']}","topic":m["topic"],"title":f"Strengthen {m['topic'].replace('-', ' ').title()}",
                     "reason":"This topic currently has your lowest estimated mastery." if m["questionsAttempted"] else "Complete practice questions to establish an initial mastery estimate.",
                     "priority":"high" if m["mastery"]<0.4 else "medium"})
    return {"student":{"id":student["id"],"name":student["name"],"email":student["email"],"gradeLevel":student["grade_level"],
                       "joinedAt":student["joined_at"],"avatarInitials":("".join(part[0] for part in student["name"].split()[:2]) or "MS").upper(),"cohort":student["cohort"]},
            "overallMastery":sum(m["mastery"] for m in mastery)/len(mastery),"overallAccuracy":correct/total if total else 0,
            "questionsCompleted":total,"streakDays":streak,"masteryByTopic":mastery,"accuracyOverTime":trend,
            "difficultyPerformance":diffs,"recommendations":recs,"recentSessions":session_history(student_id)[:5]}

def session_history(student_id):
    with connect() as db:
        rows=db.execute('SELECT * FROM learning_sessions WHERE student_id=? ORDER BY started_at DESC',(student_id,)).fetchall()
        observed={}
        for r in db.execute('SELECT s.session_id,a.topic,a.selected_option_id,a.is_correct FROM session_attempts s JOIN attempts a ON a.id=s.attempt_id WHERE a.student_id=?',(student_id,)).fetchall():
            v=observed.setdefault(r['session_id'],{'answeredCount':0,'correctCount':0,'total':0,'topics':set()})
            v['answeredCount']+=int(r['selected_option_id'] is not None); v['correctCount']+=r['is_correct']; v['total']+=1; v['topics'].add(r['topic'])
    sessions=[]
    for r in rows:
        s=json.loads(r['state_json']); result=s.get('result',{})
        if not result:
            v=observed.get(r['id'],{})
            result={**v,'accuracy':v.get('correctCount',0)/v['total'] if v.get('total') else 0,'topics':list(v.get('topics',[]))}
        sessions.append({'id':r['id'],'studentId':student_id,'mode':r['mode'],'startedAt':r['started_at'],'endedAt':r['ended_at'],
                         'questionsAnswered':result.get('answeredCount',0),'correctCount':result.get('correctCount',0),
                         'accuracy':result.get('accuracy',0),'topics':result.get('topics',[]),'status':r['status']})
    return sessions

def insights(student_id: str):
    ensure_student(student_id)
    with connect() as db:
        rows=db.execute("SELECT topic,error_category,COUNT(*) n FROM attempts WHERE student_id=? AND error_category IS NOT NULL GROUP BY topic,error_category",(student_id,)).fetchall()
    counts={e:0 for e in ERRORS}; misconceptions=[]
    for r in rows:
        counts[r["error_category"]]+=r["n"]
        misconceptions.append({"id":f"{r['topic']}_{r['error_category']}","topic":r["topic"],
          "description":f"{r['error_category'].replace('-', ' ').title()} signals recorded from selected distractors.",
          "occurrences":r["n"],"errorCategory":r["error_category"]})
    mastery=mastery_rows(student_id)
    weakest=sorted(mastery,key=lambda x:x["mastery"])[:3]
    trends=[{"topic":m["topic"],"previous":m["mastery"]-m["delta"],"current":m["mastery"]} for m in mastery]
    recs=[{"id":f"ins_{m['topic']}","topic":m["topic"],"title":f"Practise {m['topic'].replace('-', ' ').title()}",
           "reason":"Build more evidence in this topic; its current mastery estimate is comparatively low.","priority":"high" if m["mastery"]<.4 else "medium"} for m in weakest]
    return {"errorBreakdown":counts,"misconceptions":misconceptions,"weakestTopics":weakest,"masteryTrend":trends,"recommendations":recs}
