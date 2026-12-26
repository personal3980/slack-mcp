"""Offline tests for saving Slack requests into separate project folders."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

with patch.dict(
    os.environ,
    SLACK_USER_ID="U1",
    SLACK_CHANNEL_ID="C1",
    SLACK_BOT_TOKEN="test",
    OPENAI_CHAT_API_KEY="test",
):
    import main


def response(*projects):
    return SimpleNamespace(status="completed", output_parsed=main.Changes(projects=list(projects)))


def project(name, **files):
    return main.Project(name=name, files=[main.File(name=k, content=v) for k, v in files.items()])


class ProjectTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(main, "PROJECT", self.root))
        self.parse = self.enterContext(patch.object(main.ai.responses, "parse", AsyncMock()))
        self.reply = self.enterContext(patch.object(main, "reply", AsyncMock()))

    async def test_two_messages_with_the_same_project_and_filenames(self):
        self.parse.side_effect = [
            response(project("Demo", **{"main.py": "x = 1", "README.md": "First"})),
            response(project("Demo", **{"main.py": "x = 2"})),
        ]
        for ts in ["1", "2"]:
            await main.handle_message({"user": main.USER, "ts": ts, "text": "Create a demo"})
        self.assertEqual((self.root / "demo/main.py").read_text(), "x = 1")
        self.assertEqual((self.root / "demo/README.md").read_text(), "First")
        self.assertEqual((self.root / "demo_2/main.py").read_text(), "x = 2")
        self.reply.assert_awaited_with("2", "Saved project/demo_2/main.py")
        self.assertEqual(json.loads(self.parse.call_args.kwargs["input"])["existing_files"], {})

    async def test_two_projects_in_one_message_and_targeted_edit(self):
        self.parse.return_value = response(
            project("Alpha", **{"main.py": "x = 1"}), project("Beta", **{"main.py": "x = 2"})
        )
        saved = await main.create_files("Create two projects")
        self.assertEqual(saved, ["alpha/main.py", "beta/main.py"])
        self.parse.return_value = response(project("Beta", **{"main.py": "x = 3"}))
        await main.create_files("edit alpha: set x to 3")
        inputs = json.loads(self.parse.call_args.kwargs["input"])
        self.assertEqual(inputs["existing_files"], {"main.py": "x = 1"})
        self.assertEqual((self.root / "alpha/main.py").read_text(), "x = 3")
        self.assertEqual((self.root / "beta/main.py").read_text(), "x = 2")

    async def test_invalid_or_empty_results_leave_no_folders(self):
        self.parse.return_value = response()
        self.assertEqual(await main.create_files("Hello"), [])
        self.parse.return_value = response(project("unsafe", **{"../main.py": "pass"}))
        with self.assertRaises(ValueError):
            await main.create_files("Create a demo")
        self.assertEqual(list(self.root.iterdir()), [])
