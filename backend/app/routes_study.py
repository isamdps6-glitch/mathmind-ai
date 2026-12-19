import json
from datetime import date
from typing import Literal
from uuid import uuid4
from fastapi import APIRouter,Depends,HTTPException,Header,Query
from pydantic import BaseModel,Field,model_validator
from app.core.auth import require_student
from app.core.config import ROOT_DIR
from app.db.database import connect
from app.services import study,research

router=APIRouter()

class Settings(BaseModel):
    testDate: date | None=None
    goalScore: int=Field(default=700,ge=200,le=800)
    minutesPerDay: int=Field(default=25,ge=10,le=180)
    studyDays: list[int]=Field(default_factory=lambda:[0,2,4,6],min_length=1,max_length=7)
    @model_validator(mode='after')
    def valid(self):
        if self.testDate and self.testDate<date.today(): raise ValueError('Choose today or a future test date')
        if any(d<0 or d>6 for d in self.studyDays) or len(set(self.studyDays))!=len(self.studyDays): raise ValueError('Choose distinct study days from Monday to Sunday')
        return self

@router.get('/api/study/{student_id}')
def plan(student_id:str=Depends(require_student)): return study.study_plan(student_id)

@router.put('/api/study/{student_id}/settings')
def save_settings(payload:Settings,student_id:str=Depends(require_student)):
    study.settings(student_id,payload.model_dump(mode='json'))
    return study.study_plan(student_id)

class Introduction(Settings):
    baselineScore: int | None=Field(default=None,ge=200,le=800)
    priority: Literal['balanced','foundations','pacing']='balanced'
    focusTopics: list[Literal['algebra','advanced-math','data-analysis','geometry-trig']]=Field(default_factory=list,max_length=4)
    @model_validator(mode='after')
    def unique_topics(self):
        if len(set(self.focusTopics))!=len(self.focusTopics): raise ValueError('Choose each focus area once')
        return self

@router.put('/api/study/{student_id}/introduction')
def introduction(payload:Introduction,student_id:str=Depends(require_student)):
    study.save_introduction(student_id,payload.model_dump(mode='json'))
    return study.study_plan(student_id)

class OfficialScore(BaseModel):
    score: int=Field(ge=200,le=800)
    date: date
    source: Literal['Bluebook official practice','College Board official score']
    @model_validator(mode='after')
    def valid(self):
        if self.date>date.today(): raise ValueError('A reported score cannot be dated in the future')
        return self

@router.post('/api/study/{student_id}/official-scores',status_code=201)
def add_score(payload:OfficialScore,student_id:str=Depends(require_student)):
    study.ensure_student(student_id)
    with connect() as db: db.execute('INSERT INTO official_practice_scores VALUES (?,?,?,?,?)',
        ('score_'+uuid4().hex,student_id,payload.score,payload.date.isoformat(),payload.source))
    return {'recorded':True,'verification':'user-reported'}

@router.get('/api/study/{student_id}/analytics')
def analytics(student_id:str=Depends(require_student)): return study.progress_analytics(student_id)

@router.get('/api/review/{student_id}')
def review(filter:Literal['due','incorrect','mistakes','bookmarked','unseen']='due',limit:int=Query(default=30,ge=1,le=1500),offset:int=Query(default=0,ge=0),student_id:str=Depends(require_student)):
    return study.review_list(student_id,filter,limit,offset)

@router.get('/api/practice-question/{student_id}/{question_id}')
def specific_question(question_id:str,student_id:str=Depends(require_student)):
    q=study.practice_question(student_id,question_id)
    if not q: raise HTTPException(404,'Question is not available for this practice session')
    return q

class Bookmark(BaseModel): active:bool=True

@router.put('/api/bookmarks/{student_id}/{question_id}')
def bookmark(question_id:str,payload:Bookmark,student_id:str=Depends(require_student)):
    if not study.bookmark(student_id,question_id,payload.active): raise HTTPException(404,'Question is not available for bookmarking')
    return {'questionId':question_id,'bookmarked':payload.active}

@router.get('/api/bookmarks/{student_id}/{question_id}')
def bookmark_status(question_id:str,student_id:str=Depends(require_student)):
    with connect() as db: row=db.execute('SELECT active FROM question_bookmarks WHERE student_id=? AND question_id=?',(student_id,question_id)).fetchone()
    return {'questionId':question_id,'bookmarked':bool(row['active']) if row else False}

class Feedback(BaseModel):
    questionId: str=Field(min_length=1,max_length=100)
    category: Literal['answer','wording','diagram','explanation','other']
    message: str=Field(min_length=5,max_length=1000)
    @model_validator(mode='after')
    def valid(self):
        self.message=self.message.strip()
        if len(self.message)<5: raise ValueError('Describe the issue in at least five characters')
        return self

@router.post('/api/question-feedback/{student_id}',status_code=201)
def feedback(payload:Feedback,student_id:str=Depends(require_student)):
    if not study.practice_question(student_id,payload.questionId): raise HTTPException(404,'Question is not available')
    fid='feedback_'+uuid4().hex
    with connect() as db: db.execute('INSERT INTO question_feedback VALUES (?,?,?,?,?,?)',
        (fid,student_id,payload.questionId,payload.category,payload.message.strip(),study.stamp().isoformat()))
    return {'id':fid,'status':'recorded','notice':'Feedback is recorded for review; submission does not automatically change the answer key.'}

@router.get('/api/lessons')
def lessons(): return json.loads((ROOT_DIR/'data/lessons.json').read_text(encoding='utf-8'))

@router.get('/api/research-admin/calibration')
def calibration(x_research_token:str | None=Header(default=None)):
    research.require_research(x_research_token)
    return study.calibration()
