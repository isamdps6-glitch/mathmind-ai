import json
from pathlib import Path
from app.core.config import ROOT_DIR
from app.db.database import connect

QUESTION_FILE = ROOT_DIR / "data" / "questions.json"

def load_seed_questions():
    return json.loads(QUESTION_FILE.read_text(encoding="utf-8"))

def seed_questions():
    with connect() as db:
        for q in load_seed_questions():
            db.execute("""INSERT OR IGNORE INTO questions
              (id,topic,difficulty,prompt,options_json,correct_option_id,explanation_json,expected_time_seconds,distractor_labels_json)
              VALUES (?,?,?,?,?,?,?,?,?)""", (
                q["id"], q["topic"], q["difficulty"], q["prompt"],
                json.dumps(q["options"]), q["correctOptionId"],
                json.dumps(q["explanationSteps"]), q["expectedTimeSeconds"],
                json.dumps(q.get("distractorLabels", {})),
            ))

def row_to_question(row):
    return {
      "id": row["id"], "topic": row["topic"], "difficulty": row["difficulty"],
      "prompt": row["prompt"], "options": json.loads(row["options_json"]),
      "correctOptionId": row["correct_option_id"],
      "explanationSteps": json.loads(row["explanation_json"]),
      "expectedTimeSeconds": row["expected_time_seconds"],
    }
