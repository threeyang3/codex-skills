"""Check the two Archify module layouts without executing JavaScript."""
from pathlib import Path
import tempfile
import unittest

if __package__:
    from .prepare_runtime import restrict_browser
else:
    from prepare_runtime import restrict_browser


class ArchifyTest(unittest.TestCase):
    def fixture(self, split):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        (root / "bin").mkdir()
        module = root / "bin/visual-check.mjs"
        if split:
            module.write_text("export { findChrome, ChromeVisualBrowser } from './visual-check-browser.mjs';")
            module = root / "bin/visual-check-browser.mjs"
        module.write_text("""import { spawn } from 'node:child_process';
export function findChrome() {
  return discover();
}
export class ChromeVisualBrowser {
  constructor(chromePath, options) { spawnImpl(chromePath, options); }
  async attach() {}
}
""")
        opener = root / "bin/open-artifact.mjs"
        opener.write_text("""import { spawnSync } from 'node:child_process';
function launchTarget(target) {
  spawnSync(target);
}
""")
        return root, module, opener

    def test_discovery_launch_and_open_are_disabled(self):
        for split in (False, True):
            with self.subTest(split=split):
                root, module, opener = self.fixture(split)
                restrict_browser(root)
                self.assertIn("findChrome() { return null; }", module.read_text())
                self.assertIn("throw new Error(", module.read_text())
                self.assertIn("status: 'unsupported'", opener.read_text())
                self.assertNotIn("spawn", module.read_text() + opener.read_text())

    def test_extra_launchers_are_rejected(self):
        for name in ("visual-check.mjs", "visual-check-browser.mjs", "open-artifact.mjs"):
            with self.subTest(name=name):
                root, _, _ = self.fixture(True)
                with (root / "bin" / name).open("a") as source:
                    source.write("\nimport { execFile } from 'node:child_process';\n")
                with self.assertRaises(ValueError):
                    restrict_browser(root)
