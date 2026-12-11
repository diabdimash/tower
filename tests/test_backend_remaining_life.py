# tests/test_backend_remaining_life.py
"""The check that sets the lowest remaining life, as every lowest counts it (the sensitivity rule)."""

from backend.domain.remaining_life import governing


def test_a_cf_checks_sensitivity_answer_replaces_its_own_life_lower_or_higher():
    # CF bottom 8 y on its own, 30 y with the study: it counts as 30, so collapse at 12 governs
    assert governing([('collapse', 12.0, None), ('cf_bottom', 8.0, 30.0)]) == ('collapse', 12.0, False)
    # With the study lower than everything, the CF check governs by it
    assert governing([('collapse', 12.0, None), ('cf_bottom', 15.0, 5.0)]) == ('cf_bottom', 5.0, True)


def test_the_first_check_wins_a_tie_and_no_life_is_none():
    assert governing([('collapse', 9.0, None), ('burst', 9.0, None)]) == ('collapse', 9.0, False)
    assert governing([('collapse', None, None)]) is None
    assert governing([]) is None
