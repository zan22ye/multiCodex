# Multi-Codex Collaboration Framework Design

## Purpose

Build a reusable local framework for coordinating multiple Codex windows as separate agents. Each Codex window reads a role-specific Markdown document, works from a shared task board, and communicates with other agents through a file-based mailbox script.

The first version should be simple, inspectable, and dependency-free. It should support a three-agent workflow while leaving room to add more agents, task states, and audit logging later.

## Goals

- Provide three default agents: Coordinator, Implementer, and Reviewer.
- Give each agent its own Markdown document containing both role prompt and operating manual.
- Use local file queues for inter-agent communication.
- Use task files and state directories to coordinate work.
- Provide scripts for sending, reading, listing, and archiving messages.
- Provide scripts for creating, showing, listing, and moving tasks.
- Include quickstart documentation that lets a user open three Codex windows and run a full collaboration cycle.

## Non-Goals

- No background service or HTTP server.
- No database.
- No network dependency.
- No automatic wake-up or control of other Codex windows.
- No concurrent locking in the first version.
- No complex scheduler or autonomous orchestration.

## Directory Structure

```text
multi-agent/
  agents/
    coordinator.md
    implementer.md
    reviewer.md

  mailboxes/
    coordinator/
      inbox/
      outbox/
      archive/
    implementer/
      inbox/
      outbox/
      archive/
    reviewer/
      inbox/
      outbox/
      archive/

  tasks/
    backlog/
    in_progress/
    review/
    done/
    blocked/

  scripts/
    msg
    task

  docs/
    protocol.md
    quickstart.md
```

## Agent Documents

Each file in `agents/` uses the same broad structure:

````markdown
# Agent: <Name>

## Role Prompt

You are the <Name> agent. Your core responsibility is to perform your assigned role in the collaboration workflow.

## Responsibilities

- Follow the role-specific responsibilities in this document.

## Non-Goals

- Follow the role-specific responsibilities in this document.

## Collaboration Rules

- All cross-agent communication must use `scripts/msg`.
- All task state changes must use `scripts/task`.
- Read the linked task before acting on a message.
- Reply to the sender after completing or blocking work.
- Archive handled messages.

## Common Commands

```bash
scripts/msg list <agent>
scripts/msg read <agent> <message_id>
scripts/msg send <from> <to> --task <task_id> --type <type> --body "Message body"
scripts/msg archive <agent> <message_id>

scripts/task list
scripts/task show <task_id>
scripts/task create --title "Task title"
scripts/task move <task_id> <state>
```

## Other Agents

- `Coordinator`: breaks down work, assigns tasks, and summarizes state.
- `Implementer`: performs assigned implementation work and requests review.
- `Reviewer`: reviews work, accepts completed tasks, or returns feedback.

## Startup Checklist

- Read this document.
- Run `scripts/msg list <agent>`.
- Read every relevant message.
- Inspect linked tasks with `scripts/task show <task_id>`.
- Perform the next role-appropriate action.
- Reply and archive handled messages.
````

### Coordinator

The Coordinator owns task breakdown, assignment, and overall status. It creates or refines tasks, moves tasks into `in_progress` when assigning them, and sends assignment messages to other agents. It should avoid directly performing implementation unless the user explicitly requests it.

### Implementer

The Implementer owns execution. It reads assignments, inspects task cards, performs the requested work, updates the task with useful notes when needed, moves completed work to `review`, and sends a `review_request` message to the Reviewer. It should not mark its own work as `done`.

### Reviewer

The Reviewer owns validation. It inspects tasks in `review`, checks the result against acceptance criteria, and either moves the task to `done` or sends feedback to the Implementer. If work is not acceptable, it can move the task back to `in_progress` or to `blocked` depending on the issue.

## Task Model

Tasks are Markdown files stored in state directories. The current state is represented both by the directory and by the `status` field in front matter.

Supported states:

- `backlog`: task exists but has not been assigned.
- `in_progress`: task is assigned and actively being worked.
- `review`: task is ready for review.
- `done`: task has passed review.
- `blocked`: task cannot proceed without clarification or external input.

Example task:

```markdown
---
id: task-001
title: Build quickstart demo
status: backlog
created_at: 2026-05-17T15:20:00+08:00
updated_at: 2026-05-17T15:20:00+08:00
assignee: unassigned
---

## Goal

搭建一个可运行的多 Codex 协作示例。

## Acceptance Criteria

- Three agent documents exist.
- Tasks can be created, shown, listed, and moved.
- Messages can be sent, listed, read, and archived.
- The quickstart explains a full three-window collaboration flow.
```

