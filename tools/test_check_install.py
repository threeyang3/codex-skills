"""Exercise the read-only checker against isolated launchers and a miniature catalog."""
import io
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import check_install as checker
else:
    import check_install as checker


class CheckInstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        root, cc = home / "source", home / "cc"
        self.link = home / ".codex/skills/one"
        self.target = cc / "skills/one"
        self.db = cc / "cc-switch.db"
        cfg = patch.multiple(checker, HOME=home, ROOT=root, CC=cc)
        cfg.start()
        self.addCleanup(cfg.stop)
        self.link.parent.mkdir(parents=True)
        for folder in (root / "one", root / "two", self.target):
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text("original")
        self.link.symlink_to(self.target, target_is_directory=True)
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("CREATE TABLE skills (id,repo_host,repo_owner,repo_name,"
                       "repo_branch,directory,enabled_codex,content_hash)")
            db.execute("INSERT INTO skills VALUES (?,?,?,?,?,?,?,?)", (
                f"{checker.OWNER}/{checker.REPO}:one", None, checker.OWNER,
                checker.REPO, checker.BRANCH, "one", 1, checker.content_hash(self.target)))
            db.commit()

    def check(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            status = checker.main(list(args))
        return status, out.getvalue()

    def test_partial_install(self):
        self.assertEqual(self.check("one", "one")[0], 0)
        self.assertEqual(self.check("--installed")[0], 0)
        for args in ((), ("two",), ("one", "two")):
            status, result = self.check(*args)
            self.assertEqual(status, 1)
            self.assertIn("two  未安装", result)

    def test_missing_link_and_file_drift(self):
        self.link.unlink()
        (self.target / "SKILL.md").write_text("changed")
        status, result = self.check("--installed")
        self.assertEqual(status, 1)
        self.assertIn("软链接", result)
        self.assertIn("文件与仓库不同", result)

    def test_dangling_link_is_not_skipped(self):
        (self.link.parent / "two").symlink_to(self.target.parent / "missing", target_is_directory=True)
        self.assertEqual(self.check("--installed")[0], 1)

    def test_retired_only_affects_broad_checks(self):
        with closing(sqlite3.connect(self.db)) as db:
            for name, enabled in (("old", 1), ("disabled", 0)):
                db.execute("INSERT INTO skills VALUES (?,?,?,?,?,?,?,?)", (
                    f"{checker.OWNER}/{checker.REPO}:{name}", None, checker.OWNER,
                    checker.REPO, checker.BRANCH, name, enabled, "legacy"))
            db.commit()
        for args in (("--installed",), ()):
            status, result = self.check(*args)
            self.assertEqual(status, 1)
            self.assertIn("old  此仓库", result)
            self.assertIn("disabled  此仓库", result)
        self.assertEqual(self.check("one")[0], 0)

    def test_invalid_scope(self):
        for args in (("../one",), ("--installed", "one")):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                self.check(*args)
            self.assertEqual(cm.exception.code, 2)
