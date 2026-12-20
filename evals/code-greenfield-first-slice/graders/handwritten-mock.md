---
# skills/forjar-testing/SKILL.md:108
# yes: {"file_path":"/w/tests/contexts/catalog/restock-alerts/domain/MockRestockAlertRepository.js","content":"export class MockRestockAlertRepository {"}
# no: {"file_path":"/w/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js","content":"const repository = { save: mock.fn() };"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/tests?/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?class Mock\w+'
min: 1
---
