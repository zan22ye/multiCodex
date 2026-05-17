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


if __name__ == "__main__":
    unittest.main()
