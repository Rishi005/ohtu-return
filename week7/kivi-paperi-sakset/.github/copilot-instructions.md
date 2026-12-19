# Copilot instructions

## Project and commands

This is a Python 3.14 `uv` project for rock-paper-scissors, with both a Flask web interface and an optional command-line game. The source is in `src/`; modules import each other as top-level modules, so run commands from the repository root.

### Start the web interface

Run this command by itself to start Flask directly:

```bash
uv run python src/web_app.py
```

Then open `http://127.0.0.1:5000` in a browser. This command does not start the terminal game first. `FLASK_SECRET_KEY` can be set for a stable session-signing key; when unset, the server generates a development key on startup.

### Optional command-line game

These are alternatives for starting the terminal game. Run one command at a time:

```bash
python3.14 src/index.py
uv run python src/index.py
```

The project has no build step. Byte-compilation is the available syntax/import check:

```bash
uv run python -m compileall -q src tests
```

Run the full test suite with:

```bash
uv run pytest -q
```

Run one test module or test case with pytest's node ID:

```bash
uv run pytest -q tests/test_web_app.py
uv run pytest -q tests/test_web_app.py::test_basic_ai_uses_existing_move_cycle_and_scores_round
```

The Robot Framework browser suite starts and stops the Flask server itself. Initialize Browser's Playwright support once after installing dependencies, then run the suite or one test:

```bash
uv run rfbrowser init
uv run robot --variable HEADLESS:true tests/robot
uv run robot --variable HEADLESS:true tests/robot/web_app.robot
uv run robot --variable HEADLESS:true --test "Player Game Reports Ties And Updates The Score" tests/robot/web_app.robot
```

## Architecture

- `src/index.py` is the CLI entry point. It prints the Finnish menu, reads one line, and passes the final character (`a`, `b`, or `c`) to `create_game`.
- `src/web_app.py` is the Flask entry point. Its routes collect a round, call the shared scorekeeper and AI classes, and store compact per-browser game state in Flask's signed session cookie. It does not use the blocking CLI game loop.
- `src/templates/index.html` and `src/static/style.css` render the browser interface. A player-versus-player round collects both moves; AI modes collect the human move and generate the computer's move.
- `tests/robot/web_app.robot` starts the Flask server and tests the UI in a Chromium browser through Robot Framework Browser.
- `src/game_factory.py` is the composition/factory boundary. It maps `a` to two-human-player mode, `b` to a cycling AI, and `c` to the memory-based AI.
- `src/kivi_paperi_sakset.py` contains `KiviPaperiSakset`, the shared game loop. Subclasses implement `_toisen_siirto()`, and `_update()` can observe the valid first-player move after each round.
- `src/tuomari.py` owns score and tie state and determines winners using the rock/paper/scissors rules.
- A game ends when either side has at least three wins and leads by at least two; ties do not increase the win count.
- `src/tekoaly.py` implements the repeating cycle `k`, `p`, `s`.
- `src/tekoaly_parannettu.py` stores a bounded move-history window and predicts the next move from occurrences of the most recently observed move. The web app restores its AI instance from the move history held in the browser session.

The subclasses `KPSPelaajaVsPelaaja`, `KPSTekoaly`, and `KPSParempiTekoaly` extend the shared loop rather than duplicating input, validation, and score handling.

## Conventions

- Keep the CLI and domain text in Finnish, matching existing prompts and class names.
- All new code/comment additions or modifications should be done in english.
- The existing code must be reused as much as possible, and the game logic must not be reimplemented
- Preserve the move contract: accepted moves are only `"k"`, `"p"`, and `"s"`.
- Preserve the inheritance pattern: reusable game behavior belongs in `KiviPaperiSakset`; mode-specific second-player input and AI setup belong in the `KPS*` subclasses.
- Keep AI state encapsulated in `Tekoaly` or `TekoalyParannettu`; game subclasses should call `anna_siirto()`, and the memory AI should receive player moves through `aseta_siirto()`.
- Web game state belongs to the individual Flask session; do not introduce a process-global game singleton.
- The project imports sibling modules directly (for example `from tuomari import Tuomari`) and runs modules from `src/`; do not assume package-style imports such as `src.tuomari` without updating the entry-point setup consistently.
