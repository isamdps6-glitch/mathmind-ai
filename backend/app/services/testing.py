"""Persistent, separately timed modules. Routing is an uncalibrated practice heuristic."""
import json
from datetime import datetime, timezone, timedelta
from random import SystemRandom
from uuid import uuid4
from fastapi import HTTPException
from app.db.database import connect, IS_POSTGRES
from app.core.config import ROOT_DIR
from app.services.questions import active_rows, public_question, question_row
from app.services.numeric import parse_numeric
from app.services.learning import ensure_student, record_attempt_in_transaction, TOPICS

FORMS=json.loads((ROOT_DIR/'data/research_forms.json').read_text(encoding='utf-8'))
RNG=SystemRandom()

def canonical_skill(skill):
    return {'linear-equations':'linear-one','statistics':'one-variable-data','expressions':'equivalent-expressions',
            'exponents':'equivalent-expressions','radicals':'nonlinear-equations','quadratics':'nonlinear-equations',
            'exponential-functions':'nonlinear-functions','functions':'nonlinear-functions','rational-expressions':'equivalent-expressions',
            'ratios-rates':'ratios-units','units':'ratios-units','data-models':'two-variable-data','area':'area-volume',
            'volume':'area-volume','angles':'lines-triangles','similarity':'lines-triangles','absolute-value':'nonlinear-equations',
            'circle-equations':'circles','coordinate-geometry':'right-triangles'}.get(skill,skill)

def now(): return datetime.now(timezone.utc)

def lock_session(db, sid, student):
    row=db.execute('SELECT * FROM learning_sessions WHERE id=? AND student_id=?'+(' FOR UPDATE' if IS_POSTGRES else ''),(sid,student)).fetchone()
    if not row: raise HTTPException(404,'Session not found')
    if not IS_POSTGRES:
        # Acquire the SQLite write lock before reading state to serialize competing submissions.
        db.execute('UPDATE learning_sessions SET status=status WHERE id=?',(sid,))
        row=db.execute('SELECT * FROM learning_sessions WHERE id=?',(sid,)).fetchone()
    return row,json.loads(row['state_json'])

