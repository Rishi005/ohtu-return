from mcp.server import MCPServer
from statistics import Statistics
from player_reader import PlayerReader
from query_parser import parse
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "mcp.log"

def log(message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        print(message, file=f)


URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")


@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    return [str(player) for player in stats.top_scorers(how_many)]


@mcp.tool()
def team_players(team: str) -> list[str]:
    """Return all NHL 2024-25 players on the given team, identified by team code."""
    return [str(player) for player in stats.team(team)]


@mcp.tool()
def query_players(query: str) -> list[str]:
    """Return NHL 2024-25 players matching a query-language expression.

    Syntax:
      condition := "team = TEAM" | ATTRIBUTE ">=" INTEGER | ATTRIBUTE "<" INTEGER
      expression := condition | "not" expression | expression "and" expression
                  | expression "or" expression | "(" expression ")"
    Use `and`, `or`, `not`, and parentheses to combine conditions; `not` binds
    tightest, then `and`, then `or`. Numeric attributes include `goals`,
    `assists`, and `points`. For example:
    `team = NYR and goals >= 10 and goals < 20`.
    """
    return [str(player) for player in stats.matches(parse(query))]


if __name__ == "__main__":
    mcp.run()
