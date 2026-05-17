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


if __name__ == "__main__":
    unittest.main()
