from app.services.bkt import update_mastery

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
