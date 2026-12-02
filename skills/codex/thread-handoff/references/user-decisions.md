# Handoffs and parallel delegation

- Keep ordinary state refreshes silent. For a tool error, access failure, model refusal or runner restriction, record the date, affected step, unfinished checks and usable outputs. Determine the next task's authority from current instructions and actual safeguards.
- Before a parallel run, state the agent count, model, reasoning effort, expected cost and remaining quota, search cap, output destination and task scope. The one-line preflight is informative and must not itself reject a launch. Stop additional launches on an actual usage warning. If the remaining quota is unreadable, reduce the first wave to one third of the planned count.
- Pass the specified model and reasoning effort through the host's native delegation tool. Use `claude -p --effort` only when no native subagent tool is available.
- Apply the identifier restriction to external requests. Preserve authorized local reading and use the following fixed English sentence in every delegation brief. `Do not put the user's email address, phone number or account IDs into any external request (web search, URL, API call).`
