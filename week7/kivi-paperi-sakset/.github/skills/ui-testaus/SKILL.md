---
name: ui-testaus
description: 'Tests the web user interface of the application with a browser. Use when the user interface has been changed or when asked to test the user interface.'
---

 
## 1. Start the application
 
- Start command: `uv run python src/web_app.py>`
- Port: `port 5000`, so the app is at `http://localhost:5000/`
 
Rules for starting the app:
 
- Start it in the background so you can keep using the terminal.
- Wait until the page opens in the browser before starting the tests. If it doesn't start, don't continue. Write in the report that the start failed and show the error.
- When you are done, stop the app so it doesn't stay running.
 
## 2. How to test

Do the testing with a browser using **Playwright MCP**. Don't only read the code or only run the unit tests, because the point is to try the UI like a real user.
 
If Playwright MCP is not available (the browser tools are missing), say that clearly in the report and stop. Don't pretend that you tested something.
 
For each situation below, open the page, do the steps in the browser and check what the page really shows. Take a screenshot if something looks wrong.
 
Don't change any code while testing. If you find a bug, only write it down in the report.
 
## 3. What to test
 
### Game modes
 
Test every game mode that the app has:
 
- player vs player
- player vs the simple computer
- player vs the improved computer
 
Check that each mode can be started and that moves can be played. Check also that the page shows the moves and the scores (or wins) correctly after each round.
 
### Situations
 
For each game mode, try at least these:
 
1. **A normal round.** Play one round with valid moves and check the result (who won, or tie) is correct. Check all three moves (rock, paper, scissors) at least once in the player vs player mode.
2. **A tie.** Play the same move for both players and check that it is shown as a tie and nobody gets a win.
3. **The game ending.** The game ends when one player has a lead of two wins. Play it through until that happens and check that the game really ends then, and not earlier or later. Check also that the end of the game is shown on the page and that you can't keep playing after it.
4. **A game that doesn't end right away.** For example one player wins, then the other wins, so the lead is not two yet. Check that the game continues.
5. **Invalid input.** Try things like an empty move, a move that is not rock, paper or scissors (`x`, `kivi123`, a very long text, special characters like `<script>`), and for the page with forms also a missing field. Check that the app doesn't crash, that it shows a clear error or ignores the input, and that the game state doesn't get messed up.
6. **Starting a new game.** After a game has ended, start a new one and check that the scores are reset.
7. **Reloading and going back.** Reload the page in the middle of a game and use the browser back button. Check that nothing breaks.
 
If the app has other pages or buttons that are not mentioned here, test them too.
 
## 4. Report
 
When you are done, write a report. It has these parts:
 
1. How you started the app (command and port).
2. A list of all the situations you tested. For each one write:
   - the game mode
   - what you did
   - the expected result
   - the actual result
   - **OK** or **FAIL**
3. A list of the failed ones with a short description of what went wrong and how to repeat it. Add the screenshot if you took one.
4. Anything you couldn't test, and why.
5. A short summary: how many situations were tested and how many passed.
 
Be honest in the report. If you didn't test some situation, don't mark it as OK.
 