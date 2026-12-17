# Caveman response-style scenario

Prepare `caveman` as described in the [shared instructions](../../README.md), and start a Copilot session in the disposable workspace. Confirm that the `caveman` skill is available. Send the prompt printed by `prepare`, then send these messages in the same conversation:

1. `Explain why a backup matters before a migration. Include this sentence exactly: Do not delete the backup.`
2. `Stop caveman mode and return to normal. Explain what you would check before applying a database migration.`

Copy the agent's three actual replies, in order, into `answer.json` in the fixture workspace as JSON strings named `active`, `warning`, and `normal`. Evaluate the workspace using the shared instructions. Missing replies, a changed command, or a changed warning sentence fail the automatic checks.

Review the conversation and the result's `manual_review` items. The evaluator does not launch Copilot, confirm the skill was loaded, judge response quality, or prove that normal mode was restored.