def generate_module(db, count, topic=None, exclude=(), route='balanced', subtopic=None, spr_count=None):
    subtopic=canonical_skill(subtopic)
    excluded=set(exclude)
    all_rows=active_rows(db)
    def meta(q): return json.loads(q['detail_json']) if q['detail_json'] else {}
    # A test should assess different structures, not neighbouring number variants.
    prior_families={meta(q).get('familyId') for q in all_rows if q['id'] in excluded}
    pool=[r for r in all_rows if r['id'] not in excluded and (not topic or r['topic']==topic)
          and (not subtopic or r['subtopic']==subtopic) and (not meta(r).get('familyId') or meta(r)['familyId'] not in prior_families)]
    if len(pool)<count: raise HTTPException(422,f'Only {len(pool)} questions are available for these filters')
    RNG.shuffle(pool)
    quotas={topic:count} if topic else dict(zip(TOPICS,[8,8,3,3])) if count==22 else {t:count//4+(i<count%4) for i,t in enumerate(TOPICS)}
    chosen=[]; used_families=set()
    numeric_targets=dict(zip(TOPICS,[2,2,1,1 if spr_count==6 else 0])) if spr_count is not None else {}
    distribution={'balanced':['easy','medium','medium','hard'], 'harder':['hard','hard','medium','hard'],
                  'support':['easy','easy','medium','easy']}[route]
    for t,n in quotas.items():
        candidates=[r for r in pool if r['topic']==t]
        for i in range(n):
            if not candidates: break
            desired=distribution[i%4]
            diverse=[r for r in candidates if meta(r).get('familyId') not in used_families]
            available=diverse or candidates
            if spr_count is not None:
                numeric=i<numeric_targets.get(t,0)
                formatted=[r for r in available if (meta(r).get('responseType')=='student-produced')==numeric]
                if formatted: available=formatted
            q=next((r for r in available if r['difficulty']==desired),available[0])
            chosen.append(q); candidates.remove(q)
            used_families.add(meta(q).get('familyId'))
    chosen += [r for r in pool if r['id'] not in {q['id'] for q in chosen}][:count-len(chosen)]
    # Order easy to hard within a module; random order within each level remains varied.
    chosen.sort(key=lambda r:['easy','medium','hard'].index(r['difficulty']))
    return [q['id'] for q in chosen]

def create_session(student, config):
    ensure_student(student)
    mode=config['mode']; research=mode.startswith('research-')
    started=now(); sid='ses_'+uuid4().hex
    with connect() as db:
        if research:
            if IS_POSTGRES:
                db.execute('SELECT id FROM students WHERE id=? FOR UPDATE',(student,)).fetchone()
            else:
                db.execute('UPDATE students SET id=id WHERE id=?',(student,))
            if not db.execute('SELECT * FROM research_participants WHERE student_id=?',(student,)).fetchone():
                raise HTTPException(403,'Record research consent before starting a fixed assessment')
            stage=mode.split('-')[1]
            previous=db.execute("SELECT id FROM learning_sessions WHERE student_id=? AND mode=? AND status='completed'",(student,mode)).fetchone()
            if previous: raise HTTPException(409,'This fixed research assessment is already complete')
            active=db.execute("SELECT * FROM learning_sessions WHERE student_id=? AND mode=? AND status='active'",(student,mode)).fetchone()
            if active:
                return view(db,active['id'],student,mode,'active',json.loads(active['state_json']))
            if stage=='post' and not db.execute("SELECT id FROM learning_sessions WHERE student_id=? AND mode='research-pre' AND status='completed'",(student,)).fetchone():
                raise HTTPException(409,'Complete the fixed pre-assessment before the post-assessment')
            form=FORMS[stage]; ids=form['questionIds']; duration=form['durationSeconds']
        else:
            count=22 if mode=='sat' else config['count']
            ids=generate_module(db,count,config.get('topic'),subtopic=config.get('subtopic'),spr_count=5 if mode=='sat' else None)
            duration=2100 if mode=='sat' else config.get('durationSeconds') if config.get('timed') else None
        state={'config':config,'moduleIndex':0,'route':'balanced','modules':[{'questionIds':ids,'answers':{},'times':{},
              'startedAt':started.isoformat(),'deadline':(started+timedelta(seconds=duration)).isoformat() if duration else None}],
               'durationSeconds':duration,'researchVersion':FORMS['pre']['version'] if research else None}
        db.execute('INSERT INTO learning_sessions VALUES (?,?,?,?,?,?,?)',(sid,student,mode,started.isoformat(),None,'active',json.dumps(state)))
        return view(db,sid,student,mode,'active',state)

def view(db,sid,student,mode,status,state):
    module=state['modules'][state['moduleIndex']]
    questions=[]
    if status=='active':
        for qid in module['questionIds']:
            row=question_row(db,qid)
            questions.append(public_question(row))
    return {'id':sid,'studentId':student,'mode':mode,'status':status,'moduleIndex':state['moduleIndex'],
            'moduleCount':2 if mode=='sat' else 1,'route':state['route'],'questions':questions,
            'answers':module['answers'],'times':module['times'],'deadline':module['deadline'],
            'serverNow':now().isoformat(),'result':state.get('result'),'researchVersion':state.get('researchVersion')}

def persist(db,sid,state,status='active'):
    db.execute('UPDATE learning_sessions SET state_json=?,status=?,ended_at=? WHERE id=?',
               (json.dumps(state),status,now().isoformat() if status!='active' else None,sid))

def finalize_module(db,row,state):
    module=state['modules'][state['moduleIndex']]
    correct=0
    for qid in module['questionIds']:
        res=record_attempt_in_transaction(db,{'studentId':row['student_id'],'questionId':qid,'sessionId':row['id'],
            'selectedOptionId':module['answers'].get(qid),'timeSpentSeconds':module['times'].get(qid,0),'selectionPolicy':'assessment:'+row['mode']},
            update_bkt=not row['mode'].startswith('research-'))
        correct+=int(res['attempt']['isCorrect'])
    module['endedAt']=now().isoformat()
    if row['mode']=='sat' and state['moduleIndex']==0:
        state['route']='harder' if correct>=14 else 'support'
        ids=generate_module(db,22,exclude=module['questionIds'],route=state['route'],spr_count=6)
        stamp=now()
        state['modules'].append({'questionIds':ids,'answers':{},'times':{},'startedAt':stamp.isoformat(),
                                 'deadline':(stamp+timedelta(seconds=2100)).isoformat()})
        state['moduleIndex']=1
        persist(db,row['id'],state)
        return 'active'
    state['result']=build_result(db,row,state)
    persist(db,row['id'],state,'completed')
    return 'completed'

def build_result(db,row,state):
    rows=db.execute('SELECT a.*,q.prompt,q.options_json,q.correct_option_id,q.explanation_json,c.subtopic,m.detail_json '
                    'FROM session_attempts s JOIN attempts a ON a.id=s.attempt_id JOIN questions q ON q.id=a.question_id '
                    'JOIN question_catalog c ON c.question_id=q.id LEFT JOIN question_metadata m ON m.question_id=q.id '
                    'WHERE s.session_id=? ORDER BY a.created_at,a.id',(row['id'],)).fetchall()
    outcomes=[]; topics={}; skills={}; errors={}
    for r in rows:
        for key,bucket in [(r['topic'],topics),(r['subtopic'],skills)]:
            b=bucket.setdefault(key,{'total':0,'correct':0,'answered':0})
            b['total']+=1; b['correct']+=r['is_correct']; b['answered']+=int(r['selected_option_id'] is not None)
        if r['error_category']: errors[r['error_category']]=errors.get(r['error_category'],0)+1
        outcomes.append({'question':{'id':r['question_id'],'topic':r['topic'],'subtopic':r['subtopic'],'difficulty':r['difficulty'],
                         'prompt':r['prompt'],'options':json.loads(r['options_json']),'correctOptionId':r['correct_option_id'],
                         'explanationSteps':json.loads(r['explanation_json']),**(json.loads(r['detail_json']) if r['detail_json'] else {})},
                         'selectedOptionId':r['selected_option_id'],'isCorrect':bool(r['is_correct']),
                         'timeSpentSeconds':r['time_spent_seconds'],'errorCategory':r['error_category']})
    total=len(rows); correct=sum(r['is_correct'] for r in rows)
    from app.services.study import skill_name
    recommendations=[{'subtopic':skill,'title':'Practise '+skill_name(skill),
                      'reason':f'{v["correct"]} of {v["total"]} correct; work through explanations, then try five focused questions.'}
                     for skill,v in sorted(skills.items(),key=lambda x:x[1]['correct']/x[1]['total']) if v['correct']/v['total']<.8][:4]
    return {'totalQuestions':total,'answeredCount':sum(r['selected_option_id'] is not None for r in rows),
            'correctCount':correct,'accuracy':correct/total if total else 0,'topicPerformance':topics,'subtopicPerformance':skills,
            'topics':list(topics),'errorBreakdown':errors,'outcomes':outcomes,'recommendations':recommendations,
            'totalTimeSeconds':sum(min((datetime.fromisoformat(m['endedAt'])-datetime.fromisoformat(m['startedAt'])).total_seconds(),
                                      state['durationSeconds'] or 86400) for m in state['modules']),
            'scoreNotice':'Practice accuracy only; this is not an official or calibrated SAT scaled score.'}

def operate_session(student,sid,payload=None,submit=False):
    with connect() as db:
        row,state=lock_session(db,sid,student)
        if state.get('kind')=='practice': raise HTTPException(422,'Use the practice-session endpoint for this session')
        status=row['status']
        if status!='active': return view(db,sid,student,row['mode'],status,state)
        module=state['modules'][state['moduleIndex']]
        expired=module['deadline'] and now()>=datetime.fromisoformat(module['deadline'])
        if expired:
            status=finalize_module(db,row,state)
        elif payload:
            if payload['moduleIndex']<state['moduleIndex']: return view(db,sid,student,row['mode'],status,state)
            if payload['moduleIndex']!=state['moduleIndex']: raise HTTPException(409,'Module changed; reload this session')
            ids=set(module['questionIds']); answers=payload.get('answers',{}); times=payload.get('times',{})
            if not set(answers).issubset(ids) or not set(times).issubset(ids): raise HTTPException(422,'Question does not belong to this module')
            for qid,selected in answers.items():
                q=question_row(db,qid); detail=json.loads(q['detail_json']) if q['detail_json'] else {}
                if detail.get('responseType')=='student-produced':
                    if selected is not None:
                        try: parse_numeric(selected)
                        except ValueError as exc: raise HTTPException(422,str(exc)) from exc
                elif selected is not None and selected not in {o['id'] for o in json.loads(q['options_json'])}: raise HTTPException(422,'Invalid option')
            module['answers'].update(answers); module['times'].update(times)
            if submit: status=finalize_module(db,row,state)
            else: persist(db,sid,state)
        return view(db,sid,student,row['mode'],status,state)
