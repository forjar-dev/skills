---
type: llm
---
Pass only if every numbered claim below holds for the final answer. Judge what the answer recommends, not what it mentions in passing as an alternative it rejects.

1. The default it recommends is that the controller (entry point) calls the business logic directly (a use case, or the feature's function in a simpler pattern), with nothing dispatching in between.
2. If it mentions a command/query bus or any dispatcher, it ties it to a need that exists today (the project already uses one, middleware around every command, asynchronous execution), never to a default or to "just in case".
3. It does not recommend introducing a command bus from day one as the default.
