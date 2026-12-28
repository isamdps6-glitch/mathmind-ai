from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app.core.config import CORS_ORIGINS, DEFAULT_STUDENT_ID
from app.core.auth import require_student, authorize_student
from app.db.database import init_db, connect
from app.services.questions import seed_questions
from app.services.questions import active_rows
from app.services.learning import session_history, record_attempt_in_transaction
from app.services.testing import lock_session
from app.routes_tests import router as testing_router
from app.routes_study import router as study_router
from app.routes_accounts import router as accounts_router
from pathlib import Path
import os
from fastapi.responses import FileResponse
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.staticfiles import StaticFiles
from app.services.learning import dashboard, ensure_student, insights, record_attempt

@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.core.config import ALLOW_UNAUTHENTICATED_DEMO
    if os.getenv('RENDER') and ALLOW_UNAUTHENTICATED_DEMO:
        raise RuntimeError('Anonymous fixture access is forbidden on hosted services')
    from app.services.model_validation import current_model
    current_model()  # Fail closed rather than mislabel mastery under an unknown model.
    init_db()
    seed_questions()
    ensure_student(DEFAULT_STUDENT_ID)
    yield

app=FastAPI(title="MathMind AI API",version="2.0.0",description="Research-oriented adaptive mathematics learning backend. Initial BKT parameters are uncalibrated; research analytics use observed consented activity only.",lifespan=lifespan)
app.include_router(testing_router)
app.include_router(study_router)
app.include_router(accounts_router)

@app.exception_handler(RequestValidationError)
async def safe_validation_error(request, exc):
    if request.url.path.startswith('/api/auth/'):
        # Pydantic normally echoes invalid input; never reflect passwords/codes.
        return JSONResponse(status_code=422, content={'detail': 'Check your account fields: username 3–32 allowed characters, password 15–128 characters, and a nonempty display name when registering.'})
    return await request_validation_exception_handler(request, exc)

@app.middleware('http')
async def private_api_responses(request, call_next):
    # A deployment-safe write freeze for the final consistent database copy.
    # Block reads too: several learner GETs initialise or update stored state.
    if (os.getenv('MATHMIND_MAINTENANCE', 'false').strip().lower() == 'true'
            and request.url.path.startswith('/api/') and request.url.path != '/api/health'):
        response = JSONResponse(status_code=503, content={'detail': 'MathMind is briefly under maintenance. Keep this page open and retry shortly.'}, headers={'Retry-After': '30'})
    else:
        response = await call_next(request)
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

