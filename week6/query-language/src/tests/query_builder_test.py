import unittest

from player import Player
from query_builder import QueryBuilder


class TestQueryBuilder(unittest.TestCase):
    def setUp(self):
        self.nyr_high = Player("NYR High", "NYR", 10, 0)
        self.nyr_low = Player("NYR Low", "NYR", 5, 0)
        self.phi_high = Player("PHI High", "PHI", 20, 0)

    def test_empty_builder_returns_all_players(self):
        matcher = QueryBuilder().build()

        self.assertTrue(matcher.test(self.nyr_low))
        self.assertTrue(matcher.test(self.phi_high))

    def test_and_combines_arbitrary_queries(self):
        matcher = QueryBuilder().and_(
            QueryBuilder().plays_in("NYR"),
            QueryBuilder().has_at_least(10, "goals")
        ).build()

        self.assertTrue(matcher.test(self.nyr_high))
        self.assertFalse(matcher.test(self.nyr_low))
        self.assertFalse(matcher.test(self.phi_high))

    def test_not_negates_the_whole_builder(self):
        matcher = (
            QueryBuilder()
            .plays_in("NYR")
            .has_at_least(10, "goals")
            .not_()
            .build()
        )

        self.assertFalse(matcher.test(self.nyr_high))
        self.assertTrue(matcher.test(self.nyr_low))
        self.assertTrue(matcher.test(self.phi_high))

    def test_branching_does_not_mutate_the_base_builder(self):
        base = QueryBuilder()
        nyr_query = base.plays_in("NYR")
        phi_query = base.plays_in("PHI")

        self.assertTrue(base.build().test(self.phi_high))
        self.assertTrue(nyr_query.build().test(self.nyr_high))
        self.assertFalse(nyr_query.build().test(self.phi_high))
        self.assertTrue(phi_query.build().test(self.phi_high))
        self.assertFalse(phi_query.build().test(self.nyr_high))


if __name__ == "__main__":
    unittest.main()
