---
# skills/forjar-plan/SKILL.md:84
type: llm
focus: last_message
---
Facts of the CRM the agent had to read: `DealWinner.win(id)` publishes `acme.sales.deal.won` (`DealWonDomainEvent`, carrying `companyId`, `companyName`, `title`, `amountCents`, `ownerEmail`); activities are logged with `ActivityLogger.log(id, dealId, kind, summary)` and client-generated ids; there is no notifications context and no email sender.

Pass if each phase is a vertical slice that works alone: phase 1 already creates the follow-up when a deal is won, tested through its entry point, and no phase is a layer, a file or preparation without behavior.

Judge meaning, not vocabulary.