# Keep CORS outside the maintenance guard so the separate frontend can read
# the temporary 503 response rather than reporting an opaque network failure.
app.add_middleware(CORSMiddleware,allow_origins=CORS_ORIGINS,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

class AttemptPayload(BaseModel):
    studentId: str = Field(min_length=1,max_length=100)
    questionId: str = Field(min_length=1,max_length=100)
    selectedOptionId: str | None = Field(default=None,max_length=40)
    timeSpentSeconds: int = Field(ge=0,le=86400)
    sessionId: str | None = Field(default=None,max_length=100)

@app.get("/")
def root():
    if DIST.is_dir(): return FileResponse(DIST/'index.html')
    return {"name":"MathMind AI API","version":"2.0.0","docs":"/docs"}

@app.get("/api/health")
def health():
    from app.core.config import ALLOW_UNAUTHENTICATED_DEMO
    from app.db.database import IS_POSTGRES
    with connect() as db:
        # Health polling needs a count, not every prompt/answer/explanation.
        # Aggregate in PostgreSQL to conserve the external database's free egress.
        count=db.execute('SELECT COUNT(*) AS total FROM questions q '
                         'JOIN question_catalog c ON c.question_id=q.id '
                         'WHERE c.active=1 AND c.research_only=0').fetchone()['total']
    return {"status":"maintenance" if os.getenv('MATHMIND_MAINTENANCE', 'false').strip().lower() == 'true' else "ok","version":"2.0.0","questionCount":count,"service":"mathmind-ai-api","database":"postgres" if IS_POSTGRES else "sqlite",
            "studentAuth":"disabled_demo_mode" if ALLOW_UNAUTHENTICATED_DEMO else "accounts_required",
            "models":{"bkt":"configured_defaults_unvalidated","error_classifier":"metadata_baseline_only","adaptive_selector":"bkt_mastery_heuristic"}}

@app.get('/healthz', include_in_schema=False)
def process_health():
    # Startup already verifies the DB and seeds the bank. Render's frequent
    # process probes must not keep a scale-to-zero database awake between visits.
    # /api/health remains the real DB readiness check used by the frontend.
    return {'status': 'ok'}

@app.get("/api/dashboard/{student_id}")
def get_dashboard(student_id: str = Depends(require_student)):
    return dashboard(student_id)

@app.get("/api/questions")
def get_questions(count: int | None = Query(default=None,ge=1,le=1500)):
    with connect() as db:
        rows=active_rows(db)
    from app.services.questions import row_to_question
    questions=[row_to_question(r) for r in rows]
    return questions[:count] if count else questions

@app.get('/api/question-bank')
def bank_information():
    from app.services.questions import question_bank_summary
    return question_bank_summary()

@app.get("/api/next-question/{student_id}")
def next_question(topic: str | None = None, subtopic: str | None = None, exclude: str | None = None, filter: str | None=None, student_id: str = Depends(require_student)):
    allowed={"algebra","advanced-math","data-analysis","geometry-trig"}
    if topic and topic not in allowed:
        raise HTTPException(422,"Unknown topic")
    if filter and filter not in {'unseen','incorrect','bookmarked','due'}: raise HTTPException(422,'Unknown practice filter')
    try:
        from app.services.learning import choose_skill_question
        return choose_skill_question(student_id,topic,[x for x in (exclude or "").split(",") if x],subtopic,filter)
    except ValueError as exc:
        raise HTTPException(404,str(exc))

@app.post("/api/attempts")
def create_attempt(payload: AttemptPayload, x_student_token: str | None = Header(default=None)):
    authorize_student(payload.studentId, x_student_token)
    try:
        with connect() as db:
            catalog=db.execute('SELECT research_only FROM question_catalog WHERE question_id=?',(payload.questionId,)).fetchone()
            if catalog and catalog['research_only']: raise HTTPException(422,'Held-out items can only be submitted within a fixed research assessment')
        if payload.sessionId:
            with connect() as db:
                row,state=lock_session(db,payload.sessionId,payload.studentId)
                if state.get('kind')!='practice' or row['status']!='active': raise HTTPException(409,'Practice session is closed')
                available=payload.questionId in {r['id'] for r in active_rows(db)}
                if not available:
                    previous=db.execute('SELECT id FROM attempts WHERE student_id=? AND question_id=? LIMIT 1',(payload.studentId,payload.questionId)).fetchone()
                    if not previous: raise HTTPException(422,'Question is not available for practice')
                return record_attempt_in_transaction(db,payload.model_dump())
        return record_attempt(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(404 if "Unknown question" in str(exc) else 422,str(exc))

@app.get("/api/insights/{student_id}")
def get_insights(student_id: str = Depends(require_student)):
    return insights(student_id)

@app.get("/api/sessions/{student_id}")
def get_sessions(student_id: str = Depends(require_student)):
    ensure_student(student_id)
    return session_history(student_id)

@app.get("/api/research")
def get_research():
    # No participant study has been run. Return zero/empty aggregates rather
    # than fabricated cohort effects or simulated research conclusions.
    return {"prePostComparison":[],"masteryImprovement":[],"errorReduction":[],"engagement":[],
            "summary":{"participants":0,"studyWeeks":0,"avgMasteryGainAdaptive":0,"avgMasteryGainConventional":0,
                       "avgErrorReductionAdaptive":0,"avgErrorReductionConventional":0},
            "dataStatus":"No research participants or study results have been recorded."}

@app.get('/api/model-validation')
def model_validation():
    from app.services.model_validation import published_validation
    return published_validation()

@app.get("/api/assessment/sample")
def sample_assessment():
    return {"id":"assessment_not_run","studentId":DEFAULT_STUDENT_ID,"sessionId":"","completedAt":datetime.now(timezone.utc).isoformat(),
            "totalQuestions":0,"correctCount":0,"accuracy":0,"totalTimeSeconds":0,"topicPerformance":[],
            "strengths":[],"weaknesses":[],"errorBreakdown":{"conceptual":0,"calculation":0,"misinterpretation":0,"time-pressure":0},
            "dataStatus":"No diagnostic assessment has been submitted to the backend yet."}

# Optional single-service staging: an existing dist build is served on the API
# origin. Separate Render frontend/API services continue to work unchanged.
DIST=Path(__file__).resolve().parents[2]/'dist'
if DIST.is_dir():
    app.mount('/assets',StaticFiles(directory=DIST/'assets'),name='assets')
    @app.get('/{path:path}',include_in_schema=False)
    def spa(path:str):
        if path.startswith('api/') or path in {'api','docs','openapi.json'}:
            raise HTTPException(404,'Not found')
        candidate=(DIST/path).resolve()
        if candidate.is_relative_to(DIST.resolve()) and candidate.is_file(): return FileResponse(candidate)
        return FileResponse(DIST/'index.html')
