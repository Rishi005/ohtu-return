# Query Language

This document describes the small string-based query language implemented in
`week6/query-language`. A query string is parsed into a matcher, and the matcher
is used to filter NHL player statistics.

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

The parser is a thin layer on top of the existing `QueryBuilder` and matcher
classes. It does not reimplement any matching logic: it tokenizes the query,
parses it, and asks `QueryBuilder` to construct the actual matcher tree.

## Syntax

### Conditions

A query is built from three kinds of conditions:

| Condition               | Meaning                                          |
| ----------------------- | ------------------------------------------------ |
| `team = XXX`            | The player's team is exactly `XXX`.              |
| `<attribute> >= <number>` | The attribute is at least the given number.    |
| `<attribute> < <number>`  | The attribute is strictly less than the number. |

Examples:

```text
team = NYR
goals >= 10
goals < 20
assists >= 10
points >= 50
```

The attributes are properties of `Player`, so any readable numeric attribute
works, for example `goals`, `assists`, and `points`. Only `team` supports `=`;
numeric attributes support `>=` and `<`.

Operators may be written with or without surrounding spaces:

```text
team=NYR and goals>=10 and goals<20
```

### Combining conditions

Conditions can be combined with the keywords `and`, `or`, and `not`:

```text
team = NYR and goals >= 10
team = NYR or team = EDM
not team = NYR
```

Precedence, from tightest to loosest, is:

1. `not`
2. `and`
3. `or`

So the following query:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

is interpreted as:

```text
(team = PHI and assists >= 10 and goals < 10) or (team = EDM and points >= 50)
```

Parentheses can be used to override precedence and to group expressions:

```text
(team = NYR or team = PHI) and goals >= 10
not (team = NYR or team = PHI)
```

`not` applies to the immediately following unary expression. It binds more
tightly than `and`, so:

```text
not team = NYR and goals >= 10
```

means:

```text
(not team = NYR) and goals >= 10
```

To negate a whole group, use parentheses:

```text
not (team = NYR and goals >= 10)
```

### Grammar

```text
query          := or_expression

or_expression  := and_expression ("or" and_expression)*
and_expression := unary ("and" unary)*
unary          := "not" unary | primary
primary        := "(" or_expression ")" | condition
condition      := "team" "=" TEAM
                | ATTRIBUTE ">=" INTEGER
                | ATTRIBUTE "<" INTEGER
```

This is a recursive-descent grammar: each rule parses its own precedence level,
and the recursion gives `and` higher precedence than `or`.

## Examples

### Exercise 5 query

```python
matcher = parse("team = NYR and goals >= 10 and goals < 20")
```

Result (the order follows the source data):

```text
Adam Fox             NYR          10 + 51 = 61
Alexis Lafrenière    NYR          17 + 28 = 45
Jonny Brodzinski     NYR          12 + 7  = 19
```

### Exercise 6 query

```python
matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)
```

Result (nine players):

```text
Nick Seeler          PHI          3  + 17 = 20
Jamie Drysdale       PHI          7  + 13 = 20
Egor Zamula          PHI          3  + 12 = 15
Leon Draisaitl       EDM          52 + 54 = 106
Rasmus Ristolainen   PHI          4  + 15 = 19
Evan Bouchard        EDM          14 + 53 = 67
Travis Sanheim       PHI          8  + 22 = 30
Connor McDavid       EDM          26 + 74 = 100
Cam York             PHI          4  + 13 = 17
```

### Negation

```python
parse("not team = NYR")
parse("not goals >= 10")                 # same as goals < 10
parse("not (team = NYR or team = PHI)")
parse("team = NYR and not (goals < 10 or assists < 20)")
```

The matcher tree for `not (team = NYR or team = PHI)` is:

```mermaid
flowchart TD
    N["Not"] --> O["Or"]
    O --> P1["PlaysIn: NYR"]
    O --> P2["PlaysIn: PHI"]
```

### Matcher tree for a combined query

The query from Exercise 6 produces this matcher tree:

```mermaid
flowchart TD
    O["Or"] --> A1["And"]
    O --> A2["And"]

    A1 --> P1["PlaysIn: PHI"]
    A1 --> H1["HasAtLeast: assists >= 10"]
    A1 --> F1["HasFewerThan: goals < 10"]

    A2 --> P2["PlaysIn: EDM"]
    A2 --> H2["HasAtLeast: points >= 50"]
```

`Statistics.matches` calls `matcher.test(player)` for every player, and the
composite matchers (`And`, `Or`, `Not`) recursively call `test` on their child
matchers.

## Implementation structure

### Files

