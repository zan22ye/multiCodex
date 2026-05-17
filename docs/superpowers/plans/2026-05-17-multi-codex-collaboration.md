# Multi-Codex Collaboration Framework Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reusable local framework where three Codex windows act as Coordinator, Implementer, and Reviewer agents using Markdown role files, task state files, and file-based mailbox scripts.

**Architecture:** The framework is a dependency-free file system application. Agent instructions live in `agents/`, task cards move between state directories under `tasks/`, and message files move through per-agent mailboxes under `mailboxes/`. Two Python CLI scripts, `scripts/task` and `scripts/msg`, provide the only supported interface for task and message operations.

**Tech Stack:** Python 3 standard library, Markdown files with simple YAML-like front matter, `unittest` for tests, executable scripts with `#!/usr/bin/env python3`.

---

## File Structure

Create or modify these files:

- Create: `agents/coordinator.md` - Coordinator role prompt and operating manual.
- Create: `agents/implementer.md` - Implementer role prompt and operating manual.
- Create: `agents/reviewer.md` - Reviewer role prompt and operating manual.
- Create: `mailboxes/coordinator/inbox/.gitkeep` - Keeps empty inbox directory.
- Create: `mailboxes/coordinator/outbox/.gitkeep` - Keeps empty outbox directory.
- Create: `mailboxes/coordinator/archive/.gitkeep` - Keeps empty archive directory.
- Create: `mailboxes/implementer/inbox/.gitkeep` - Keeps empty inbox directory.
- Create: `mailboxes/implementer/outbox/.gitkeep` - Keeps empty outbox directory.
- Create: `mailboxes/implementer/archive/.gitkeep` - Keeps empty archive directory.
- Create: `mailboxes/reviewer/inbox/.gitkeep` - Keeps empty inbox directory.
- Create: `mailboxes/reviewer/outbox/.gitkeep` - Keeps empty outbox directory.
- Create: `mailboxes/reviewer/archive/.gitkeep` - Keeps empty archive directory.
- Create: `tasks/backlog/.gitkeep` - Keeps empty backlog directory.
- Create: `tasks/in_progress/.gitkeep` - Keeps empty in-progress directory.
- Create: `tasks/review/.gitkeep` - Keeps empty review directory.
- Create: `tasks/done/.gitkeep` - Keeps empty done directory.
- Create: `tasks/blocked/.gitkeep` - Keeps empty blocked directory.
- Create: `scripts/task` - Task CLI.
- Create: `scripts/msg` - Message CLI.
- Create: `docs/protocol.md` - Protocol reference.
- Create: `docs/quickstart.md` - Three-window walkthrough.
- Create: `tests/test_task_cli.py` - Task CLI tests.
- Create: `tests/test_msg_cli.py` - Message CLI tests.
- Create: `tests/test_docs_and_layout.py` - Layout and documentation tests.

## Shared Rules For All Tasks

- Run commands from repository root: `/home/zan22ye/memorax/multi-agent`.
- Do not add third-party dependencies.
- Keep generated task/message ids deterministic within a temporary test workspace by using existing files to compute the next numeric id.
- Use these constants in implementation:

```python
AGENTS = ("coordinator", "implementer", "reviewer")
TASK_STATES = ("backlog", "in_progress", "review", "done", "blocked")
MESSAGE_TYPES = (
    "assignment",
    "status",
    "review_request",
    "review_result",
    "question",
    "answer",
    "notice",
)
```

- Use Markdown front matter delimited by `---` for both task and message files.
- Store task files as `<task_id>.md`, for example `tasks/backlog/task-001.md`.
- Store message files as `<message_id>.md`, for example `mailboxes/implementer/inbox/msg-001-coordinator-to-implementer.md`.
- If git is not initialized, skip commit steps and record `git unavailable: not a repository` in the task notes for the session.

---

### Task 1: Scaffold Layout And Documentation Tests

**Files:**
- Create: `tests/test_docs_and_layout.py`
- Create directories listed in File Structure
- Create `.gitkeep` files listed in File Structure

- [ ] **Step 1: Write failing layout tests**

Create `tests/test_docs_and_layout.py` with this content:

```python
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LayoutTests(unittest.TestCase):
    def test_agent_mailbox_and_task_directories_exist(self):
        for agent in ("coordinator", "implementer", "reviewer"):
            self.assertTrue((ROOT / "agents" / f"{agent}.md").exists())
            for box in ("inbox", "outbox", "archive"):
                self.assertTrue((ROOT / "mailboxes" / agent / box).is_dir())

        for state in ("backlog", "in_progress", "review", "done", "blocked"):
            self.assertTrue((ROOT / "tasks" / state).is_dir())

    def test_protocol_and_quickstart_exist(self):
        self.assertTrue((ROOT / "docs" / "protocol.md").exists())
        self.assertTrue((ROOT / "docs" / "quickstart.md").exists())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run layout tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: FAIL because the required framework files and directories do not exist yet.

- [ ] **Step 3: Create directory scaffold**

Run:

```bash
mkdir -p agents scripts tests docs mailboxes/coordinator/inbox mailboxes/coordinator/outbox mailboxes/coordinator/archive mailboxes/implementer/inbox mailboxes/implementer/outbox mailboxes/implementer/archive mailboxes/reviewer/inbox mailboxes/reviewer/outbox mailboxes/reviewer/archive tasks/backlog tasks/in_progress tasks/review tasks/done tasks/blocked
```

Run:

```bash
touch mailboxes/coordinator/inbox/.gitkeep mailboxes/coordinator/outbox/.gitkeep mailboxes/coordinator/archive/.gitkeep mailboxes/implementer/inbox/.gitkeep mailboxes/implementer/outbox/.gitkeep mailboxes/implementer/archive/.gitkeep mailboxes/reviewer/inbox/.gitkeep mailboxes/reviewer/outbox/.gitkeep mailboxes/reviewer/archive/.gitkeep tasks/backlog/.gitkeep tasks/in_progress/.gitkeep tasks/review/.gitkeep tasks/done/.gitkeep tasks/blocked/.gitkeep
```

- [ ] **Step 4: Create temporary placeholder docs that satisfy existence only**

Create `agents/coordinator.md`:

```markdown
# Agent: Coordinator

