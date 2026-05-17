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


if __name__ == "__main__":
    unittest.main()