```text
src/
├── index.py                 # demo entry point
├── player.py                # Player model (goals, assists, points, team)
├── player_reader.py         # loads players from the stats URL
├── statistics.py            # Statistics.matches(matcher)
├── matchers.py              # All, And, Or, Not, PlaysIn, HasAtLeast, HasFewerThan
├── query_builder.py         # immutable QueryBuilder
├── query_parser.py          # parse(query) and recursive-descent parser
└── tests/
    ├── query_builder_test.py
    └── query_parser_test.py
```

### Processing pipeline

```mermaid
flowchart LR
    Q["Query string"] --> T["Tokenizer"]
    T --> P["Recursive-descent<br/>parser"]
    P --> B["QueryBuilder"]
    B --> M["Matcher tree"]
    M --> S["Statistics.matches"]
    S --> R["Matching players"]
```

### Parser call hierarchy

The parser is split into one method per precedence level:

```mermaid
flowchart TD
    Parse["parse()"] --> Or["_parse_or()"]
    Or --> And["_parse_and()"]
    And --> Unary["_parse_unary()"]
    Unary --> Not["consume 'not'"]
    Not --> Unary
    Unary --> Primary["_parse_primary()"]
    Primary --> Group["consume '(' ... ')'"]
    Group --> Or
    Primary --> Cond["_parse_condition()"]
    Cond --> Builder["QueryBuilder methods"]
```

- `_parse_or` collects one or more `and` expressions separated by `or` and
  combines them with `QueryBuilder().one_of(*branches)`.
- `_parse_and` collects one or more unary expressions separated by `and` and
  combines them with `QueryBuilder().and_(*operands)`.
- `_parse_unary` handles recursive `not` by calling `.not_()` on the parsed
  builder.
- `_parse_primary` handles parenthesized expressions and falls back to
  `_parse_condition`.
- `_parse_condition` maps `team = X` to `plays_in(X)`, `attr >= N` to
  `has_at_least(N, attr)`, and `attr < N` to `has_fewer_than(N, attr)`.

Finally, `parse()` calls `.build()` on the resulting builder and returns the
matcher.

### Builder and matchers

```mermaid
classDiagram
    class QueryBuilder {
        -tuple _matchers
        +plays_in(team) QueryBuilder
        +has_at_least(value, attr) QueryBuilder
        +has_fewer_than(value, attr) QueryBuilder
        +one_of(queries) QueryBuilder
        +and_(queries) QueryBuilder
        +not_() QueryBuilder
        +build() Matcher
    }

    class Matcher {
        <<interface>>
        +test(player) bool
    }

    Matcher <|.. All
    Matcher <|.. And
    Matcher <|.. Or
    Matcher <|.. Not
    Matcher <|.. PlaysIn
    Matcher <|.. HasAtLeast
    Matcher <|.. HasFewerThan

    QueryBuilder ..> Matcher : builds
```

`QueryBuilder` is immutable: each method returns a **new** builder with one more
matcher instead of modifying the existing one. This is what makes it possible to
branch from the same base builder:

```python
query = QueryBuilder()

phi = query.plays_in("PHI").has_at_least(10, "assists")
edm = query.plays_in("EDM").has_at_least(50, "points")

matcher = query.one_of(phi, edm).build()
```

The two inner queries are independent, and `one_of` combines them with `Or`.

`build()` returns `All()` for an empty builder, so `QueryBuilder().build()` matches
every player. Otherwise it wraps the collected matchers in `And`, because
chained builder conditions are combined on an AND basis.

### Sequence of a parse

```mermaid
sequenceDiagram
    participant Caller
    participant Parse as parse()
    participant Parser as _QueryParser
    participant Builder as QueryBuilder
    participant Matcher

    Caller->>Parse: parse("team = NYR and goals >= 10")
    Parse->>Parse: tokenize
    Parse->>Parser: _QueryParser(tokens)
    Parse->>Parser: parse()
    Parser->>Builder: plays_in("NYR")
    Builder-->>Parser: new builder
    Parser->>Builder: has_at_least(10, "goals")
    Builder-->>Parser: new builder
    Parser-->>Parse: builder
    Parse->>Builder: build()
    Builder->>Matcher: And(PlaysIn, HasAtLeast)
    Matcher-->>Caller: matcher
```

## Errors

Malformed queries raise `ValueError` with a descriptive message. Non-string
input raises `TypeError`.

Examples of invalid queries:

```text
(empty query)
not
not and team = NYR
team = NYR and
team = NYR or
team =
team > NYR
goals
goals > 10
goals <= 10
goals != 10
goals >= ten
(team = NYR
team = NYR)
()
team = NYR extra
```

## Running the demo and tests

```bash
cd week6/query-language
uv run src/index.py
```

```bash
cd week6/query-language
PYTHONPATH=src .venv/bin/python -m unittest discover -s src/tests -p '*_test.py' -v
```

The `-p '*_test.py'` option is needed because the test files use the
repository's `*_test.py` naming convention, while `unittest discover` looks for
`test*.py` by default.
