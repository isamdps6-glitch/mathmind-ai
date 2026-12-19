import json
from pathlib import Path
from app.core.config import ROOT_DIR
from app.db.database import connect

QUESTION_FILE = ROOT_DIR / "data" / "questions.json"

def load_seed_questions():
    return json.loads(QUESTION_FILE.read_text(encoding="utf-8"))

def seed_questions():
    bank = load_seed_questions()
    validate_bank(bank)
    forms = json.loads((ROOT_DIR / 'data' / 'research_forms.json').read_text(encoding='utf-8'))
    reserved = {qid for form in forms.values() for qid in form['questionIds']}
    with connect() as db:
        for q in bank:
            db.execute("""INSERT OR IGNORE INTO questions
              (id,topic,difficulty,prompt,options_json,correct_option_id,explanation_json,expected_time_seconds,distractor_labels_json)
              VALUES (?,?,?,?,?,?,?,?,?)""", (
                q["id"], q["topic"], q["difficulty"], q["prompt"],
                json.dumps(q["options"]), q["correctOptionId"],
                json.dumps(q["explanationSteps"]), q["expectedTimeSeconds"],
                json.dumps(q.get("distractorLabels", {})),
            ))
            # Existing content is immutable: historical attempts retain their answer keys.
            db.execute('INSERT OR IGNORE INTO question_catalog VALUES (?,?,?,?)',
                       (q['id'],q['subtopic'],int(q.get('active',True)),int(q['id'] in reserved)))

def row_to_question(row):
    result = {
      "id": row["id"], "topic": row["topic"], "difficulty": row["difficulty"],
      "prompt": row["prompt"], "options": json.loads(row["options_json"]),
      "correctOptionId": row["correct_option_id"],
      "explanationSteps": json.loads(row["explanation_json"]),
      "expectedTimeSeconds": row["expected_time_seconds"],
    }
    if 'subtopic' in row.keys(): result['subtopic'] = row['subtopic']
    return result

def public_question(row):
    q = row_to_question(row)
    return {k:v for k,v in q.items() if k not in {'correctOptionId','explanationSteps'}}

def validate_bank(bank):
    ids=set(); prompts=set()
    for q in bank:
        if q['id'] in ids: raise ValueError(f'Duplicate question ID: {q["id"]}')
        ids.add(q['id'])
        options=q['options']; option_ids={o['id'] for o in options}
        if len(options)!=4 or len(option_ids)!=4 or len({o['text'] for o in options})!=4:
            raise ValueError(f'Invalid options: {q["id"]}')
        if q['correctOptionId'] not in option_ids or len(q['explanationSteps'])<2:
            raise ValueError(f'Invalid answer/explanation: {q["id"]}')
        if q.get('active') and q['prompt'] in prompts: raise ValueError(f'Duplicate active prompt: {q["id"]}')
        if q.get('active'): prompts.add(q['prompt'])

def active_rows(db, include_research=False):
    return db.execute('SELECT q.*, c.subtopic FROM questions q JOIN question_catalog c ON c.question_id=q.id '
                      'WHERE c.active=1' + ('' if include_research else ' AND c.research_only=0')).fetchall()
