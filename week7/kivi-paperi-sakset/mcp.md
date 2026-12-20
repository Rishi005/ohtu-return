How did using the Playwright MCP server go, and did the agent find problems with the browser?
The agent was able to use playright mcp without issues, it found one problem that did not affect gameplay, and did nt test a few things. 
Failed findings: The browser console reports 404 NOT FOUND for /favicon.ico, it is a minor resource-loading issue.
Not fully tested: Playing an entire match to 3–1 in the simple and improved AI modes; all special-character, extremely long, and empty move variants through direct HTTP submission.

Did the agent take the skill into use without a separate request? How did the wording of the description affect this?

Yes the agent found the skill without me prompting /ui-testaus. It wasn't able to detect the skill at first but it worked once i restarted the chat and it re-updated all file in it's context. The description helped copilot use the skill after I pormpted it because the description clarifies to use the skill when the user requests any ui testing. 

When would you use a skill, when a prompt file and when an instructions file?

An instructions file is something static made at the beginning that specifies how the program shoul be run, its architecture, and commands. Its read at the beginning of the agent session to give it context of the project. 

A prompt file is something we call manually if its a repetitive prompt. The agent can only use it if we call it. It is useful if we have repetitive promps that we dont want to keep retyping, so we can just manually trigger that prompt by using the command in the chat. 

A skill is something that the agent should be able to identify when to use on it's own, meaning that we do not trigger it's usage. The agent reads the description and sees if our reqest/prompt matches the description, then based on that decides whether or not to use the skill. It is useful for specifying how a task should be one, and good for repetitive work as well. 