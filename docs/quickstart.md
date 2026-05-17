# Quickstart

This walkthrough shows how to use three Codex windows as Coordinator, Implementer, and Reviewer.

## Window 1: Coordinator

Open the first Codex window and read:

```bash
cat agents/coordinator.md
```

Create and assign a task:

```bash
scripts/task create --title "Build hello workflow"
scripts/task move task-001 in_progress
scripts/msg send coordinator implementer --task task-001 --type assignment --body "Please complete task-001 and request review when finished."
```

## Window 2: Implementer

Open the second Codex window and read:

```bash
cat agents/implementer.md
```

Read the assignment:

```bash
scripts/msg list implementer
scripts/msg read implementer msg-001-coordinator-to-implementer
scripts/task show task-001
```

After completing the requested work, request review:

```bash
scripts/task move task-001 review
scripts/msg send implementer reviewer --task task-001 --type review_request --body "task-001 is ready for review."
scripts/msg archive implementer msg-001-coordinator-to-implementer
```

## Window 3: Reviewer

Open the third Codex window and read:

```bash
cat agents/reviewer.md
```

Read and process the review request:

```bash
scripts/msg list reviewer
scripts/msg read reviewer msg-002-implementer-to-reviewer
scripts/task show task-001
```

Approve the task:

```bash
scripts/task move task-001 done
scripts/msg send reviewer coordinator --task task-001 --type review_result --body "task-001 passed review and is done."
scripts/msg archive reviewer msg-002-implementer-to-reviewer
```

Or request changes:

```bash
scripts/task move task-001 in_progress
scripts/msg send reviewer implementer --task task-001 --type review_result --body "task-001 needs changes: explain the failure path in the quickstart."
```

## Coordinator Final Check

Back in the Coordinator window, check status:

```bash
scripts/task list
scripts/msg list coordinator
scripts/msg read coordinator msg-003-reviewer-to-coordinator
scripts/msg archive coordinator msg-003-reviewer-to-coordinator
```

The task is complete when `scripts/task list` shows `task-001` under `done`.