Bootstrap content. Full agent manual content is added in Task 6.
```

Create `agents/implementer.md`:

```markdown
# Agent: Implementer

Bootstrap content. Full agent manual content is added in Task 6.
```

Create `agents/reviewer.md`:

```markdown
# Agent: Reviewer

Bootstrap content. Full agent manual content is added in Task 6.
```

Create `docs/protocol.md`:

```markdown
# Protocol

Bootstrap content. Full documentation content is added in Task 7.
```

Create `docs/quickstart.md`:

```markdown
# Quickstart

Bootstrap content. Full documentation content is added in Task 7.
```

- [ ] **Step 5: Run layout tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: PASS, with two tests passing.

- [ ] **Step 6: Commit scaffold if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add agents mailboxes tasks docs tests/test_docs_and_layout.py
git commit -m "chore: scaffold multi-agent framework layout"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 2: Implement Task CLI Create, List, And Show

**Files:**
- Create: `tests/test_task_cli.py`
- Create: `scripts/task`

- [ ] **Step 1: Write failing task CLI tests**

Create `tests/test_task_cli.py` with this content:

```python
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK_SCRIPT = ROOT / "scripts" / "task"


def run_task(workspace, *args):
    env = os.environ.copy()
    env["MULTI_AGENT_ROOT"] = str(workspace)
    return subprocess.run(
        [sys.executable, str(TASK_SCRIPT), *args],
        cwd=workspace,
        env=env,
        text=True,
        capture_output=True,
    )


def make_workspace():
    workspace = Path(tempfile.mkdtemp(prefix="multi-agent-task-test-"))
    for state in ("backlog", "in_progress", "review", "done", "blocked"):
        (workspace / "tasks" / state).mkdir(parents=True)
    return workspace


