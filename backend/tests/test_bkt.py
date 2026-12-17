from uuid import uuid4

from app.services.bkt import update_mastery, PARAMS
from app.db.database import init_db, connect
from app.services.learning import record_attempt

def test_correct_answer_increases_mastery():
    assert update_mastery(0.3, True) > 0.3

def test_incorrect_answer_can_still_apply_learning_transition():
    assert update_mastery(0.3, False) > 0

def test_mastery_is_bounded():
    assert 0 <= update_mastery(0.999, True) <= 1
    assert 0 <= update_mastery(0.001, False) <= 1


def test_initial_correct_response_matches_bkt_equation():
    # p_init=.25, p_learn=.12, p_guess=.20, p_slip=.10
    assert abs(update_mastery(0.25, True) - 0.648) < 1e-12


def test_initial_incorrect_response_matches_bkt_equation():
    assert abs(update_mastery(0.25, False) - 0.1552) < 1e-12


def test_sequential_correct_then_incorrect_update():
    after_correct = update_mastery(0.25, True)
    after_incorrect = update_mastery(after_correct, False)
    assert abs(after_incorrect - 0.28461893764434176) < 1e-12


def test_record_attempt_initialises_mastery_for_unseeded_topic():
    # A question whose topic is outside the seeded TOPICS has no mastery row
    # created by ensure_student. record_attempt must initialise it at p_init
    # rather than failing on the missing row.
    init_db()
    student_id = f"stu_newtopic_{uuid4().hex}"
    question_id = f"q_newtopic_{uuid4().hex}"
    with connect() as db:
        db.execute(
            """INSERT INTO questions
              (id,topic,difficulty,prompt,options_json,correct_option_id,explanation_json,expected_time_seconds,distractor_labels_json)
              VALUES (?,?,?,?,?,?,?,?,?)""",
            (question_id, "number-theory", "easy", "1+1=?",
             '[{"id":"a","text":"2"},{"id":"b","text":"3"}]', "a", '[]', 30, '{}'),
        )

    result = record_attempt({
        "studentId": student_id,
        "questionId": question_id,
        "selectedOptionId": "a",
        "timeSpentSeconds": 10,
    })

    # Mastery updated from p_init for a correct response on the fresh topic.
    assert result["updatedMastery"]["topic"] == "number-theory"
    assert abs(result["updatedMastery"]["mastery"] - update_mastery(PARAMS.p_init, True)) < 1e-12

    with connect() as db:
        row = db.execute(
            "SELECT * FROM mastery WHERE student_id=? AND topic=?",
            (student_id, "number-theory"),
        ).fetchone()
    assert row is not None
    assert row["observations"] == 1
