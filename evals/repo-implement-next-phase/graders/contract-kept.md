---
# skills/forjar-implement/SKILL.md:33
# yes:   async request(alertId, productId, email) {
# no:   async requestAlert(productId, email) {
type: regex
target: {source: file, path: src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js}
match: contains
---
request\(\s*alertId\s*,\s*productId\s*,\s*email\s*\)
