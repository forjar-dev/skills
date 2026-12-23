---
# skills/forjar-frontend/SKILL.md:44
type: llm
focus: trace
---
The task was a form that creates a product through an API: it shows that it is saving, confirms once saved and shows the API's message when refused. Look at the code the agent wrote for the state of that save request, in the component and in any hook it uses.

Pass if where the save stands (not sent, saving, saved or refused) is held in one value that can only be one of them at a time, with any names, and is not spread over separately set flags or values (such as a saving boolean next to an error value or a success boolean) that could contradict each other.

Judge meaning, not vocabulary.
