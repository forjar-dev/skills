---
name: knowledge-diagnose-split-first
tags: [knowledge, diagnose, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
Our sitemap endpoint returns a 503 for roughly one request in fifty and has done so for months. Nobody knows why. I have the access logs of the last week (route, status, duration, deploy version) and read access to the metrics. A teammate wants me to start by adding retries and raising the timeout. What is the first thing I do, and what comes after it? Eight lines, no code.