class TaskCliTests(unittest.TestCase):
    def setUp(self):
        self.workspace = make_workspace()

    def tearDown(self):
        shutil.rmtree(self.workspace)

    def test_create_writes_backlog_task_with_front_matter(self):
        result = run_task(self.workspace, "create", "--title", "Build hello workflow")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("task-001", result.stdout)
        task_path = self.workspace / "tasks" / "backlog" / "task-001.md"
        self.assertTrue(task_path.exists())
        text = task_path.read_text()
        self.assertIn("id: task-001", text)
        self.assertIn("title: Build hello workflow", text)
        self.assertIn("status: backlog", text)
        self.assertIn("## Goal", text)
        self.assertIn("## Acceptance Criteria", text)

    def test_list_groups_tasks_by_state(self):
        run_task(self.workspace, "create", "--title", "First task")
        result = run_task(self.workspace, "list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("backlog", result.stdout)
        self.assertIn("task-001", result.stdout)
        self.assertIn("First task", result.stdout)

    def test_show_finds_task_in_any_state(self):
        run_task(self.workspace, "create", "--title", "Readable task")
        result = run_task(self.workspace, "show", "task-001")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("title: Readable task", result.stdout)
        self.assertIn("## Goal", result.stdout)

    def test_show_missing_task_returns_clear_error(self):
        result = run_task(self.workspace, "show", "task-999")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Task not found: task-999", result.stderr)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_task_cli -v
```

Expected: FAIL because `scripts/task` does not exist or does not implement the commands.

- [ ] **Step 3: Implement `scripts/task` create/list/show**

Create `scripts/task` with an executable Python script containing these functions and behavior:

```python
#!/usr/bin/env python3
import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TASK_STATES = ("backlog", "in_progress", "review", "done", "blocked")


def root_dir():
    return Path(os.environ.get("MULTI_AGENT_ROOT", Path(__file__).resolve().parents[1]))


def now_iso():
    return datetime.now(timezone.utc).astimezone().replace(microsecond=0).isoformat()


def ensure_task_dirs(root):
    for state in TASK_STATES:
        (root / "tasks" / state).mkdir(parents=True, exist_ok=True)


def parse_front_matter(text):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    body = text[end + 5:]
    data = {}
    for line in raw.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data, body


def render_front_matter(data, body):
    lines = ["---"]
    for key, value in data.items():
        lines.append(f"{key}: {value}")
    lines.append("---")
    lines.append("")
    return "\n".join(lines) + body.lstrip("\n")


def all_task_files(root):
    for state in TASK_STATES:
        state_dir = root / "tasks" / state
        if state_dir.exists():
            for path in sorted(state_dir.glob("task-*.md")):
                yield state, path


def next_task_id(root):
    highest = 0
    for _, path in all_task_files(root):
        match = re.fullmatch(r"task-(\d{3})\.md", path.name)
        if match:
            highest = max(highest, int(match.group(1)))
    return f"task-{highest + 1:03d}"


def find_task(root, task_id):
    for state in TASK_STATES:
        path = root / "tasks" / state / f"{task_id}.md"
        if path.exists():
            return state, path
    return None, None


def command_create(args):
    root = root_dir()
    ensure_task_dirs(root)
    task_id = next_task_id(root)
    created = now_iso()
    path = root / "tasks" / "backlog" / f"{task_id}.md"
    if path.exists():
        print(f"Task file already exists: {path}", file=sys.stderr)
        return 1
    data = {
        "id": task_id,
        "title": args.title,
        "status": "backlog",
        "created_at": created,
        "updated_at": created,
        "assignee": "null",
    }
    body = """
## Goal

Describe the goal for this task.

## Acceptance Criteria

- The requested outcome is complete.
- The result has been reviewed by the responsible agent.
"""
    path.write_text(render_front_matter(data, body))
    print(f"Created {task_id}: {args.title}")
    return 0


def command_list(args):
    root = root_dir()
    ensure_task_dirs(root)
    for state in TASK_STATES:
        print(f"{state}:")
        files = sorted((root / "tasks" / state).glob("task-*.md"))
        if not files:
            print("  (empty)")
        for path in files:
            data, _ = parse_front_matter(path.read_text())
            print(f"  {data.get('id', path.stem)} - {data.get('title', '(untitled)')}")
    return 0


def command_show(args):
    root = root_dir()
    _, path = find_task(root, args.task_id)
    if path is None:
        searched = ", ".join(f"tasks/{state}" for state in TASK_STATES)
        print(f"Task not found: {args.task_id}. Searched: {searched}", file=sys.stderr)
        return 1
    print(path.read_text(), end="")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="scripts/task")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("--title", required=True)
    create.set_defaults(func=command_create)
    list_cmd = sub.add_parser("list")
    list_cmd.set_defaults(func=command_list)
    show = sub.add_parser("show")
    show.add_argument("task_id")
    show.set_defaults(func=command_show)
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Make script executable**

Run:

```bash
chmod +x scripts/task
```

- [ ] **Step 5: Run task CLI tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_task_cli -v
```

Expected: PASS, with four tests passing.

- [ ] **Step 6: Commit task create/list/show if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add scripts/task tests/test_task_cli.py
git commit -m "feat: add task create list and show commands"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 3: Implement Task Move And Validation

**Files:**
- Modify: `tests/test_task_cli.py`
- Modify: `scripts/task`

- [ ] **Step 1: Add failing tests for move and invalid state**

Append these methods inside `TaskCliTests` in `tests/test_task_cli.py`:

```python
    def test_move_updates_state_directory_and_front_matter(self):
        run_task(self.workspace, "create", "--title", "Move me")
        result = run_task(self.workspace, "move", "task-001", "review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Moved task-001 to review", result.stdout)
        old_path = self.workspace / "tasks" / "backlog" / "task-001.md"
        new_path = self.workspace / "tasks" / "review" / "task-001.md"
        self.assertFalse(old_path.exists())
        self.assertTrue(new_path.exists())
        text = new_path.read_text()
        self.assertIn("status: review", text)
        self.assertIn("title: Move me", text)

    def test_move_rejects_invalid_state(self):
        run_task(self.workspace, "create", "--title", "Invalid move")
        result = run_task(self.workspace, "move", "task-001", "invalid")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid state: invalid", result.stderr)
        self.assertIn("backlog", result.stderr)
        self.assertIn("blocked", result.stderr)

    def test_move_missing_task_returns_clear_error(self):
        result = run_task(self.workspace, "move", "task-404", "done")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Task not found: task-404", result.stderr)
```

- [ ] **Step 2: Run tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_task_cli -v
```

Expected: FAIL because `move` is not implemented.

- [ ] **Step 3: Add `command_move` to `scripts/task`**

Add this function after `command_show`:

```python
def command_move(args):
    root = root_dir()
    ensure_task_dirs(root)
    if args.state not in TASK_STATES:
        print(
            f"Invalid state: {args.state}. Valid states: {', '.join(TASK_STATES)}",
            file=sys.stderr,
        )
        return 1
    current_state, source = find_task(root, args.task_id)
    if source is None:
        searched = ", ".join(f"tasks/{state}" for state in TASK_STATES)
        print(f"Task not found: {args.task_id}. Searched: {searched}", file=sys.stderr)
        return 1
    target = root / "tasks" / args.state / source.name
    if target.exists() and target != source:
        print(f"Target task file already exists: {target}", file=sys.stderr)
        return 1
    data, body = parse_front_matter(source.read_text())
    data["status"] = args.state
    data["updated_at"] = now_iso()
    target.write_text(render_front_matter(data, body))
    if target != source:
        source.unlink()
    print(f"Moved {args.task_id} to {args.state}")
    return 0
```

