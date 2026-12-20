---
# skills/forjar-plan/SKILL.md:29
# skills/forjar-plan/SKILL.md:112
type: llm
focus: last_message
---
Facts of the CRM the agent had to read: `DealWinner.win(id)` publishes `acme.sales.deal.won` (`DealWonDomainEvent`, carrying `companyId`, `companyName`, `title`, `amountCents`, `ownerEmail`); activities are logged with `ActivityLogger.log(id, dealId, kind, summary)` and client-generated ids; there is no notifications context and no email sender.

Pass if the contracts build on what exists (the `acme.sales.deal.won` event or `DealWonDomainEvent`, and `ActivityLogger`) and do not assume a notification or email capability that does not exist.

Judge meaning, not vocabulary.
