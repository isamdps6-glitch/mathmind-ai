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
    details={}
    for q in bank:
        details[q['id']]={k:q[k] for k in ('responseType','alignment','familyId','stimulus','validationStatus') if k in q}
    with connect() as db:
        db.executemany("""INSERT OR IGNORE INTO questions
            (id,topic,difficulty,prompt,options_json,correct_option_id,explanation_json,expected_time_seconds,distractor_labels_json)
            VALUES (?,?,?,?,?,?,?,?,?)""", [(
                q['id'],q['topic'],q['difficulty'],q['prompt'],json.dumps(q['options']),q['correctOptionId'],
                json.dumps(q['explanationSteps']),q['expectedTimeSeconds'],json.dumps(q.get('distractorLabels',{}))) for q in bank])
        db.executemany('INSERT OR IGNORE INTO question_catalog VALUES (?,?,?,?)',
            [(q['id'],q['subtopic'],int(q.get('active',True)),int(q['id'] in reserved)) for q in bank])
        # Selection status may change; historical question text, answers, attempt
        # records and fixed-form membership are never rewritten.
        db.executemany('UPDATE question_catalog SET active=?,research_only=? WHERE question_id=?',
            [(int(q.get('active',True)),int(q['id'] in reserved),q['id']) for q in bank])
        db.executemany('INSERT OR IGNORE INTO question_metadata VALUES (?,?)',
            [(qid,json.dumps(detail)) for qid,detail in details.items()])

def row_to_question(row):
    result = {
      "id": row["id"], "topic": row["topic"], "difficulty": row["difficulty"],
      "prompt": row["prompt"], "options": json.loads(row["options_json"]),
      "correctOptionId": row["correct_option_id"],
      "explanationSteps": json.loads(row["explanation_json"]),
      "expectedTimeSeconds": row["expected_time_seconds"],
    }
    if 'subtopic' in row.keys(): result['subtopic'] = row['subtopic']
    if 'detail_json' in row.keys() and row['detail_json']: result.update(json.loads(row['detail_json']))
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
        if q.get('responseType')=='student-produced':
            from app.services.numeric import parse_numeric
            if options: raise ValueError(f'Numeric item has choice options: {q["id"]}')
            parse_numeric(q['correctOptionId'])
        else:
            if len(options)!=4 or len(option_ids)!=4 or len({o['text'] for o in options})!=4:
                raise ValueError(f'Invalid options: {q["id"]}')
            if q['correctOptionId'] not in option_ids: raise ValueError(f'Invalid answer: {q["id"]}')
        if len(q['explanationSteps'])<2: raise ValueError(f'Invalid explanation: {q["id"]}')
        fingerprint=json.dumps([q['prompt'],q.get('stimulus')],sort_keys=True)
        if q.get('active') and fingerprint in prompts: raise ValueError(f'Duplicate active item: {q["id"]}')
        if q.get('active'): prompts.add(fingerprint)

def active_rows(db, include_research=False):
    return db.execute('SELECT q.*, c.subtopic,m.detail_json FROM questions q JOIN question_catalog c ON c.question_id=q.id '
                      'LEFT JOIN question_metadata m ON m.question_id=q.id WHERE c.active=1' +
                      ('' if include_research else ' AND c.research_only=0')).fetchall()

def question_row(db,qid):
    return db.execute('SELECT q.*,c.subtopic,m.detail_json FROM questions q LEFT JOIN question_catalog c ON c.question_id=q.id '
                      'LEFT JOIN question_metadata m ON m.question_id=q.id WHERE q.id=?',(qid,)).fetchone()

def question_bank_summary():
    from collections import Counter
    bank=load_seed_questions()
    public=[q for q in bank if q.get('active') and q.get('source')=='original-cb-aligned-v1']
    sources=json.loads((ROOT_DIR/'data/official_sources.json').read_text(encoding='utf-8'))
    return {'activeCount':sum(q.get('active',False) for q in bank),'practiceCount':len(public),'fixedResearchCount':40,
            'familyCount':len({q['familyId'] for q in public}),'variantsPerFamily':8,
            'skills':[{'id':skill,'name':next(q['alignment']['officialSkill'] for q in public if q['subtopic']==skill),
                       'topic':next(q['topic'] for q in public if q['subtopic']==skill),'count':count}
                      for skill,count in sorted(Counter(q['subtopic'] for q in public).items())],
            'byDomain':dict(Counter(q['topic'] for q in public)),
            'responseTypes':dict(Counter(q['responseType'] for q in public)),**sources}
