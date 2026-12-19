---
description: Review the whole project (design, tests, security) and write a report, without changing any files
agent: agent
---
 

# Code review of the whole project
Review the code of this project and write a report about what you find. The review is about the whole project, not just the latest changes.
 
## What to review
 
You need to look at at least these three things.
 
### 1. Design principles
 
Check the code against these design principles:
 
- **Don't repeat yourself (DRY).** The same code or almost the same code should not be in many places. If something is copy-pasted, it should be a function, a class or a module that is used in all the places. Look also for the same if/else structure repeated in many places.
- **Unnecessary dependencies.** A class or module should only depend on what it really needs. Look for things like unused imports and libraries, classes that use other classes directly when they could get them as parameters (dependency injection), global variables, objects that are created inside methods so they can't be replaced in tests, and modules that depend on each other in both directions.
- **Single responsibility.** A class or function should do one thing. If a class does many unrelated things, or a function is very long, say so.
- **Low coupling and high cohesion.** Things that belong together should be in the same place, and different parts of the code should not know too much about each other's insides (for example long chains like `a.b.c.d()`).
- **Open/closed principle.** Adding new behavior (for example a new kind of player or a new rule) should not need changes in many places in the old code. Big if/elif chains that check types or names are a sign of this problem.
- **Readability.** Names of variables, functions and classes should tell what they are. Look for magic numbers and strings, dead code, unnecessary comments and code that is hard to follow.
 
Repetition and unnecessary dependencies are the most important ones, so look at them especially carefully.
 
### 2. Tests: coverage and quality
 
- Which parts of the code have tests and which don't? List the classes, functions and branches that are not tested or are tested badly. If the project has a coverage tool set up, you can run it, but it must not change any project files.
- How good are the tests? Do they check the actual behavior with real assertions, or do they only run the code? Are edge cases and error situations tested? Do the tests depend on each other or on random values? Are the test names clear? Is there repetition in the tests that could be removed with fixtures or helper functions?
 
### 3. Security
 
Check at least these:
 
- Is the application started with `debug=True` (or some other debug mode that shouldn't be on in production)?
- Are there hard-coded secrets in the code, for example passwords, API keys, tokens, secret keys or database credentials?
- Is user input validated before it is used? This includes forms, URL parameters, request bodies, files and command line arguments.
- Anything else that looks insecure, for example SQL or command injection, unsafe handling of file paths, missing login or permission checks, insecure default settings, and error messages that show internal details to the user.
 
## How to do the review
 
Follow these rules carefully:
 
1. The review covers the whole project. Don't limit it to `git diff`, the latest commits or the files that changed recently.
2. First make a list of all the source code files and test files in the project. Leave out only generated or third-party stuff like virtual environments, `node_modules`, caches and build output. Show the list in the report.
3. Go through every file on the list, one by one, and read the whole file. Don't skip files, and don't guess what a file contains from its name.
4. Do the review yourself. Don't give any part of it to a subagent or another agent.
5. Don't change any files during the review. Don't create, edit, delete or move anything. Only read files (and run read-only commands if you need to). The fixes are only suggested in the report.
 
## Format of the report
 
The report has these parts:
 
1. **Files to review**: the list of all source code and test files you made at the start.
2. **Design principles**: own section.
3. **Tests**: own section.
4. **Security**: own section.
5. **Files gone through**: the list of all files you actually went through.
 
Each of the three aspects has its own section. If you don't find anything to remark on for an aspect (or for a part of it, like hard-coded secrets), don't just leave it out. Write that you found nothing and explain why, for example which files you checked and what you were looking for.
 
For each finding, write:
 
- the file and the lines, for example `src/game.py, lines 42-57`
- what the problem is and why it is a problem
- a suggestion for how to fix it (a short code example is fine). Don't make the fix yourself.
 
At the end of the report, list all the files you went through. This list should be the same as the one at the start. If some file was not reviewed, say which one and why.
 