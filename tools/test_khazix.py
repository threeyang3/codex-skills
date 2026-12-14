"""Offline checks. No host scans, actual cleanup or browser operations."""
from pathlib import Path
import tempfile
import unittest

if __package__:
    from .prepare_runtime import prepare
    from .storage_policy import validate_report
else:
    from prepare_runtime import prepare
    from storage_policy import validate_report


class KhazixTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()

    def test_reject_unreviewed_sources_and_remove_partial_output(self):
        for name in ("hv-analysis", "storage-analyzer"):
            source = self.home / name
            source.mkdir()
            (source / "SKILL.md").write_text(f"---\nname: {name}\n---\n")
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                prepare(source, self.home / "out")
            self.assertFalse((self.home / "out" / name).exists())

    def test_report_does_not_treat_scanned_developer_roots_as_caches(self):
        for path in ("~", "~/.cache", "~/.cargo", "~/.cargo/bin", "~/.m2", "~/.gradle",
                     "~/.rustup", "~/Library/Developer/CoreSimulator", "~/Downloads/installer.dmg",
                     "~/.cache/pip/../model", "~/.cache/pip/.git", "~/Library/Caches"):
            for section in ("green", "top5"):
                with self.subTest(path=path, section=section), self.assertRaises(ValueError):
                    validate_report({"system": {"home": "/Users/test"},
                                     section: [{"tier": "green", "path": path}]})

    def test_windows_snapshot(self):
        report = {"system": {"home": r"C:\Users\test"}, "green": [{"path": r"~\AppData\Local\pip\Cache"}]}
        validate_report(report)
        for path in (r"~\.gradle", r"~\Downloads\setup.exe", r"~\AppData\Local"):
            report["green"][0]["path"] = path
            with self.assertRaises(ValueError):
                validate_report(report)

    def test_target_must_match_label_and_never_follow_aliases(self):
        cache = self.home / ".cache/pip"
        target = cache / "http-v2"
        target.mkdir(parents=True)
        entry = {"path": str(cache), "trash_paths": [str(target)]}
        report = {"green": [entry]}
        validate_report(report, local_home=str(self.home))
        alias = cache / "alias"
        alias.symlink_to(target, target_is_directory=True)
        for bad in (alias, self.home, self.home / ".cache/uv", self.home / "Downloads", "~/.cache/pip"):
            entry["trash_paths"] = [str(bad)]
            with self.subTest(target=bad), self.assertRaises(ValueError):
                validate_report(report, local_home=str(self.home))

    def test_reviewed_download_is_individual_and_never_green(self):
        package = self.home / "Downloads/setup.dmg"
        package.parent.mkdir()
        package.touch()
        item = {"path": str(package), "trash_paths": [str(package)]}
        validate_report({"yellow": [item]}, local_home=str(self.home))
        with self.assertRaises(ValueError):
            validate_report({"green": [item]}, local_home=str(self.home))
        other = package.with_name("other.dmg")
        other.touch()
        item["trash_paths"] = [str(other)]
        with self.assertRaises(ValueError):
            validate_report({"yellow": [item]}, local_home=str(self.home))
        item["trash_paths"] = [str(package.parent)]
        with self.assertRaises(ValueError):
            validate_report({"yellow": [item]}, local_home=str(self.home))

    def test_snapshot_binds_local_home_and_file_identity(self):
        cache = self.home / ".cache/uv/archive"
        cache.parent.mkdir(parents=True)
        cache.touch()
        item = {"path": str(cache), "trash_paths": [str(cache)]}
        report = {"green": [item], "system": {"home": str(self.home)}}
        before = validate_report(report, local_home=str(self.home))
        cache.write_text("content changed")
        self.assertNotEqual(before, validate_report(report, local_home=str(self.home)))
        report["system"]["home"] = "/someone/else"
        with self.assertRaises(ValueError):
            validate_report(report, local_home=str(self.home))
