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


@pytest.mark.parametrize(
    ("first_move", "second_move", "final_score"),
    [
        ("p", "k", "5 - 0"),
        ("k", "p", "0 - 5"),
    ],
)
def test_cli_stops_without_requesting_another_move_at_five_wins(
    first_move, second_move, final_score, capsys
):
    game = FixedMoveGame(first_move, second_move)

    game.pelaa()

    output = capsys.readouterr().out
    assert game.first_move_requests == Tuomari.VOITTOON_TARVITTAVAT_PISTEET
    assert "Peli päättyi!" in output
    assert f"Pelitilanne: {final_score}" in output
