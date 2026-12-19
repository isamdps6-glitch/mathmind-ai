import json
from typing import Literal
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, model_validator
from app.core.auth import require_student
from app.db.database import connect
from app.services import testing, research
from app.services.learning import skill_estimates, ensure_student

router=APIRouter()
Topic=Literal['algebra','advanced-math','data-analysis','geometry-trig']

class TestConfig(BaseModel):
    mode: Literal['sat','mixed','topic','diagnostic','research-pre','research-post']='mixed'
    count: int=Field(default=12,ge=5,le=44)
    topic: Topic | None=None
    subtopic: str | None=Field(default=None,max_length=100)
    timed: bool=False
    durationSeconds: int=Field(default=1140,ge=60,le=7200)
    @model_validator(mode='after')
    def check(self):
        if self.mode=='topic' and not self.topic: raise ValueError('Topic tests require a topic')
        if self.mode in {'sat','research-pre','research-post'} and (self.topic or self.subtopic): raise ValueError('This mode uses a fixed domain blueprint')
        return self

class Answers(BaseModel):
    moduleIndex: int=Field(ge=0,le=1)
    answers: dict[str,str | None]=Field(default_factory=dict,max_length=44)
    times: dict[str,int]=Field(default_factory=dict,max_length=44)
    @model_validator(mode='after')
    def check_times(self):
        if any(v<0 or v>86400 for v in self.times.values()): raise ValueError('Invalid answer time')
        return self

@router.post('/api/tests/{student_id}',status_code=201)
def start_test(payload:TestConfig,student_id:str=Depends(require_student)):
    return testing.create_session(student_id,payload.model_dump())

@router.get('/api/tests/{student_id}/{session_id}')
def get_test(session_id:str,student_id:str=Depends(require_student)):
    return testing.operate_session(student_id,session_id)

@router.put('/api/tests/{student_id}/{session_id}/answers')
def save_answers(session_id:str,payload:Answers,student_id:str=Depends(require_student)):
    return testing.operate_session(student_id,session_id,payload.model_dump())

@router.post('/api/tests/{student_id}/{session_id}/submit')
def submit_module(session_id:str,payload:Answers,student_id:str=Depends(require_student)):
    return testing.operate_session(student_id,session_id,payload.model_dump(),submit=True)

@router.get('/api/skills/{student_id}')
def skills(student_id:str=Depends(require_student)):
    return skill_estimates(student_id)

@router.post('/api/practice-sessions/{student_id}',status_code=201)
def start_practice(student_id:str=Depends(require_student)):
    ensure_student(student_id); sid='ses_'+uuid4().hex; stamp=datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute('INSERT INTO learning_sessions VALUES (?,?,?,?,?,?,?)',(sid,student_id,'adaptive',stamp,None,'active',
                   json.dumps({'kind':'practice','modules':[{'startedAt':stamp}],'durationSeconds':None})))
    return {'id':sid}

@router.post('/api/practice-sessions/{student_id}/{session_id}/end')
def end_practice(session_id:str,student_id:str=Depends(require_student)):
    with connect() as db:
        row,state=testing.lock_session(db,session_id,student_id)
        if state.get('kind')!='practice': raise HTTPException(422,'Not a practice session')
        if row['status']=='active':
            state['modules'][0]['endedAt']=datetime.now(timezone.utc).isoformat()
            state['result']=testing.build_result(db,row,state)
            testing.persist(db,session_id,state,'completed')
        return state['result']

class Consent(BaseModel):
    consentVersion: str

@router.post('/api/research/consent/{student_id}')
def consent(payload:Consent,student_id:str=Depends(require_student)):
    return research.enroll(student_id,payload.consentVersion)

@router.get('/api/research/consent/{student_id}')
def consent_status(student_id:str=Depends(require_student)):
    with connect() as db:
        row=db.execute('SELECT * FROM research_participants WHERE student_id=?',(student_id,)).fetchone()
    return {'enrolled':row is not None,'consentVersion':row['consent_version'] if row else None}

@router.get('/api/research/export/{student_id}')
def self_export(format:Literal['json','csv']='json',student_id:str=Depends(require_student)):
    return export_response(research.export_records(student_id),format)

def export_response(data,format):
    return Response(research.as_csv(data) if format=='csv' else json.dumps(data),
        media_type='text/csv' if format=='csv' else 'application/json',
        headers={'Content-Disposition':f'attachment; filename="mathmind-research.{format}"','Cache-Control':'no-store'})

@router.get('/api/research-admin/export')
def admin_export(format:Literal['json','csv']='json',x_research_token:str | None=Header(default=None)):
    research.require_research(x_research_token)
    return export_response(research.export_records(),format)

@router.get('/api/research-admin/analytics')
def admin_analytics(x_research_token:str | None=Header(default=None)):
    research.require_research(x_research_token)
    return research.analytics()
