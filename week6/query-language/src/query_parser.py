import re

from query_builder import QueryBuilder


_TOKEN_PATTERN = re.compile(r"\(|\)|>=|<=|==|!=|<|>|=|[^\s()=<>!]+")
_RESERVED_WORDS = {"and", "or", "not"}


def parse(query):
    if not isinstance(query, str):
        raise TypeError("Query must be a string")

    tokens = _TOKEN_PATTERN.findall(query)
    if not tokens:
        raise ValueError("Query is empty")

    return _QueryParser(tokens).parse().build()


class _QueryParser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._position = 0

    def parse(self):
        builder = self._parse_or()

        if self._peek() is not None:
            raise ValueError(f"Unexpected token: {self._peek()}")

        return builder

    def _parse_or(self):
        branches = [self._parse_and()]

        while self._peek() == "or":
            self._advance()
            branches.append(self._parse_and())

        if len(branches) == 1:
            return branches[0]

        return QueryBuilder().one_of(*branches)

    def _parse_and(self):
        operands = [self._parse_unary()]

        while self._peek() == "and":
            self._advance()
            operands.append(self._parse_unary())

        if len(operands) == 1:
            return operands[0]

        return QueryBuilder().and_(*operands)

    def _parse_unary(self):
        if self._peek() == "not":
            self._advance()
            return self._parse_unary().not_()

        return self._parse_primary()

    def _parse_primary(self):
        if self._peek() == "(":
            self._advance()
            builder = self._parse_or()
            self._expect(")")
            return builder

        return self._parse_condition()

    def _parse_condition(self):
        attr = self._current("attribute")

        if attr in _RESERVED_WORDS or attr in ("(", ")"):
            raise ValueError(f"Expected an attribute, got: {attr}")

        operator = self._current("operator")

        if attr == "team":
            if operator != "=":
                raise ValueError(f"Expected '=' after team, got: {operator}")

            team = self._current("team")
            if team in _RESERVED_WORDS or team in ("(", ")"):
                raise ValueError(f"Expected a team name, got: {team}")

            return QueryBuilder().plays_in(team)

        if operator == ">=":
            return QueryBuilder().has_at_least(self._parse_integer(), attr)

        if operator == "<":
            return QueryBuilder().has_fewer_than(self._parse_integer(), attr)

        raise ValueError(f"Unsupported operator: {operator}")

    def _parse_integer(self):
        token = self._current("integer")

        try:
            return int(token)
        except ValueError:
            raise ValueError(f"Expected an integer, got: {token}") from None

    def _peek(self):
        if self._position >= len(self._tokens):
            return None

        return self._tokens[self._position]

    def _advance(self):
        token = self._peek()
        if token is None:
            return None

        self._position += 1
        return token

    def _current(self, description):
        token = self._advance()
        if token is None:
            raise ValueError(f"Expected {description}, but the query ended")

        return token

    def _expect(self, expected):
        token = self._advance()
        if token != expected:
            raise ValueError(f"Expected '{expected}', got: {token}")
