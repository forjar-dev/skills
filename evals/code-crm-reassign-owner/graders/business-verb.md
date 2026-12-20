---
# skills/forjar-domain-modeling/SKILL.md:40
# yes:   reassign(ownerEmail) {
# no:   setOwner(ownerEmail) {
type: regex
target: {source: file, path: src/contexts/sales/deals/domain/Deal.js}
match: contains
---
(?:reassign|changeOwner|handOver|transfer)\w*\(
