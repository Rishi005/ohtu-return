import pytest

from kivi_paperi_sakset import KiviPaperiSakset
from tuomari import Tuomari


class FixedMoveGame(KiviPaperiSakset):
    def __init__(self, first_move, second_move):
        self.first_move = first_move
        self.second_move = second_move
        self.first_move_requests = 0

    def _ensimmaisen_siirto(self):
        self.first_move_requests += 1
        return self.first_move

    def _toisen_siirto(self, ensimmaisen_siirto):
        return self.second_move


class SequenceGame(KiviPaperiSakset):
    def __init__(self, moves):
        self.moves = moves
        self.round_index = 0
        self.first_move_requests = 0

    def _ensimmaisen_siirto(self):
        self.first_move_requests += 1
        return self.moves[self.round_index][0]

    def _toisen_siirto(self, ensimmaisen_siirto):
        second_move = self.moves[self.round_index][1]
        self.round_index += 1
        return second_move


@pytest.mark.parametrize(
    ("first_move", "second_move", "final_score"),
    [
        ("p", "k", "3 - 0"),
        ("k", "p", "0 - 3"),
    ],
)
def test_cli_stops_when_either_player_has_three_wins_and_a_two_win_lead(
    first_move, second_move, final_score, capsys
):
    game = FixedMoveGame(first_move, second_move)

    game.pelaa()

    output = capsys.readouterr().out
    assert game.first_move_requests == Tuomari.VOITTOON_TARVITTAVAT_PISTEET
    assert "Peli päättyi!" in output
    assert f"Pelitilanne: {final_score}" in output


def test_cli_continues_at_three_two_until_a_two_win_lead(capsys):
    game = SequenceGame(
        [
            ("p", "k"),
            ("k", "p"),
            ("p", "k"),
            ("k", "p"),
            ("p", "k"),
            ("p", "k"),
        ]
    )

    game.pelaa()

    output = capsys.readouterr().out
    assert game.first_move_requests == 6
    assert "Peli päättyi!" in output
    assert "Pelitilanne: 4 - 2" in output
