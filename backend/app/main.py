from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app.core.config import CORS_ORIGINS, DEFAULT_STUDENT_ID
from app.core.auth import require_student, authorize_student
from app.db.database import init_db, connect
from app.services.questions import seed_questions
from app.services.learning import dashboard, ensure_student, insights, record_attempt, choose_question

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_questions()
    ensure_student(DEFAULT_STUDENT_ID)
    with connect() as db:
        db.execute("UPDATE students SET name=?, email=?, grade_level=? WHERE id=? AND name='MathMind Student'",
                   ("Arham Aamir", "", "Grade 11", DEFAULT_STUDENT_ID))
    yield

app=FastAPI(title="MathMind AI API",version="1.0.0",description="Research-oriented adaptive mathematics learning backend. Initial BKT parameters are uncalibrated; research outputs remain empty until real study data exists.",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=CORS_ORIGINS,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

class AttemptPayload(BaseModel):
    studentId: str = Field(min_length=1,max_length=100)
    questionId: str = Field(min_length=1,max_length=100)
    selectedOptionId: str | None = None
    timeSpentSeconds: int = Field(ge=0,le=86400)

@app.get("/")
def root():
    return {"name":"MathMind AI API","version":"1.0.0","docs":"/docs"}

@app.get("/api/health")
def health():
    from app.core.config import REQUIRE_AUTH
    from app.db.database import IS_POSTGRES
    return {"status":"ok","service":"mathmind-ai-api","database":"postgres" if IS_POSTGRES else "sqlite",
            "studentAuth":"enforced" if REQUIRE_AUTH else "disabled_demo_mode",
            "models":{"bkt":"configured_defaults_unvalidated","error_classifier":"metadata_baseline_only","adaptive_selector":"bkt_mastery_heuristic"}}

@app.get("/api/dashboard/{student_id}")
def get_dashboard(student_id: str = Depends(require_student)):
    return dashboard(student_id)

@app.get("/api/questions")
def get_questions(count: int | None = Query(default=None,ge=1,le=100)):
    with connect() as db:
        rows=db.execute("SELECT * FROM questions ORDER BY CASE topic WHEN 'algebra' THEN 1 WHEN 'advanced-math' THEN 2 WHEN 'data-analysis' THEN 3 ELSE 4 END, difficulty").fetchall()
    from app.services.questions import row_to_question
    questions=[row_to_question(r) for r in rows]
    return questions[:count] if count else questions

@app.get("/api/next-question/{student_id}")
def next_question(topic: str | None = None, exclude: str | None = None, student_id: str = Depends(require_student)):
    allowed={"algebra","advanced-math","data-analysis","geometry-trig"}
    if topic and topic not in allowed:
        raise HTTPException(422,"Unknown topic")
    try:
        return choose_question(student_id,topic,[x for x in (exclude or "").split(",") if x])
    except Exception as exc:
        raise HTTPException(500,str(exc))

@app.post("/api/attempts")
def create_attempt(payload: AttemptPayload, x_student_token: str | None = Header(default=None)):
    authorize_student(payload.studentId, x_student_token)
    try:
        return record_attempt(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(404 if "Unknown question" in str(exc) else 422,str(exc))

@app.get("/api/insights/{student_id}")
def get_insights(student_id: str = Depends(require_student)):
    return insights(student_id)

@app.get("/api/sessions/{student_id}")
def get_sessions(student_id: str = Depends(require_student)):
    ensure_student(student_id)
    # The current frontend does not submit session boundaries. Returning an
    # empty list is more honest than inventing session groupings from attempts.
    return []

@app.get("/api/research")
def get_research():
    # No participant study has been run. Return zero/empty aggregates rather
    # than fabricated cohort effects or simulated research conclusions.
    return {"prePostComparison":[],"masteryImprovement":[],"errorReduction":[],"engagement":[],
            "summary":{"participants":0,"studyWeeks":0,"avgMasteryGainAdaptive":0,"avgMasteryGainConventional":0,
                       "avgErrorReductionAdaptive":0,"avgErrorReductionConventional":0},
            "dataStatus":"No research participants or study results have been recorded."}

@app.get("/api/assessment/sample")
def sample_assessment():
    return {"id":"assessment_not_run","studentId":DEFAULT_STUDENT_ID,"sessionId":"","completedAt":datetime.now(timezone.utc).isoformat(),
            "totalQuestions":0,"correctCount":0,"accuracy":0,"totalTimeSeconds":0,"topicPerformance":[],
            "strengths":[],"weaknesses":[],"errorBreakdown":{"conceptual":0,"calculation":0,"misinterpretation":0,"time-pressure":0},
            "dataStatus":"No diagnostic assessment has been submitted to the backend yet."}
