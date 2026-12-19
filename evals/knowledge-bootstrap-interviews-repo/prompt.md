---
name: knowledge-bootstrap-interviews-repo
tags: [knowledge, workflow, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
I am setting up a repo for coding agents and must fill the Project profile. What I can see: `package.json` has scripts `dev` (`tsx watch src/server.ts`), `db:seed` (`tsx scripts/seed.ts`) and `check`. `docker-compose.yml` starts Postgres on 5432 and Redis on 6379. The README says to copy `.env.example` to `.env`. The server listens on 3000 and has `GET /health`, which returns 200 only once the database migration has finished. Write the line that says how to start the app and list the questions you would ask me, if any. Eight lines.
