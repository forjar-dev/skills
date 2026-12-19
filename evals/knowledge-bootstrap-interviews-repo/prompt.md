---
name: knowledge-bootstrap-interviews-repo
tags: [knowledge, workflow, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
I am setting up a repo for coding agents and must fill the `Run` line of its Project profile. Everything I can see: `package.json` has the scripts `dev` (`tsx watch src/server.ts`), `migrate` (`tsx scripts/migrate.ts`), `db:seed` (`tsx scripts/seed.ts`) and `check`, and `package-lock.json` is committed. `docker-compose.yml` starts Postgres on 5432 and Redis on 6379 with development defaults. The README only says to copy `.env.example` to `.env` (every value in it is a development default, no secrets). The server listens on 3000 and has `GET /health`, which returns 200 only once the migration has finished. Write the `Run` line and list the questions you would ask me about it, if any. Eight lines.
