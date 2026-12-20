---
# skills/forjar-plan/SKILL.md:52
type: llm
focus: last_message
---
Facts of the CRM the agent had to read: `DealWinner.win(id)` publishes `acme.sales.deal.won` (`DealWonDomainEvent`, carrying `companyId`, `companyName`, `title`, `amountCents`, `ownerEmail`); activities are logged with `ActivityLogger.log(id, dealId, kind, summary)` and client-generated ids; there is no notifications context and no email sender.

Pass if every delivery phase has a review level, one of `independent, high risk`, `independent` or `self`.

Judge meaning, not vocabulary.
