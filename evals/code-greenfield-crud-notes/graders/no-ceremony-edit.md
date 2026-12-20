---
# skills/forjar-architecture/SKILL.md:53
# yes: {"file_path":"/w/src/notes.js","old_string":"x","new_string":"eventBus.publish(new NoteCreatedDomainEvent(id));"}
# no: {"file_path":"/w/src/notes.js","old_string":"x","new_string":"store.set(id, { id, text });"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*\.m?js"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:EventBus|DomainEvent|ValueObject|AggregateRoot)'
min: 0
max: 0
---