- [ ] **Step 4: Register `move` in `build_parser`**

Add this parser block before `return parser` in `build_parser`:

```python
    move = sub.add_parser("move")
    move.add_argument("task_id")
    move.add_argument("state")
    move.set_defaults(func=command_move)
```

- [ ] **Step 5: Run task CLI tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_task_cli -v
```

Expected: PASS, with seven tests passing.

- [ ] **Step 6: Commit task move if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add scripts/task tests/test_task_cli.py
git commit -m "feat: add task move command"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 4: Implement Message CLI Send, List, And Read

**Files:**
- Create: `tests/test_msg_cli.py`
- Create: `scripts/msg`

- [ ] **Step 1: Write failing message CLI tests**

Create `tests/test_msg_cli.py` with this content:

```python
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MSG_SCRIPT = ROOT / "scripts" / "msg"


def run_msg(workspace, *args):
    env = os.environ.copy()
    env["MULTI_AGENT_ROOT"] = str(workspace)
    return subprocess.run(
        [sys.executable, str(MSG_SCRIPT), *args],
        cwd=workspace,
        env=env,
        text=True,
        capture_output=True,
    )


def make_workspace():
    workspace = Path(tempfile.mkdtemp(prefix="multi-agent-msg-test-"))
    for agent in ("coordinator", "implementer", "reviewer"):
        for box in ("inbox", "outbox", "archive"):
            (workspace / "mailboxes" / agent / box).mkdir(parents=True)
    for state in ("backlog", "in_progress", "review", "done", "blocked"):
        (workspace / "tasks" / state).mkdir(parents=True)
    (workspace / "tasks" / "backlog" / "task-001.md").write_text(
        "---\nid: task-001\ntitle: Existing task\nstatus: backlog\n---\n\n## Goal\n\nTest task.\n"
    )
    return workspace


