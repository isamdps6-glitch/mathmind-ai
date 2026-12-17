from datetime import datetime, timezone, date
from app.db.database import connect
from app.services.bkt import update_mastery, PARAMS
from app.services.questions import row_to_question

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
                       "accuracy":accuracy,"questionsAttempted":n,"confidence":min(0.95, n/(n+5)) if n else 0.0})
    return result

def record_attempt(payload: dict):
    student_id=payload["studentId"]
    ensure_student(student_id)
    now=datetime.now(timezone.utc).isoformat()
    with connect() as db:
        q=db.execute("SELECT * FROM questions WHERE id=?",(payload["questionId"],)).fetchone()
        if not q:
            raise ValueError("Unknown question id")
        option_ids={x["id"] for x in __import__('json').loads(q["options_json"])}
        selected=payload.get("selectedOptionId")
        if selected is not None and selected not in option_ids:
            raise ValueError("Selected option does not belong to this question")
        correct=selected == q["correct_option_id"]
        labels=__import__('json').loads(q["distractor_labels_json"])
        # Transparent metadata baseline: only classify when the selected distractor
        # has an authored misconception label. No response-time guessing.
        category=None if correct or selected is None else labels.get(selected)
        attempt_id=f"att_{int(datetime.now(timezone.utc).timestamp()*1000000)}"
        db.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?)",(
            attempt_id,student_id,q["id"],q["topic"],q["difficulty"],selected,int(correct),
            max(0,int(payload.get("timeSpentSeconds",0))),category,now))
        m=db.execute("SELECT * FROM mastery WHERE student_id=? AND topic=?",(student_id,q["topic"])).fetchone()
        if m is None:
            # Defensive fallback: a question's topic may not yet have a mastery
            # row (e.g. a topic outside the seeded set). Initialise it at p_init
            # rather than failing on a missing row.
            db.execute("INSERT OR IGNORE INTO mastery(student_id,topic,probability,previous_probability,observations) VALUES (?,?,?,?,0)",
                       (student_id,q["topic"],PARAMS.p_init,PARAMS.p_init))
            m=db.execute("SELECT * FROM mastery WHERE student_id=? AND topic=?",(student_id,q["topic"])).fetchone()
        prior=float(m["probability"])
        updated=update_mastery(prior,correct)
        db.execute("UPDATE mastery SET previous_probability=?, probability=?, observations=observations+1 WHERE student_id=? AND topic=?",
                   (prior,updated,student_id,q["topic"]))
        student=db.execute("SELECT * FROM students WHERE id=?",(student_id,)).fetchone()
    question=row_to_question(q)
    attempt={"id":attempt_id,"studentId":student_id,"questionId":q["id"],"topic":q["topic"],
             "difficulty":q["difficulty"],"selectedOptionId":selected,"isCorrect":bool(correct),
             "timeSpentSeconds":max(0,int(payload.get("timeSpentSeconds",0))),"errorCategory":category,"createdAt":now}
    mastery=next(x for x in mastery_rows(student_id) if x["topic"]==q["topic"])
    return {"attempt":attempt,"correctOptionId":q["correct_option_id"],"explanationSteps":question["explanationSteps"],"updatedMastery":mastery,
            "classificationMethod":"authored_distractor_metadata" if category else "unclassified"}

def choose_question(student_id: str, topic=None, exclude=None):
    """Choose for the weakest topic, avoiding attempted questions where possible.

    Difficulty is a transparent heuristic over the current BKT estimate. The
    selector prefers unseen questions at the target difficulty, then widens to
    other difficulties before repeating an already-attempted question. The
    ``exclude`` argument supports additional session-level exclusions.
    """
    estimates = mastery_rows(student_id)
    target = topic or min(estimates, key=lambda x: x["mastery"])["topic"]
    mastery = next(x["mastery"] for x in estimates if x["topic"] == target)
    desired = "easy" if mastery < 0.45 else "medium" if mastery < 0.72 else "hard"
    difficulty_order = [desired] + [d for d in ("easy", "medium", "hard") if d != desired]

    with connect() as db:
        rows = db.execute("SELECT * FROM questions WHERE topic=?", (target,)).fetchall()
        attempted_rows = db.execute(
            "SELECT question_id, MAX(created_at) AS last_seen FROM attempts "
            "WHERE student_id=? AND topic=? GROUP BY question_id", (student_id, target)
        ).fetchall()

    if not rows:
        with connect() as db:
            rows = db.execute("SELECT * FROM questions").fetchall()
            attempted_rows = db.execute(
                "SELECT question_id, MAX(created_at) AS last_seen FROM attempts "
                "WHERE student_id=? GROUP BY question_id", (student_id,)
            ).fetchall()

    explicit_excluded = set(exclude or [])
    last_seen = {r["question_id"]: r["last_seen"] for r in attempted_rows}
    unseen = [r for r in rows if r["id"] not in last_seen and r["id"] not in explicit_excluded]

    if unseen:
        # If the preferred difficulty is exhausted, select another unseen
        # question rather than immediately repeating the same item.
        chosen = min(unseen, key=lambda r: difficulty_order.index(r["difficulty"]) if r["difficulty"] in difficulty_order else len(difficulty_order))
    else:
        # Once every question in the topic has been attempted, cycle the
        # least-recently-seen question. Respect session exclusions if possible.
        candidates = [r for r in rows if r["id"] not in explicit_excluded] or rows
        chosen = min(candidates, key=lambda r: (last_seen.get(r["id"], ""), difficulty_order.index(r["difficulty"]) if r["difficulty"] in difficulty_order else len(difficulty_order)))

    return row_to_question(chosen)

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
            "difficultyPerformance":diffs,"recommendations":recs,"recentSessions":[]}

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