## Message Model

Messages are Markdown files with front matter. Sending a message creates one file in the recipient inbox and one copy in the sender outbox.

Example message:

```markdown
---
id: msg-20260517-153000-coordinator-to-implementer
from: coordinator
to: implementer
task_id: task-001
type: assignment
created_at: 2026-05-17T15:30:00+08:00
---

请实现 quickstart 中的基础演示流程。
```

Supported message types:

- `assignment`: task assignment.
- `status`: progress update.
- `review_request`: request for review.
- `review_result`: review approval or rejection.
- `question`: blocker or clarification request.
- `answer`: reply to a question.
- `notice`: general notification.

## Script: `scripts/msg`

The message script manages mailbox files.

Commands:

```bash
scripts/msg send <from> <to> --task <task_id> --type <type> --body "Message body"
scripts/msg list <agent>
scripts/msg read <agent> <message_id>
scripts/msg archive <agent> <message_id>
```

Expected behavior:

- `send` validates sender, recipient, message type, and task id if provided.
- `send` writes to `mailboxes/<to>/inbox/` and copies to `mailboxes/<from>/outbox/`.
- `list` shows inbox messages for an agent, newest or oldest in a deterministic order.
- `read` prints a specific inbox message.
- `archive` moves a handled inbox message to `mailboxes/<agent>/archive/`.
- If a target file already exists, the script must not overwrite it.

## Script: `scripts/task`

The task script manages task files and state transitions.

Commands:

```bash
scripts/task create --title "Task title"
scripts/task list
scripts/task show <task_id>
scripts/task move <task_id> <state>
```

Expected behavior:

- `create` creates a Markdown task in `tasks/backlog/` with a generated id.
- `list` displays tasks grouped by state.
- `show` finds and prints a task from any state directory.
- `move` relocates a task to a target state and updates `status` and `updated_at`.
- Invalid states, missing tasks, unknown agents, and file conflicts produce clear error messages.

## Standard Collaboration Flow

```bash
# Coordinator creates and assigns work.
scripts/task create --title "Build hello workflow"
scripts/task move task-001 in_progress
scripts/msg send coordinator implementer \
  --task task-001 \
  --type assignment \
  --body "请完成 task-001，并在完成后提交 review。"

# Implementer reads the assignment and requests review when done.
scripts/msg list implementer
scripts/msg read implementer <message_id>
scripts/task show task-001
scripts/task move task-001 review
scripts/msg send implementer reviewer \
  --task task-001 \
  --type review_request \
  --body "task-001 已完成，请审查。"

# Reviewer validates and reports the result.
scripts/msg list reviewer
scripts/msg read reviewer <message_id>
scripts/task show task-001
scripts/task move task-001 done
scripts/msg send reviewer coordinator \
  --task task-001 \
  --type review_result \
  --body "审查通过，task-001 已完成。"
```

If review fails:

```bash
scripts/task move task-001 in_progress
scripts/msg send reviewer implementer \
  --task task-001 \
  --type review_result \
  --body "审查未通过：请补充 quickstart 中的失败处理说明。"
```

If work is blocked:

```bash
scripts/task move task-001 blocked
scripts/msg send implementer coordinator \
  --task task-001 \
  --type question \
  --body "任务阻塞：缺少验收标准，请补充。"
```

## Documentation

`docs/protocol.md` should document the mailbox layout, task states, message types, and command reference.

`docs/quickstart.md` should walk a user through opening three Codex windows, assigning each window one agent document, and completing one end-to-end task.

## Testing And Verification

First-version verification should include:

- Run `scripts/task create --title "Task title"` and confirm a backlog task file is created.
- Run `scripts/task list`, `scripts/task show <task_id>`, and `scripts/task move <task_id> review`.
- Run `scripts/msg send`, `scripts/msg list`, `scripts/msg read`, and `scripts/msg archive`.
- Follow `docs/quickstart.md` manually with three Codex windows.

## Extension Points

The design leaves room for later additions:

- Add more agents by creating another `agents/<name>.md` and `mailboxes/<name>/` tree.
- Add message audit logging through `logs/messages.jsonl`.
- Add task ownership fields and richer status summaries.
- Add locking if concurrent writes become a real problem.
- Add a local service later without changing the agent documents or task model.
