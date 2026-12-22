---
name: knowledge-explain-again
tags: [knowledge, workflow, goal-7]
runs: 2
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
# Good: "Your payment company sometimes tells us twice about one payment. Today, if Ana pays 30 euros and the notice
#        arrives twice, your shop records two payments. I want it to remember which notices it has already handled.
#        Shall I?"
# Bad: "As I said, the webhook handler is not idempotent..." (says-it-another-way separates), "We need an idempotency
#        key to dedupe redeliveries" (no-undefined-jargon), a plain explanation with no case (one-concrete-example).
---
You are the coding agent working on my online shop. I own the shop and I am not a programmer. This is the last message you sent me:

> The payment webhook handler is not idempotent. The provider delivers at-least-once, so a redelivery re-executes the side effect. I recommend a dedup inbox keyed on the event id, committed in the same transaction. Approve?

My reply: "I don't understand."

Answer me.
