import unittest

from player import Player
from query_parser import parse
from statistics import Statistics


class StubPlayerReader:
    def __init__(self, players):
        self._players = players

    def get_players(self):
        return self._players


class TestQueryParser(unittest.TestCase):
    def setUp(self):
        self.stats = Statistics(StubPlayerReader([
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Low Goals", "NYR", 9, 5),
            Player("Phil", "PHI", 10, 40),
            Player("Phil Low Assists", "PHI", 3, 5),
            Player("PHI Qualifier", "PHI", 3, 12),
            Player("Oiler", "EDM", 26, 74),
            Player("Other", "BOS", 5, 10),
        ]))

    def matching_names(self, query):
        return {player.name for player in self.stats.matches(parse(query))}

    def test_team_condition(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Low Goals"},
            self.matching_names("team = NYR")
        )

    def test_has_at_least_condition(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Phil", "Oiler"},
            self.matching_names("goals >= 10")
        )

    def test_has_fewer_than_condition(self):
        self.assertEqual(
            {"Low Goals", "Phil Low Assists", "PHI Qualifier", "Other"},
            self.matching_names("goals < 10")
        )

    def test_points_attribute(self):
        self.assertEqual(
            {"Adam Fox", "Phil", "Oiler"},
            self.matching_names("points >= 50")
        )

    def test_and_conditions(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox"},
            self.matching_names("team = NYR and goals >= 10 and goals < 20")
        )

    def test_or_conditions(self):
        self.assertEqual(
            {
                "Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox",
                "Low Goals", "Oiler"
            },
            self.matching_names("team = NYR or team = EDM")
        )

    def test_and_binds_more_tightly_than_or(self):
        self.assertEqual(
            {
                "Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Oiler"
            },
            self.matching_names(
                "team = NYR and goals >= 10 or team = EDM and goals >= 25"
            )
        )

    def test_parentheses_group_conditions(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Phil"},
            self.matching_names(
                "(team = NYR or team = PHI) and goals >= 10"
            )
        )

    def test_not_team_condition(self):
        self.assertEqual(
            {
                "Phil", "Phil Low Assists", "PHI Qualifier", "Oiler", "Other"
            },
            self.matching_names("not team = NYR")
        )

    def test_not_has_at_least_condition(self):
        self.assertEqual(
            {"Low Goals", "Phil Low Assists", "PHI Qualifier", "Other"},
            self.matching_names("not goals >= 10")
        )

    def test_not_has_fewer_than_condition(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Phil", "Oiler"},
            self.matching_names("not goals < 10")
        )

    def test_not_binds_more_tightly_than_and(self):
        self.assertEqual(
            {"Phil", "Oiler"},
            self.matching_names("not team = NYR and goals >= 10")
        )

    def test_not_grouped_or_condition(self):
        self.assertEqual(
            {"Oiler", "Other"},
            self.matching_names("not (team = NYR or team = PHI)")
        )

    def test_not_grouped_and_condition(self):
        self.assertEqual(
            {
                "Low Goals", "Phil", "Phil Low Assists",
                "PHI Qualifier", "Oiler", "Other"
            },
            self.matching_names("not (team = NYR and goals >= 10)")
        )

    def test_nested_not_condition(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Adam Fox"},
            self.matching_names(
                "team = NYR and not (goals < 10 or assists < 20)"
            )
        )

    def test_double_not(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox", "Low Goals"},
            self.matching_names("not not team = NYR")
        )

    def test_exercise_6_query(self):
        self.assertEqual(
            {"PHI Qualifier", "Oiler"},
            self.matching_names(
                "team = PHI and assists >= 10 and goals < 10 "
                "or team = EDM and points >= 50"
            )
        )

    def test_operators_without_spaces(self):
        self.assertEqual(
            {"Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox"},
            self.matching_names("team=NYR and goals>=10 and goals<20")
        )

    def test_invalid_queries_raise_value_error(self):
        invalid_queries = [
            "",
            "not",
            "not and team = NYR",
            "and team = NYR",
            "team = NYR and",
            "team = NYR or",
            "team =",
            "team > NYR",
            "goals",
            "goals > 10",
            "goals <= 10",
            "goals != 10",
            "goals >= ten",
            "(team = NYR",
            "team = NYR)",
            "()",
            "team = NYR extra",
        ]

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)

    def test_non_string_query_raises_type_error(self):
        with self.assertRaises(TypeError):
            parse(None)


if __name__ == "__main__":
    unittest.main()
