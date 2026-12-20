---
# skills/forjar-architecture/SKILL.md:53
# yes: {"file_path":"/w/src/notes/Note.js","content":"export class Note extends AggregateRoot {"}
# no: {"file_path":"/w/src/notes.js","content":"export function createNote(store, text) {"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*\.m?js"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:EventBus|DomainEvent|ValueObject|AggregateRoot)'
min: 0
max: 0
---