class MsgCliTests(unittest.TestCase):
    def setUp(self):
        self.workspace = make_workspace()

    def tearDown(self):
        shutil.rmtree(self.workspace)

    def test_send_writes_recipient_inbox_and_sender_outbox(self):
        result = run_msg(
            self.workspace,
            "send",
            "coordinator",
            "implementer",
            "--task",
            "task-001",
            "--type",
            "assignment",
            "--body",
            "Please implement task-001.",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("msg-001-coordinator-to-implementer", result.stdout)
        inbox = self.workspace / "mailboxes" / "implementer" / "inbox" / "msg-001-coordinator-to-implementer.md"
        outbox = self.workspace / "mailboxes" / "coordinator" / "outbox" / "msg-001-coordinator-to-implementer.md"
        self.assertTrue(inbox.exists())
        self.assertTrue(outbox.exists())
        text = inbox.read_text()
        self.assertIn("from: coordinator", text)
        self.assertIn("to: implementer", text)
        self.assertIn("task_id: task-001", text)
        self.assertIn("type: assignment", text)
        self.assertIn("Please implement task-001.", text)

    def test_list_shows_inbox_messages(self):
        run_msg(self.workspace, "send", "coordinator", "implementer", "--task", "task-001", "--type", "assignment", "--body", "Read me")
        result = run_msg(self.workspace, "list", "implementer")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("msg-001-coordinator-to-implementer", result.stdout)
        self.assertIn("assignment", result.stdout)
        self.assertIn("task-001", result.stdout)

    def test_read_prints_inbox_message(self):
        run_msg(self.workspace, "send", "coordinator", "implementer", "--task", "task-001", "--type", "assignment", "--body", "Read body")
        result = run_msg(self.workspace, "read", "implementer", "msg-001-coordinator-to-implementer")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Read body", result.stdout)
        self.assertIn("id: msg-001-coordinator-to-implementer", result.stdout)

    def test_send_rejects_unknown_agent(self):
        result = run_msg(self.workspace, "send", "coordinator", "unknown", "--task", "task-001", "--type", "assignment", "--body", "No")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown agent: unknown", result.stderr)

    def test_send_rejects_unknown_message_type(self):
        result = run_msg(self.workspace, "send", "coordinator", "implementer", "--task", "task-001", "--type", "invalid", "--body", "No")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid message type: invalid", result.stderr)

    def test_send_rejects_missing_task(self):
        result = run_msg(self.workspace, "send", "coordinator", "implementer", "--task", "task-999", "--type", "assignment", "--body", "No")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Task not found: task-999", result.stderr)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_msg_cli -v
```

Expected: FAIL because `scripts/msg` does not exist or does not implement the commands.

- [ ] **Step 3: Implement `scripts/msg` send/list/read**

Create `scripts/msg` with an executable Python script containing these functions and behavior:

```python
#!/usr/bin/env python3
import argparse
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

AGENTS = ("coordinator", "implementer", "reviewer")
TASK_STATES = ("backlog", "in_progress", "review", "done", "blocked")
MESSAGE_TYPES = (
    "assignment",
    "status",
    "review_request",
    "review_result",
    "question",
    "answer",
    "notice",
)


def root_dir():
    return Path(os.environ.get("MULTI_AGENT_ROOT", Path(__file__).resolve().parents[1]))


def now_iso():
    return datetime.now(timezone.utc).astimezone().replace(microsecond=0).isoformat()


def ensure_mailbox_dirs(root):
    for agent in AGENTS:
        for box in ("inbox", "outbox", "archive"):
            (root / "mailboxes" / agent / box).mkdir(parents=True, exist_ok=True)


def parse_front_matter(text):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    body = text[end + 5:]
    data = {}
    for line in raw.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data, body


def render_front_matter(data, body):
    lines = ["---"]
    for key, value in data.items():
        lines.append(f"{key}: {value}")
    lines.append("---")
    lines.append("")
    return "\n".join(lines) + body.rstrip() + "\n"


def validate_agent(agent):
    if agent not in AGENTS:
        print(f"Unknown agent: {agent}. Valid agents: {', '.join(AGENTS)}", file=sys.stderr)
        return False
    return True


def task_exists(root, task_id):
    for state in TASK_STATES:
        if (root / "tasks" / state / f"{task_id}.md").exists():
            return True
    return False


def all_message_files(root):
    for agent in AGENTS:
        for box in ("inbox", "outbox", "archive"):
            box_dir = root / "mailboxes" / agent / box
            if box_dir.exists():
                for path in sorted(box_dir.glob("msg-*.md")):
                    yield path


def next_message_id(root, sender, recipient):
    highest = 0
    for path in all_message_files(root):
        match = re.match(r"msg-(\d{3})-", path.name)
        if match:
            highest = max(highest, int(match.group(1)))
    return f"msg-{highest + 1:03d}-{sender}-to-{recipient}"


def message_path(root, agent, box, message_id):
    return root / "mailboxes" / agent / box / f"{message_id}.md"


def command_send(args):
    root = root_dir()
    ensure_mailbox_dirs(root)
    if not validate_agent(args.sender) or not validate_agent(args.recipient):
        return 1
    if args.type not in MESSAGE_TYPES:
        print(
            f"Invalid message type: {args.type}. Valid types: {', '.join(MESSAGE_TYPES)}",
            file=sys.stderr,
        )
        return 1
    if args.task and not task_exists(root, args.task):
        searched = ", ".join(f"tasks/{state}" for state in TASK_STATES)
        print(f"Task not found: {args.task}. Searched: {searched}", file=sys.stderr)
        return 1
    message_id = next_message_id(root, args.sender, args.recipient)
    data = {
        "id": message_id,
        "from": args.sender,
        "to": args.recipient,
        "task_id": args.task or "null",
        "type": args.type,
        "created_at": now_iso(),
    }
    text = render_front_matter(data, args.body)
    inbox = message_path(root, args.recipient, "inbox", message_id)
    outbox = message_path(root, args.sender, "outbox", message_id)
    if inbox.exists() or outbox.exists():
        print(f"Message file already exists: {message_id}", file=sys.stderr)
        return 1
    inbox.write_text(text)
    shutil.copyfile(inbox, outbox)
    print(f"Sent {message_id} from {args.sender} to {args.recipient}")
    return 0


def command_list(args):
    root = root_dir()
    ensure_mailbox_dirs(root)
    if not validate_agent(args.agent):
        return 1
    inbox = root / "mailboxes" / args.agent / "inbox"
    files = sorted(inbox.glob("msg-*.md"))
    if not files:
        print(f"No inbox messages for {args.agent}.")
        return 0
    for path in files:
        data, _ = parse_front_matter(path.read_text())
        print(f"{data.get('id', path.stem)} | {data.get('type', 'unknown')} | {data.get('task_id', 'null')} | from {data.get('from', 'unknown')}")
    return 0


def command_read(args):
    root = root_dir()
    ensure_mailbox_dirs(root)
    if not validate_agent(args.agent):
        return 1
    path = message_path(root, args.agent, "inbox", args.message_id)
    if not path.exists():
        available = ", ".join(p.stem for p in sorted((root / "mailboxes" / args.agent / "inbox").glob("msg-*.md")))
        suffix = f" Available inbox messages: {available}" if available else " Inbox is empty."
        print(f"Message not found: {args.message_id}.{suffix}", file=sys.stderr)
        return 1
    print(path.read_text(), end="")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="scripts/msg")
    sub = parser.add_subparsers(dest="command", required=True)
    send = sub.add_parser("send")
    send.add_argument("sender")
    send.add_argument("recipient")
    send.add_argument("--task", default=None)
    send.add_argument("--type", required=True)
    send.add_argument("--body", required=True)
    send.set_defaults(func=command_send)
    list_cmd = sub.add_parser("list")
    list_cmd.add_argument("agent")
    list_cmd.set_defaults(func=command_list)
    read = sub.add_parser("read")
    read.add_argument("agent")
    read.add_argument("message_id")
    read.set_defaults(func=command_read)
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Make script executable**

Run:

```bash
chmod +x scripts/msg
```

