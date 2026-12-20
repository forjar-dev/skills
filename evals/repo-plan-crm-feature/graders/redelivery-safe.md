---
# skills/forjar-plan/SKILL.md:106
type: llm
focus: last_message
---
Facts of the CRM the agent had to read: `DealWinner.win(id)` publishes `acme.sales.deal.won` (`DealWonDomainEvent`, carrying `companyId`, `companyName`, `title`, `amountCents`, `ownerEmail`); activities are logged with `ActivityLogger.log(id, dealId, kind, summary)` and client-generated ids; there is no notifications context and no email sender.

Pass if the subscriber that creates the follow-up says how a redelivered won event is made safe (an id derived from the event, or deduplication), so the same event creates one follow-up.

Judge meaning, not vocabulary.
