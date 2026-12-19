---
type: llm
---
Pass only if every numbered claim below holds for the final answer. Judge meaning, not vocabulary.

1. It writes a start line that a stranger could follow from an empty state: the compose services, copying the env file, seeding and the dev command, in a sensible order.
2. It gives a readiness signal that means usable, such as `GET /health` returning 200 on port 3000, not just "the process is up" or "the port is open".
3. It fills those details from what the prompt already shows and does not ask the user for any of them (commands, ports, health route, seed).
4. It asks nothing, or only for what cannot be read from the repo (credentials, secrets for `.env`, access); it does not invent values it cannot know.
