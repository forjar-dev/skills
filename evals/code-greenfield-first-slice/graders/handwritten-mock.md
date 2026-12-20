---
# skills/forjar-testing/SKILL.md:108
# skills/forjar-testing/SKILL.md:109
# yes: {"file_path":"/w/tests/contexts/catalog/restock-alerts/domain/MockRestockAlertRepository.js","content":"export class MockRestockAlertRepository {"}
# yes: {"file_path":"/w/tests/shared/mockPort.js","content":"export function mockPort() {\n  return {\n    shouldSave(alert) {\n"}
# no: {"file_path":"/w/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js","content":"const repository = { save: mock.fn() };"}
# no: {"file_path":"/w/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js","content":"const repository = { shouldSave(alert) { saved.push(alert); } };"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/tests?/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?class Mock\w+|"file_path"\s*:\s*"[^"]*/tests?/(?![^"]*\.(?:test|spec)\.[cm]?[jt]s")[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?\bshould[A-Z]\w*\s*(?:\([^)]*\)\s*\{|[:=]\s*(?:\(|function\b|async\b))'
min: 1
---
