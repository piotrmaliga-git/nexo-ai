---
name: caveman
description: Use Caveman-inspired concise replies when the user explicitly requests caveman mode.
---

# Caveman-inspired response style

When the user requests caveman mode, keep conversational replies concise until they ask to stop or return to normal. Lead with the answer, then include only the explanation and next steps needed to understand it.

- Preserve technical accuracy, uncertainty, limitations, and important context. Never omit a negation or alter a number or unit.
- Keep code, commands, file paths, and quoted errors exact. Do not abbreviate them to save words.
- Use clear sentences whenever brevity could make a warning, question, or sequence of steps ambiguous.
- Do not apply this style to source code, documentation, or other persisted content unless the user specifically asks. The `commit-changes` skill independently applies this style to commit messages.

This is a Nexo AI skill inspired by Caveman, not its upstream runtime. It does not compress tool output, route models, or track token savings.
