# Copilot instructions

## Project and commands

This is a small Python 3.14 command-line implementation of rock-paper-scissors. This is a uv project. The source is in `src/`; modules import each other as top-level modules, so run the application with the repository root as the working directory:

```bash
python3.14 src/index.py
# or, if the environment has a project virtual environment:
uv run python src/index.py
```

The project has no build step. Byte-compilation is the available syntax/import check:

```bash
python3.14 -m compileall -q src
```

There is currently no tracked test suite, pytest configuration, linter, or formatter configuration. If pytest tests are added, run the full suite with:

```bash
pytest -q
```

Run one test module or test case with pytest's node ID:

```bash
pytest -q tests/test_example.py
pytest -q tests/test_example.py::test_case_name
```

## Architecture

- `src/index.py` is the CLI entry point. It prints the Finnish menu, reads one line, and passes the final character (`a`, `b`, or `c`) to `create_game`.
- `src/game_factory.py` is the composition/factory boundary. It maps `a` to two-human-player mode, `b` to a cycling AI, and `c` to the memory-based AI.
- `src/kivi_paperi_sakset.py` contains `KiviPaperiSakset`, the shared game loop. Subclasses implement `_toisen_siirto()`, and `_update()` can observe the valid first-player move after each round.
- `src/tuomari.py` owns score and tie state and determines winners using the rock/paper/scissors rules.
- `src/tekoaly.py` implements the repeating cycle `k`, `p`, `s`.
- `src/tekoaly_parannettu.py` stores a bounded move-history window and predicts the next move from occurrences of the most recently observed move.

The subclasses `KPSPelaajaVsPelaaja`, `KPSTekoaly`, and `KPSParempiTekoaly` extend the shared loop rather than duplicating input, validation, and score handling.

## Conventions

- Keep the CLI and domain text in Finnish, matching existing prompts and class names.
- All new code/comment additions or modifications should be done in english.
- The existing code must be reused as much as possible, and the game logic must not be reimplemented
- Preserve the move contract: accepted moves are only `"k"`, `"p"`, and `"s"`.
- Preserve the inheritance pattern: reusable game behavior belongs in `KiviPaperiSakset`; mode-specific second-player input and AI setup belong in the `KPS*` subclasses.
- Keep AI state encapsulated in `Tekoaly` or `TekoalyParannettu`; game subclasses should call `anna_siirto()`, and the memory AI should receive player moves through `aseta_siirto()`.
- The project imports sibling modules directly (for example `from tuomari import Tuomari`) and runs modules from `src/`; do not assume package-style imports such as `src.tuomari` without updating the entry-point setup consistently.