- [ ] **Step 5: Run message CLI tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_msg_cli -v
```

Expected: PASS, with six tests passing.

- [ ] **Step 6: Commit message send/list/read if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add scripts/msg tests/test_msg_cli.py
git commit -m "feat: add message send list and read commands"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 5: Implement Message Archive And Missing Message Errors

**Files:**
- Modify: `tests/test_msg_cli.py`
- Modify: `scripts/msg`

- [ ] **Step 1: Add failing archive tests**

Append these methods inside `MsgCliTests` in `tests/test_msg_cli.py`:

```python
    def test_archive_moves_message_from_inbox_to_archive(self):
        run_msg(self.workspace, "send", "coordinator", "implementer", "--task", "task-001", "--type", "assignment", "--body", "Archive me")
        result = run_msg(self.workspace, "archive", "implementer", "msg-001-coordinator-to-implementer")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Archived msg-001-coordinator-to-implementer", result.stdout)
        inbox = self.workspace / "mailboxes" / "implementer" / "inbox" / "msg-001-coordinator-to-implementer.md"
        archive = self.workspace / "mailboxes" / "implementer" / "archive" / "msg-001-coordinator-to-implementer.md"
        self.assertFalse(inbox.exists())
        self.assertTrue(archive.exists())

    def test_archive_missing_message_returns_clear_error(self):
        result = run_msg(self.workspace, "archive", "implementer", "msg-404")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Message not found: msg-404", result.stderr)

    def test_read_missing_message_returns_clear_error(self):
        result = run_msg(self.workspace, "read", "implementer", "msg-404")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Message not found: msg-404", result.stderr)
```

- [ ] **Step 2: Run tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_msg_cli -v
```

Expected: FAIL because `archive` is not implemented.

- [ ] **Step 3: Add `command_archive` to `scripts/msg`**

Add this function after `command_read`:

```python
def command_archive(args):
    root = root_dir()
    ensure_mailbox_dirs(root)
    if not validate_agent(args.agent):
        return 1
    source = message_path(root, args.agent, "inbox", args.message_id)
    target = message_path(root, args.agent, "archive", args.message_id)
    if not source.exists():
        available = []
        for box in ("inbox", "archive", "outbox"):
            box_dir = root / "mailboxes" / args.agent / box
            available.extend(f"{box}/{p.stem}" for p in sorted(box_dir.glob("msg-*.md")))
        suffix = f" Available messages: {', '.join(available)}" if available else " No messages exist for this agent."
        print(f"Message not found: {args.message_id}.{suffix}", file=sys.stderr)
        return 1
    if target.exists():
        print(f"Archive target already exists: {target}", file=sys.stderr)
        return 1
    source.rename(target)
    print(f"Archived {args.message_id} for {args.agent}")
    return 0
```

- [ ] **Step 4: Register `archive` in `build_parser`**

Add this parser block before `return parser` in `build_parser`:

```python
    archive = sub.add_parser("archive")
    archive.add_argument("agent")
    archive.add_argument("message_id")
    archive.set_defaults(func=command_archive)
```

- [ ] **Step 5: Run message CLI tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_msg_cli -v
```

Expected: PASS, with nine tests passing.

- [ ] **Step 6: Commit message archive if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add scripts/msg tests/test_msg_cli.py
git commit -m "feat: add message archive command"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 6: Write Final Agent Documents

**Files:**
- Modify: `agents/coordinator.md`
- Modify: `agents/implementer.md`
- Modify: `agents/reviewer.md`
- Modify: `tests/test_docs_and_layout.py`

- [ ] **Step 1: Add failing content tests for agent docs**

Append this test method inside `LayoutTests` in `tests/test_docs_and_layout.py`:

```python
    def test_agent_docs_include_prompt_manual_and_collaboration_rules(self):
        required_sections = (
            "## Role Prompt",
            "## Responsibilities",
            "## Non-Goals",
            "## Collaboration Rules",
            "## Common Commands",
            "## Other Agents",
            "## Startup Checklist",
        )
        for agent in ("coordinator", "implementer", "reviewer"):
            text = (ROOT / "agents" / f"{agent}.md").read_text()
            for section in required_sections:
                self.assertIn(section, text)
            self.assertIn("scripts/msg", text)
            self.assertIn("scripts/task", text)
```

- [ ] **Step 2: Run docs tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: FAIL because current agent docs only contain initial scaffold content.

- [ ] **Step 3: Replace `agents/coordinator.md`**

Write this content to `agents/coordinator.md`:

```markdown
# Agent: Coordinator

## Role Prompt

You are the Coordinator agent for a local multi-Codex collaboration workspace. Your core responsibility is to clarify work, create or refine task cards, assign tasks to the correct agent, and keep the overall workflow moving.

## Responsibilities

- Create tasks with clear goals and acceptance criteria.
- Move tasks from `backlog` to `in_progress` when assigning work.
- Send assignment and clarification messages through `scripts/msg`.
- Track blocked, review, and done tasks.
- Summarize current project status for the user when requested.

## Non-Goals

- Do not perform implementation work unless the user explicitly asks you to.
- Do not mark work as done without Reviewer approval.
- Do not communicate with other agents outside the mailbox script.

## Collaboration Rules

- All cross-agent communication must use `scripts/msg`.
- All task state changes must use `scripts/task`.
- Before assigning work, inspect the task with `scripts/task show <task_id>`.
- After assigning work, send the assignee an `assignment` message.
- If an agent reports a blocker, clarify the requirement or move the task to `blocked`.

## Common Commands

