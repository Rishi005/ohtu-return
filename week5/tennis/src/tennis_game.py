GAME_POINT = 4
DEUCE_POINT = GAME_POINT - 1
SCORE_NAMES = ("Love", "Fifteen", "Thirty", "Forty")


class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.m_score1 = 0
        self.m_score2 = 0

    def won_point(self, player_name):
        if player_name == self.player1_name:
            self.m_score1 += 1
        elif player_name == self.player2_name:
            self.m_score2 += 1
        else:
            raise ValueError(f"Unknown player: {player_name}")

    def _get_score_equal_points(self):
        if self.m_score1 >= DEUCE_POINT:
            return "Deuce"
        return f"{SCORE_NAMES[self.m_score1]}-All"

    def _get_score_at_game_point(self):
        diff_p1_minus_p2 = self.m_score1 - self.m_score2

        if diff_p1_minus_p2 == 1:
            return f"Advantage {self.player1_name}"
        if diff_p1_minus_p2 == -1:
            return f"Advantage {self.player2_name}"
        if diff_p1_minus_p2 >= 2:
            return f"Win for {self.player1_name}"
        return f"Win for {self.player2_name}"

    def _get_score_before_game_point(self):
        return f"{SCORE_NAMES[self.m_score1]}-{SCORE_NAMES[self.m_score2]}"

    def get_score(self):
        if self.m_score1 == self.m_score2:
            return self._get_score_equal_points()

        if self.m_score1 >= GAME_POINT or self.m_score2 >= GAME_POINT:
            return self._get_score_at_game_point()

        return self._get_score_before_game_point()
