from matchers import All, And, HasAtLeast, HasFewerThan, Not, Or, PlaysIn


class QueryBuilder:
    def __init__(self, matchers=()):
        self._matchers = matchers

    def plays_in(self, team):
        return QueryBuilder(self._matchers + (PlaysIn(team),))

    def has_at_least(self, value, attr):
        return QueryBuilder(self._matchers + (HasAtLeast(value, attr),))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(self._matchers + (HasFewerThan(value, attr),))

    def one_of(self, *queries):
        matchers = tuple(query.build() for query in queries)
        return QueryBuilder(self._matchers + (Or(*matchers),))

    def and_(self, *queries):
        matchers = tuple(query.build() for query in queries)
        return QueryBuilder(self._matchers + (And(*matchers),))

    def not_(self):
        return QueryBuilder((Not(self.build()),))

    def build(self):
        if not self._matchers:
            return All()

        return And(*self._matchers)
