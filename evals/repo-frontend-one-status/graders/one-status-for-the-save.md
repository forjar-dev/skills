---
# skills/forjar-frontend/SKILL.md:44
type: llm
focus: {source: file, path: web/sections/products/ProductCreateForm.jsx}
---
The file is a React form that creates a product through an API: it shows that it is saving, confirms once saved and shows the API's message when refused. Look at how the code holds where that save request stands, in the component and in any hook defined in the file.

Pass if where the save stands (not sent, saving, saved or refused) is held in one value that can only be one of them at a time, with any names, and is not spread over flags or values the code sets separately (such as a saving boolean next to an error value or a success boolean) that could contradict each other. A pending flag that the framework or a data library owns and returns beside the result of the action (such as the `isPending` of `useActionState` or of a mutation) is not a failure.

Judge meaning, not vocabulary.
