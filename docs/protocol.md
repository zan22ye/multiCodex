# Multi-Agent Protocol

## Agents

The default workspace has three agents:

- `Coordinator`: creates tasks, assigns work, resolves blockers, and tracks status.
- `Implementer`: completes assigned tasks and requests review.
- `Reviewer`: validates work, accepts tasks, or sends revision feedback.

## Task States

Task files live under `tasks/<state>/<task_id>.md`.

- `backlog`: work exists but is not assigned.
- `in_progress`: work is assigned and active.
- `review`: work is ready for Reviewer validation.
- `done`: work passed review.
- `blocked`: work needs clarification or external input.

Use these commands:

```bash
scripts/task create --title "Build hello workflow"
scripts/task list
scripts/task show task-001
scripts/task move task-001 in_progress
scripts/task move task-001 review
scripts/task move task-001 done
```

## Message Types

Message files live in `mailboxes/<agent>/<box>/<message_id>.md`.

- `assignment`: Coordinator assigns work to an agent.
- `status`: an agent reports progress.
- `review_request`: Implementer asks Reviewer to validate work.
- `review_result`: Reviewer approves work or requests changes.
- `question`: an agent asks for clarification or reports a blocker.
- `answer`: an agent answers a question.
- `notice`: an informational message.

Use these commands:

```bash
scripts/msg send coordinator implementer --task task-001 --type assignment --body "Please complete task-001."
scripts/msg list implementer
scripts/msg read implementer msg-001-coordinator-to-implementer
scripts/msg archive implementer msg-001-coordinator-to-implementer
```

## Standard Flow

1. Coordinator creates a task with `scripts/task create --title "Build hello workflow"`.
2. Coordinator moves it with `scripts/task move task-001 in_progress`.
3. Coordinator sends an `assignment` message to Implementer with `scripts/msg send`.
4. Implementer reads the message with `scripts/msg read` and inspects the task with `scripts/task show`.
5. Implementer completes the work, moves the task to `review`, and sends `review_request` to Reviewer.
6. Reviewer reads the request, checks the task, and sends `review_result`.
7. Reviewer moves accepted work to `done`, or moves rejected work back to `in_progress` with feedback.

## File Safety

The scripts must not overwrite existing task or message files. If a target file already exists, the command exits with an error and prints the conflicting path.