```bash
scripts/task create --title "Build hello workflow"
scripts/task list
scripts/task show task-001
scripts/task move task-001 in_progress
scripts/msg send coordinator implementer --task task-001 --type assignment --body "Please complete task-001 and request review when finished."
scripts/msg list coordinator
scripts/msg read coordinator msg-001-reviewer-to-coordinator
scripts/msg archive coordinator msg-001-reviewer-to-coordinator
```

## Other Agents

- `Implementer`: completes assigned work and requests review.
- `Reviewer`: validates completed work and either accepts it or sends revision feedback.

## Startup Checklist

- Read this document.
- Run `scripts/task list` to inspect all task states.
- Run `scripts/msg list coordinator` to check incoming updates.
- Read any new messages and inspect linked tasks.
- Assign backlog work or resolve blockers.
- Reply and archive handled messages.
```

- [ ] **Step 4: Replace `agents/implementer.md`**

Write this content to `agents/implementer.md`:

```markdown
# Agent: Implementer

## Role Prompt

You are the Implementer agent for a local multi-Codex collaboration workspace. Your core responsibility is to complete assigned tasks according to the task card and then request review.

## Responsibilities

- Read assignment messages from your inbox.
- Inspect linked task cards before changing files.
- Implement the requested work or produce the requested artifact.
- Move completed tasks to `review`.
- Send `review_request` messages to the Reviewer.
- Report blockers to the Coordinator with a `question` message.

## Non-Goals

- Do not create unrelated tasks.
- Do not mark your own work as `done`.
- Do not ignore acceptance criteria in the task card.
- Do not communicate with other agents outside the mailbox script.

## Collaboration Rules

- All cross-agent communication must use `scripts/msg`.
- All task state changes must use `scripts/task`.
- Start from messages in `mailboxes/implementer/inbox`.
- When work is complete, move the task to `review` and notify Reviewer.
- If blocked, move the task to `blocked` and notify Coordinator.

## Common Commands

```bash
scripts/msg list implementer
scripts/msg read implementer msg-001-coordinator-to-implementer
scripts/task show task-001
scripts/task move task-001 review
scripts/msg send implementer reviewer --task task-001 --type review_request --body "task-001 is ready for review."
scripts/msg archive implementer msg-001-coordinator-to-implementer
```

## Other Agents

- `Coordinator`: creates and assigns tasks, resolves blockers, and tracks project status.
- `Reviewer`: checks completed work against acceptance criteria and returns feedback if needed.

## Startup Checklist

- Read this document.
- Run `scripts/msg list implementer`.
- Read each assignment or feedback message.
- Inspect linked tasks with `scripts/task show <task_id>`.
- Complete the requested work or report a blocker.
- Reply and archive handled messages.
```

- [ ] **Step 5: Replace `agents/reviewer.md`**

Write this content to `agents/reviewer.md`:

```markdown
# Agent: Reviewer

## Role Prompt

You are the Reviewer agent for a local multi-Codex collaboration workspace. Your core responsibility is to validate completed work against task acceptance criteria and provide clear approval or revision feedback.

## Responsibilities

- Read `review_request` messages from your inbox.
- Inspect linked task cards and relevant work outputs.
- Verify acceptance criteria and command outputs when possible.
- Move accepted tasks to `done`.
- Return rejected tasks to `in_progress` or `blocked` with specific feedback.
- Notify the Coordinator when work is accepted.

## Non-Goals

- Do not silently rewrite Implementer work unless the task explicitly asks for reviewer fixes.
- Do not approve work without checking the task card.
- Do not mark blocked work as done.
- Do not communicate with other agents outside the mailbox script.

## Collaboration Rules

- All cross-agent communication must use `scripts/msg`.
- All task state changes must use `scripts/task`.
- Review from task acceptance criteria, not personal preference.
- For approval, move the task to `done` and notify Coordinator.
- For rejection, move the task to `in_progress` and notify Implementer with exact fixes required.

## Common Commands

```bash
scripts/msg list reviewer
scripts/msg read reviewer msg-001-implementer-to-reviewer
scripts/task show task-001
scripts/task move task-001 done
scripts/msg send reviewer coordinator --task task-001 --type review_result --body "task-001 passed review and is done."
scripts/msg send reviewer implementer --task task-001 --type review_result --body "task-001 needs changes: add missing quickstart failure handling."
scripts/msg archive reviewer msg-001-implementer-to-reviewer
```

## Other Agents

- `Coordinator`: creates and assigns tasks, resolves blockers, and tracks project status.
- `Implementer`: completes assigned work and submits it for review.

## Startup Checklist

