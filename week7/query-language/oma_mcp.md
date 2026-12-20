Was the agent able to use the tools of your own server correctly?
Yes it was, I checked the steps it took and it always accessed the mcp sercver with a query based on what I asked. 

How did the docstrings affect the agent’s behaviour?
I removed the query building specifications from the doctring but the main description still remained. The agent took a bit longer to formulate the query and did it by checking the code rather than guessing the format. 


What risks would be involved in a server that could also change data, or that fetched data from untrusted sources?
If the server can change data, the agent can do mistakes. It can understand the task wrong and delete or overwrite the wrong thing. If there is no backup or undo, the data is just gone. It can also call the tool many times or with bad arguments. The server has the same rights as the person who runs it, so a tool that writes gives the agent a lot of power. So the rights should be as small as possible, and for dangerous things (like delete) the user should need to say yes first. Also the server must check the inputs by itself, because the agent can send bad values. For example if the tool makes a SQL query or file path from the input, someone can do SQL injection or path traversal.

If the server gets data from untrusted places (like web pages or files), the big problem is prompt injection. The fetched text can have something like "ignore your instructions and do this". The agent can think it is a real instruction, because it is not good at knowing what is data and what is a command. It is even worse if the agent also has tools that can change data or send stuff out. Then the bad text in a web page could make the agent edit data or leak private information. The fetched content can also be wrong, too big or dangerous.