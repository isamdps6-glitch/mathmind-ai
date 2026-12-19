"""Consent-scoped observed analytics. Synthetic CSVs are never imported here."""
import csv
import io
import json
import os
import hmac
from hashlib import sha256
from datetime import datetime, timezone
from fastapi import HTTPException
from app.core import config
from app.db.database import connect
from app.services.learning import ensure_student

def require_research(token):
    expected=os.getenv('MATHMIND_RESEARCH_TOKEN','')
    if not expected: raise HTTPException(503,'Research administrator access is not configured')
    if not token or not hmac.compare_digest(token,expected): raise HTTPException(403,'Research administrator access required')

def enroll(student, consent):
    if consent!='mathmind-study-v1': raise HTTPException(422,'Unsupported consent version')
    ensure_student(student)
    with connect() as db:
        # Cohort is assigned by the study administrator; a participant cannot self-select it here.
        row=db.execute('SELECT cohort FROM students WHERE id=?',(student,)).fetchone()
        db.execute('INSERT OR IGNORE INTO research_participants VALUES (?,?,?,?)',
                   (student,row['cohort'],consent,datetime.now(timezone.utc).isoformat()))
    return {'enrolled':True,'consentVersion':consent}

def export_records(student=None):
    key=os.getenv('MATHMIND_EXPORT_KEY','') or config.SECRET_KEY
    if not key: raise HTTPException(503,'Set MATHMIND_EXPORT_KEY to enable stable pseudonymous exports')
    def pseudo(value): return hmac.new(key.encode(),str(value).encode(),sha256).hexdigest()[:24]
    with connect() as db:
        participants=db.execute('SELECT * FROM research_participants'+(' WHERE student_id=?' if student else ''),(student,) if student else ()).fetchall()
        records=[]
        for p in participants:
            rows=db.execute('SELECT a.*,sa.session_id,ls.mode,c.subtopic,e.skill_prior,e.skill_posterior,e.predicted_correct,e.first_attempt,e.policy,e.response_type FROM attempts a '
                'LEFT JOIN session_attempts sa ON sa.attempt_id=a.id LEFT JOIN learning_sessions ls ON ls.id=sa.session_id '
                'LEFT JOIN question_catalog c ON c.question_id=a.question_id LEFT JOIN attempt_evidence e ON e.attempt_id=a.id '
                'WHERE a.student_id=? AND a.created_at>=? ORDER BY a.created_at',(p['student_id'],p['enrolled_at'])).fetchall()
            for r in rows:
                records.append({'participant':pseudo(p['student_id']),'cohort':p['cohort'],'consentVersion':p['consent_version'],
                    'session':pseudo(r['session_id']) if r['session_id'] else '', 'attempt':pseudo(r['id']),
                    'mode':r['mode'] or 'practice','question':r['question_id'],'topic':r['topic'],'difficulty':r['difficulty'],
                    'correct':bool(r['is_correct']),'answered':r['selected_option_id'] is not None,'seconds':r['time_spent_seconds'],
                    'errorCategory':r['error_category'],'date':r['created_at'][:10], 'subtopic':r['subtopic'],
                    'firstAttempt':bool(r['first_attempt']) if r['first_attempt'] is not None else None,
                    'masteryPrior':r['skill_prior'],'masteryPosterior':r['skill_posterior'],'predictedCorrect':r['predicted_correct'],
                    'selectionPolicy':r['policy'],'responseType':r['response_type']})
    return {'schemaVersion':'mathmind-observed-v1','dataStatus':'Observed consented records; pseudonymised, not irreversibly anonymous.',
            'records':records}

def as_csv(data):
    stream=io.StringIO(newline='')
    fields=['participant','cohort','consentVersion','session','attempt','mode','question','topic','difficulty','correct','answered','seconds','errorCategory','date',
            'subtopic','firstAttempt','masteryPrior','masteryPosterior','predictedCorrect','selectionPolicy','responseType']
    writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(data['records'])
    return stream.getvalue()

def analytics():
    with connect() as db:
        participants=db.execute('SELECT * FROM research_participants').fetchall()
        output=[]
        for p in participants:
            sessions=db.execute('SELECT * FROM learning_sessions WHERE student_id=? AND started_at>=?',(p['student_id'],p['enrolled_at'])).fetchall()
            tests={r['mode']:json.loads(r['state_json']).get('result',{}) for r in sessions if r['status']=='completed' and r['mode'].startswith('research-')}
            output.append({'cohort':p['cohort'],'sessions':len(sessions),'completedSessions':sum(r['status']=='completed' for r in sessions),
                           'pre':tests.get('research-pre',{}).get('accuracy'),'post':tests.get('research-post',{}).get('accuracy')})
    cohorts=[]
    for cohort in ['adaptive','conventional']:
        rows=[r for r in output if r['cohort']==cohort]; paired=[r for r in rows if r['pre'] is not None and r['post'] is not None]
        cohorts.append({'cohort':cohort,'participants':len(rows),'sessions':sum(r['sessions'] for r in rows),
                        'completedSessions':sum(r['completedSessions'] for r in rows),'pairedAssessments':len(paired),
                        'meanPre':sum(r['pre'] for r in paired)/len(paired) if paired else None,
                        'meanPost':sum(r['post'] for r in paired)/len(paired) if paired else None})
    return {'dataStatus':'Observed consented activity only; descriptive summaries do not establish treatment effects.',
            'participants':len(output),'cohorts':cohorts}