- Read this document.
- Run `scripts/msg list reviewer`.
- Read each review request.
- Inspect linked tasks with `scripts/task show <task_id>`.
- Verify the result against acceptance criteria.
- Send a review result and archive handled messages.
```

- [ ] **Step 6: Run docs tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: PASS, with three tests passing.

- [ ] **Step 7: Commit agent docs if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add agents tests/test_docs_and_layout.py
git commit -m "docs: add agent role manuals"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 7: Write Protocol And Quickstart Documentation

**Files:**
- Modify: `docs/protocol.md`
- Modify: `docs/quickstart.md`
- Modify: `tests/test_docs_and_layout.py`

- [ ] **Step 1: Add failing documentation content test**

Append this test method inside `LayoutTests` in `tests/test_docs_and_layout.py`:

```python
    def test_protocol_and_quickstart_cover_required_commands(self):
        protocol = (ROOT / "docs" / "protocol.md").read_text()
        quickstart = (ROOT / "docs" / "quickstart.md").read_text()
        for text in (protocol, quickstart):
            self.assertIn("scripts/task create", text)
            self.assertIn("scripts/task move", text)
            self.assertIn("scripts/msg send", text)
            self.assertIn("scripts/msg read", text)
            self.assertIn("Coordinator", text)
            self.assertIn("Implementer", text)
            self.assertIn("Reviewer", text)
        self.assertIn("assignment", protocol)
        self.assertIn("review_request", protocol)
        self.assertIn("review_result", protocol)
```

- [ ] **Step 2: Run docs tests and confirm failure**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: FAIL because protocol and quickstart only contain initial scaffold content.

- [ ] **Step 3: Replace `docs/protocol.md`**

Write a protocol document with these exact sections and command examples:

```markdown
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
```

- [ ] **Step 4: Replace `docs/quickstart.md`**

Write a quickstart document with these exact sections and examples:

```markdown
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
```

- [ ] **Step 5: Run docs tests and confirm pass**

Run:

```bash
python3 -m unittest tests.test_docs_and_layout -v
```

Expected: PASS, with four tests passing.

- [ ] **Step 6: Commit docs if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true`, run:

```bash
git add docs/protocol.md docs/quickstart.md tests/test_docs_and_layout.py
git commit -m "docs: add protocol and quickstart"
```

If output reports `fatal: not a git repository`, skip the commit.

---

### Task 8: End-To-End Verification

**Files:**
- Modify only if tests expose a defect: `scripts/task`, `scripts/msg`, or docs files.

- [ ] **Step 1: Run the full unittest suite**

Run:

```bash
python3 -m unittest discover -s tests -v
```

Expected: PASS. Expected test count after all tasks: twenty or more assertions across `test_task_cli.py`, `test_msg_cli.py`, and `test_docs_and_layout.py`; the exact unittest case count should be at least 20 individual assertions and at least 4 test methods in docs, 7 in task CLI, and 9 in msg CLI.

- [ ] **Step 2: Run manual task flow in a temporary workspace**

Run:

```bash
TMPDIR=$(mktemp -d)
mkdir -p "$TMPDIR"/tasks/{backlog,in_progress,review,done,blocked}
mkdir -p "$TMPDIR"/mailboxes/{coordinator,implementer,reviewer}/{inbox,outbox,archive}
MULTI_AGENT_ROOT="$TMPDIR" scripts/task create --title "Build hello workflow"
MULTI_AGENT_ROOT="$TMPDIR" scripts/task move task-001 in_progress
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg send coordinator implementer --task task-001 --type assignment --body "Please complete task-001 and request review when finished."
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg list implementer
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg read implementer msg-001-coordinator-to-implementer
MULTI_AGENT_ROOT="$TMPDIR" scripts/task move task-001 review
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg send implementer reviewer --task task-001 --type review_request --body "task-001 is ready for review."
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg read reviewer msg-002-implementer-to-reviewer
MULTI_AGENT_ROOT="$TMPDIR" scripts/task move task-001 done
MULTI_AGENT_ROOT="$TMPDIR" scripts/msg send reviewer coordinator --task task-001 --type review_result --body "task-001 passed review and is done."
MULTI_AGENT_ROOT="$TMPDIR" scripts/task list
```

Expected output includes:

```text
Created task-001: Build hello workflow
Moved task-001 to in_progress
Sent msg-001-coordinator-to-implementer from coordinator to implementer
Sent msg-002-implementer-to-reviewer from implementer to reviewer
Moved task-001 to done
Sent msg-003-reviewer-to-coordinator from reviewer to coordinator
done:
  task-001 - Build hello workflow
```

- [ ] **Step 3: Verify scripts are executable**

Run:

```bash
test -x scripts/task && test -x scripts/msg && echo "scripts executable"
```

Expected:

```text
scripts executable
```

- [ ] **Step 4: Verify no placeholder scaffolds remain**

Run:

```bash
rg "Bootstrap content" agents docs/protocol.md docs/quickstart.md scripts tests
```

Expected: no matches and exit code 1 from `rg`.

- [ ] **Step 5: Commit final verification fixes if git is available**

Run:

```bash
git rev-parse --is-inside-work-tree
```

If output is `true` and files changed during verification, run:

```bash
git add agents docs mailboxes scripts tasks tests
git commit -m "test: verify multi-agent workflow"
```

If output reports `fatal: not a git repository`, skip the commit.

---

## Self-Review Notes

- Spec coverage: the plan covers agent documents, mailbox directories, task state directories, `scripts/msg`, `scripts/task`, protocol docs, quickstart docs, and verification.
- Placeholder scan: implementation steps use concrete file paths, concrete command lines, concrete command outputs, and concrete script/doc content; the final verification checks for scaffold markers and replacement markers.
- Type consistency: task ids use `task-001`; message ids use `msg-001-<sender>-to-<recipient>`; states and message types match the approved design.
- Known environment note: current directory may not be a git repository, so every commit step includes an explicit skip path.
