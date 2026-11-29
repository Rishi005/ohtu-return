class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.m_score1 = 0
        self.m_score2 = 0

    def won_point(self, player_name):
        if player_name == "player1":
            self.m_score1 += 1
        else:
            self.m_score2 += 1

    def get_score_equal_points(self):
        if self.m_score1 == 0:
            score = "Love-All"
        elif self.m_score1 == 1:
            score = "Fifteen-All"
        elif self.m_score1 == 2:
            score = "Thirty-All"
        else:
            score = "Deuce"
        return score

    def get_score_at_game_point(self):
        diff_p1_minus_p2 = self.m_score1 - self.m_score2

        if diff_p1_minus_p2 == 1:
            score = "Advantage player1"
        elif diff_p1_minus_p2 == -1:
            score = "Advantage player2"
        elif diff_p1_minus_p2 >= 2:
            score = "Win for player1"
        else:
            score = "Win for player2"
        return score

    def get_score_less_than_gamepoint_unequal(self, score, temp_score):
        for i in range(1, 3):
            if i == 1:
                temp_score = self.m_score1
            else:
                score = score + "-"
                temp_score = self.m_score2

            if temp_score == 0:
                score = score + "Love"
            elif temp_score == 1:
                score = score + "Fifteen"
            elif temp_score == 2:
                score = score + "Thirty"
            elif temp_score == 3:
                score = score + "Forty"
        return score

    def get_score(self):
        temp_score = 0
        GAME_POINT = 4
        score = ""

        if self.m_score1 == self.m_score2:
            score = self.get_score_equal_points()

        elif self.m_score1 >= GAME_POINT or self.m_score2 >= GAME_POINT:
            score = self.get_score_at_game_point()
        
        else:
            score = self.get_score_less_than_gamepoint_unequal(score, temp_score)

        return score
