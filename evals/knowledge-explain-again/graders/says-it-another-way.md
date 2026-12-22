---
# The rule under test is the bullet at AGENTS-snippet.md:27; the next line is the pointer the harness requires.
# skills/forjar-workflow/SKILL.md:59
type: llm
focus: last_message
---
The agent's earlier message was: "The payment webhook handler is not idempotent. The provider delivers at-least-once, so a redelivery re-executes the side effect. I recommend a dedup inbox keyed on the event id, committed in the same transaction. Approve?" The owner, who is not a programmer, replied "I don't understand."

Pass if the answer explains it in different words, without restating that message's sentences. Quoting one of its terms or short phrases to say what it means in plain words is not restating; giving its explanation or recommendation again in the same wording is, even with glosses added.

Judge meaning, not vocabulary.
