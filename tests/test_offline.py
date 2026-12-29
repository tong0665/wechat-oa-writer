"""Exercise installation and local review with no WeChat configuration."""

import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


class OfflineTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "测试 环境"
        self.skill = self.home / "skills" / "gongzhonghao-paiban"
        self.run_cli(ROOT / "install.py")

    def run_cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, *args], capture_output=True, encoding="utf-8",
            cwd=self.home.parent, env={"CODEX_HOME": str(self.home), "PYTHONUTF8": "1"},
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def test_install_keeps_local_changes(self):
        files = {str(p.relative_to(self.skill)) for p in self.skill.rglob("*") if p.is_file()}
        self.assertEqual(files, {"SKILL.md", "agents/openai.yaml", "references/delivery.md",
                                 "scripts/wechat_draft.py"})
        for name in files:
            self.assertEqual((self.skill / name).read_bytes(), (ROOT / name).read_bytes())
        marker = self.skill / "SKILL.md"
        marker.write_text("local edits", encoding="utf-8")
        self.run_cli(ROOT / "install.py", success=False)
        self.assertEqual(marker.read_text(encoding="utf-8"), "local edits")

    def test_review_tracks_edits(self):
        folder = self.home / "一篇文章"
        folder.mkdir()
        (folder / "cover.png").write_bytes(PNG)
        metadata = {"title": "一次骑行", "digest": "沿河出发", "cover": "cover.png",
                    "content_html": "article.html"}
        (folder / "article.json").write_text(json.dumps(metadata), encoding="utf-8")
        body = folder / "article.html"
        body.write_text('<p>出发</p><img src="cover.png">', encoding="utf-8")
        command = (self.skill / "scripts/wechat_draft.py", "stage", "--article-dir", folder)

        def stage():
            self.run_cli(*command)
            return json.loads((folder / "review.json").read_text(encoding="utf-8"))

        first = stage()
        self.assertEqual(first["status"], "awaiting_approval")
        self.assertEqual(first["image_count"], 1)
        self.assertEqual(stage()["review_sha256"], first["review_sha256"])
        body.write_text("<p>出发前先检查车灯。</p>", encoding="utf-8")
        self.assertNotEqual(stage()["review_sha256"], first["review_sha256"])
        body.write_text('<img src="missing.png">', encoding="utf-8")
        self.assertIn("missing.png", self.run_cli(*command, success=False).stderr)
        self.assertFalse((folder / "approval.json").exists())
        self.assertFalse((folder / "draft_result.json").exists())
