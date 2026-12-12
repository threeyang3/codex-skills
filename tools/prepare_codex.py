#!/usr/bin/env python3
"""Build one Codex-only profile from a local upstream skill. Never edit the source."""
import argparse
from pathlib import Path
import re
import shutil

PROFILES = Path(__file__).resolve().parent / "profiles"
MANUAL = {"frontend-design", "hv-analysis", "archify-pr"}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected upstream version near {old[:48]!r}")
    return text.replace(old, new, 1)


def restrict_browser(root):
    # Archify 3.3. Keep native renderer, provenance and static checks intact.
    visual = root / "bin/visual-check.mjs"
    text = visual.read_text(encoding="utf-8")
    start = text.index("export function findChrome(")
    end = text.index("\n}\n", start) + 2
    text = text[:start] + (
        "// Codex adaptation: external browser discovery is disabled.\n"
        "export function findChrome() { return null; }"
    ) + text[end:]
    # Stop before even allocating a profile if called with an explicit path.
    start = text.index("  constructor(chromePath,", text.index("export class ChromeVisualBrowser"))
    end = text.index("\n  async attach()", start)
    text = text[:start] + (
        "  constructor() {\n"
        "    throw new Error('External browser disabled. Use deliver, check and the in-app browser.');\n"
        "  }\n"
    ) + text[end:]
    if "spawnImpl(chromePath" in text:
        raise ValueError("Unexpected additional browser launcher")
    visual.write_text(text, encoding="utf-8")

    opener = root / "bin/open-artifact.mjs"
    text = opener.read_text(encoding="utf-8")
    start = text.index("function launchTarget(")
    end = text.index("\n}\n", start) + 2
    text = text[:start] + (
        "// Codex adaptation: return the target without invoking an OS opener.\n"
        "function launchTarget(target) {\n"
        "  return { requested: true, status: 'unsupported', target, method: null };\n}"
    ) + text[end:]
    opener.write_text(text, encoding="utf-8")


def adapt_storage(root):
    scan = root / "scripts/scan.py"
    text = scan.read_text(encoding="utf-8")
    text = replace_once(text, "    started = time.time()", """    if sys.argv[1:] != ["--full"]:
        raise SystemExit("Whole-system scan requires --full. Use scoped disk usage for one directory.")
    started = time.time()""")
    scan.write_text(text, encoding="utf-8")

    server = root / "scripts/server.py"
    text = server.read_text(encoding="utf-8")
    text = replace_once(text, "    server.py <analysis.json>", "    server.py <analysis.json> --interactive")
    text = replace_once(text, "    if len(sys.argv) < 2:", '    if len(sys.argv) != 3 or sys.argv[2] != "--interactive":')
    text = replace_once(text, "import webbrowser\n", "")
    text = replace_once(text, "    webbrowser.open(url)", "    sys.stdout.flush()")
    text = replace_once(text, "            if rp not in allow:", """            # Mutations must target a real child, never a root or an alias.
            if mode != "open" and (not rp.startswith(HOME + os.sep)
                                   or rp != os.path.abspath(os.path.expanduser(p))):
                self._send(403, json.dumps({"ok": False, "error": "Invalid cleanup target"}))
                return
            if rp not in allow:""")
    server.write_text(text, encoding="utf-8")

    report = root / "scripts/build_report.py"
    text = report.read_text(encoding="utf-8")
    text = replace_once(text, """    print(f"打开: open '{out}'")""", "")
    report.write_text(text, encoding="utf-8")
    for file in (report, server):
        text = file.read_text(encoding="utf-8")
        # File names and labels are data, even inside a script tag.
        text = replace_once(text, "ensure_ascii=False)", 'ensure_ascii=False).replace("<", "\\\\u003c")')
        file.write_text(text, encoding="utf-8")


def adapt_report_author(root):
    script = root / "scripts/md_to_pdf.py"
    text = script.read_text(encoding="utf-8").replace(" --break-system-packages", "")
    for key in ("author", "default"):
        text = replace_once(text, f'{key}="数字生命卡兹克"', f'{key}=""')
    text = replace_once(text, "import argparse", "import argparse\nfrom html import escape")
    text = replace_once(text, '<div class="meta">作者: {author}</div>',
                        """{"<div class='meta'>作者: " + escape(author) + "</div>" if author else ""}""")
    script.write_text(text, encoding="utf-8")


def prepare(source, output):
    text = (source / "SKILL.md").read_text(encoding="utf-8")
    front = text.split("---\n", 2)[1]
    name = source.name
    if not re.search(rf"^name: {re.escape(name)}$", front, flags=re.M):
        raise ValueError("Source name must match its skill directory")
    profile = (PROFILES / (name + ".md")).read_text(encoding="utf-8")
    if not profile.startswith(f"---\nname: {name}\n"):
        raise ValueError("Profile name mismatch")
    if source.resolve() in (output.resolve(), *output.resolve().parents):
        raise ValueError("Choose a staging directory outside the upstream skill")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Review nested symlinks before copying")
    if name in MANUAL and (source / "agents/openai.yaml").exists():
        raise ValueError("Merge the existing UI metadata before changing policy")

    # Retain original licensing, attribution, APIs, examples, and scripts locally.
    attribution = re.search(r"^license: .*", front, flags=re.M | re.S)
    if attribution:
        profile = replace_once(profile, "\n---\n", "\n" + attribution[0].rstrip() + "\n---\n")
    target = output / name
    target.mkdir(parents=True, exist_ok=False)
    try:
        shutil.copytree(source, target, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", ".git", "*.pyc"))
        (target / "SKILL.md").write_text(profile, encoding="utf-8")
        if name in MANUAL:
            (target / "agents").mkdir(exist_ok=True)
            (target / "agents/openai.yaml").write_text(
                "policy:\n  allow_implicit_invocation: false\n", encoding="utf-8")
        if name == "archify":
            restrict_browser(target)
        elif name == "storage-analyzer":
            adapt_storage(target)
        elif name == "hv-analysis":
            adapt_report_author(target)
        elif name in {"json-canvas", "obsidian-cli", "obsidian-markdown"}:
            # Keep the upstream format/command tables available for uncommon options.
            ref = target / "references/upstream.md"
            ref.parent.mkdir(exist_ok=True)
            with ref.open("x", encoding="utf-8") as stream:
                table = text.split("---\n", 2)[2]
                if name == "obsidian-markdown":
                    table = table[table.index("## Internal Links"):]
                stream.write(table.replace("](references/", "]("))
            with (target / "SKILL.md").open("a", encoding="utf-8") as stream:
                stream.write("\n需要核对罕用字段或命令时可查[原版速查表](references/upstream.md)，只参考格式及参数。\n")
    except Exception:
        shutil.rmtree(target)
        raise
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Existing upstream skill directory")
    parser.add_argument("output", type=Path, help="Staging parent, must not contain a copy of this skill")
    args = parser.parse_args()
    print(prepare(args.source, args.output))
