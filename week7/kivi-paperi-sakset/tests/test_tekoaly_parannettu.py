import pytest

from tekoaly_parannettu import TekoalyParannettu


@pytest.mark.parametrize(
    ("history", "expected_move"),
    [
        (["k", "k", "p", "k", "p", "k"], "s"),
        (["k", "p", "k", "s", "k", "s", "k"], "k"),
        (["k", "k", "k", "k"], "p"),
    ],
)
def test_ai_returns_counter_to_most_common_predicted_move(history, expected_move):
    ai = TekoalyParannettu(10)
    for move in history:
        ai.aseta_siirto(move)

    assert ai.anna_siirto() == expected_move
