#!/usr/bin/env python3
"""Prepare optional local tools from a pristine upstream skill for use outside skill directories."""
import argparse
from pathlib import Path
import re
import shutil



def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected upstream version near {old[:48]!r}")
    return text.replace(old, new, 1)


def restrict_browser(root):
    # 3.3.4 implements the browser inline. 3.3.5 re-exports it from a new module.
    entry = root / "bin/visual-check.mjs"
    visual = root / "bin/visual-check-browser.mjs"
    if visual.is_file():
        facade = entry.read_text(encoding="utf-8")
        if "from './visual-check-browser.mjs'" not in facade or "child_process" in facade:
            raise ValueError("Unexpected Archify browser entry point")
    else:
        visual = entry
    text = visual.read_text(encoding="utf-8")
    text = replace_once(text, "import { spawn } from 'node:child_process';\n", "")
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
    if "child_process" in text or re.search(r"\bspawn(?:Impl|Sync)?\b", text):
        raise ValueError("Unexpected additional browser launcher")
    visual.write_text(text, encoding="utf-8")

    opener = root / "bin/open-artifact.mjs"
    text = opener.read_text(encoding="utf-8")
    text = replace_once(text, "import { spawnSync } from 'node:child_process';\n", "")
    start = text.index("function launchTarget(")
    end = text.index("\n}\n", start) + 2
    text = text[:start] + (
        "// Codex adaptation: return the target without invoking an OS opener.\n"
        "function launchTarget(target) {\n"
        "  return { requested: true, status: 'unsupported', target, method: null };\n}"
    ) + text[end:]
    if "child_process" in text or re.search(r"\bspawn(?:Sync)?\s*\(", text):
        raise ValueError("Unexpected additional artifact opener")
    opener.write_text(text, encoding="utf-8")


def checked_khazix_source(root):
    """Pin the reviewed inputs, including the report UI and the renamed UPSTREAM.md."""
    import hashlib

    current = "d7d6b2b20e6372e9be012d57897b7113d49b4f96"
    versions = {
        ("storage-analyzer", "eb520bdf876008ee396c38ab742f0745c4808157af649b54c0518663ae53ef1f"): current,
        ("hv-analysis", "8009d3b16df0108dc57ce3a189c8607e3ee13ce1176f4c369c49936935da3eac"): current,
        ("hv-analysis", "575e27826cef4417f8b4e1627f0d4ca44abdb1e238dd773e397fb34bf15991c2"):
            "322346ded8129436b3f64707789a73e732ae24d9",
    }
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        if path.is_file():
            name = path.relative_to(root).as_posix().encode()
            digest.update(name + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    revision = versions.get((root.name, digest.hexdigest()))
    if not revision:
        raise ValueError(f"Unreviewed {root.name} sources: {digest.hexdigest()}")
    local = Path(__file__).resolve().parent.parent / root.name
    shutil.copyfile(local / "LICENSE", root / "LICENSE")
    (root / "SOURCE.txt").write_text(
        f"https://github.com/KKKKhazix/khazix-skills/tree/{revision}/{root.name}\n"
        "UPSTREAM.md is archived for attribution. Follow the installed Codex skill.\n",
        encoding="utf-8",
    )
    return revision


def adapt_storage(root):
    checked_khazix_source(root)
    tools = Path(__file__).resolve().parent
    shutil.copyfile(tools / "storage_policy.py", root / "scripts/storage_policy.py")
    for ref in ("macos.md", "windows.md", "linux.md"):
        shutil.copyfile(tools.parent / root.name / "references" / ref, root / "references" / ref)

    def section(text, start, stop, replacement=""):
        first = text.index(start)
        return text[:first] + replacement + text[text.index(stop, first + len(start)):]

    scan = root / "scripts/scan.py"
    text = scan.read_text(encoding="utf-8")
    text = replace_once(text, "def main():", '''def main():
    if sys.argv[1:] != ["--full"]:
        raise SystemExit("Whole-system scan requires --full. Use scoped disk usage for one directory.")''')
    # Keep full scans on the selected volumes, even when home has network mounts.
    text = replace_once(text, "same_volume=False", "same_volume=True")
    text = replace_once(text, '["du", "-sk", path]', '["du", "-skx", path]')
    text = section(text, "Linux passes False:", '\n    """', "Codex uses this on Linux too.")
    text = replace_once(text, "not os.path.isdir(path) or os.path.islink(path)", "not os.path.isdir(path)")
    text = text.replace("not os.path.isdir(path)", "not scan_directory(path)")
    text = replace_once(text, "def du_children(", '''def scan_directory(path):
    if not os.path.isdir(path):
        return False
    if os.path.realpath(path) != os.path.abspath(path) or is_link(os.lstat(path)):
        SCAN_ERRORS.add(f"已跳过链接：{path}")
        return False
    return True


def du_children(''')
    scan.write_text(text, encoding="utf-8")

    report = root / "scripts/build_report.py"
    text = report.read_text(encoding="utf-8")
    text = replace_once(text, "import json", "import json\nfrom storage_policy import validate_report")
    text = replace_once(text, "data = json.load(f)", "data = json.load(f)\n    validate_report(data)")
    text = replace_once(text, """    print(f"打开: open '{out}'")""", "")
    text = replace_once(text, '.replace("__REPORT_DATA__", blob).replace("__DELETE_CONFIG__", "null")',
                        '.replace("__DELETE_CONFIG__", "null").replace("__REPORT_DATA__", blob)')
    report.write_text(text, encoding="utf-8")

    server = root / "scripts/server.py"
    text = server.read_text(encoding="utf-8")
    text = replace_once(text, "    server.py <analysis.json>", "    server.py <analysis.json> --interactive")
    text = replace_once(text, "    if len(sys.argv) < 2:", '    if len(sys.argv) != 3 or sys.argv[2] != "--interactive":')
    text = replace_once(text, "import webbrowser", "from storage_policy import check_target, validate_report")
    text = replace_once(text, "    webbrowser.open(url)\n", "")
    text = replace_once(text, '.replace("__REPORT_DATA__", blob).replace("__DELETE_CONFIG__", cfg)',
                        '.replace("__DELETE_CONFIG__", cfg).replace("__REPORT_DATA__", blob)')
    text = section(text, " Opening\n", "- Bound", "\n")
    text = section(text, "- Two modes:", '"""\nimport json', '''- Only explicitly listed cache targets or individual Downloads files are eligible.
  Downloads files may only be sent to Trash. No external application is opened.
''')
    text = text.replace(", OPEN_ALLOW", "").replace("OPEN_ALLOW = set()", "TARGETS = {}")
    text = section(text, "    # 三套白名单", "def clear_contents", '''    global TARGETS
    TARGETS = validate_report(data, local_home=HOME)
    rm_allow, trash_allow = set(), set()
    CLEAR_CONTENTS.clear()
    for tier in ("green", "yellow"):
        for item in data.get(tier, []):
            for path in item.get("trash_paths", []):
                if tier == "green":
                    rm_allow.add(path)
                trash_allow.add(path)
                if item.get("clear_contents") is True:
                    CLEAR_CONTENTS.add(path)
    return data, tpl, rm_allow, trash_allow


''')
    # No Finder automation, permission escalation, or cross-device copy fallback.
    text = section(text, "    # osascript Finder", "def _trash_windows", '''    trash = os.path.join(HOME, ".Trash")
    if is_link(trash) or not os.path.isdir(trash):
        raise OSError("废纸篓不可用")
    os.rename(path, os.path.join(trash, os.path.basename(path) + "." + secrets.token_hex(8)))


''')
    text = replace_once(text, " | FOF_SILENT", " | FOF_SILENT | 0x0400  # FOF_NOERRORUI")
    text = section(text, "    raw = os.path.abspath", "        # A git checkout", '''    rp = expand(path)
    if mode not in ("trash", "rm") or rp not in allow:
        raise ValueError("路径不在白名单：" + path)
    if check_target(path, HOME, mode == "rm" or rp in RM_ALLOW) != TARGETS.get(path):
        raise ValueError("目标已变化，请重新核实：" + path)
    if os.path.exists(rp):
''')
    text = replace_once(text, 'parent.name == ".git"', 'parent.name.casefold() == ".git"')
    text = replace_once(text, 'if ".git" in dirs or ".git" in files:',
                        'if any(name.casefold() in (".git", "node_modules") for name in dirs + files):')
    text = replace_once(text, '                dirs[:] = [d for d in dirs if not is_link(os.path.join(base, d))]',
                        '''                for name in dirs + files:
                    child = os.path.join(base, name)
                    if is_link(child) or os.path.ismount(child):
                        raise ValueError("目录包含链接或挂载点：" + child)''')
    text = section(text, "    def readonly_retry", "class Handler", '''    if os.path.isdir(path) and not is_link(path):
        shutil.rmtree(path)
    else:
        os.remove(path)


''')
    text = replace_once(text, ', "open": OPEN_ALLOW', "")
    text = section(text, '                if mode == "open":', '                elif mode == "trash":',
                   '''                if check_target(p, HOME, rp in RM_ALLOW) != TARGETS.get(p):
                    raise ValueError("目标已变化，请重新核实")
''')
    text = replace_once(text, "橙灯可移废纸篓/打开文件夹", "橙灯可移废纸篓")
    text = replace_once(text, '        allow = {"rm":', '''        if not isinstance(mode, str):
            self._send(400, json.dumps({"ok": False, "error": "未知操作"}))
            return
        allow = {"rm":''')
    server.write_text(text, encoding="utf-8")

    # The local report confirms individual items. No blanket action or desktop opener.
    template = root / "assets/report_template.html"
    text = template.read_text(encoding="utf-8").replace("可自动清理", "可再生缓存").replace("可自动清", "可再生缓存")
    text = section(text, ", greenBatchActions(items)", "function delBlock", ");\n}\n\n")
    text = section(text, "function doOpen", "function renderYellow")
    text = section(text, "// 橙灯操作", "function renderRed", '''function yellowActions(it){
  if(!DELETE || !it.trash_paths?.length) return '';
  const paths = btoa(unescape(encodeURIComponent(JSON.stringify(it.trash_paths))));
  return `<div class="field del-actions" data-paths="${paths}">
    <button class="del-btn trash" onclick="doDelete(this,'trash')">移到废纸篓</button>
    <span class="del-status"></span></div>`;
}

''')
    text = replace_once(text, " + redActions(it)", "")
    text = section(text, "// 红灯操作", "function card(")
    text = replace_once(text, "可再生缓存（纯缓存/临时文件，可再生）", "可再生缓存（操作前请确认）")
    text = replace_once(text, "无需关闭任何进程", "先确认缓存未在使用")
    text = replace_once(text, "绿灯都是可再生缓存，删了会自动重建。", "请核实范围与重新下载成本。")
    text = text.replace("回收站可恢复，清空后释放空间", "请核对回收站状态").replace("回收站可恢复", "请先核实")
    text = replace_once(text, "可逆，删错能从${FM}废纸篓捞回，但要清空废纸篓才真正释放空间。", "能否恢复受系统设置限制。")
    template.write_text(text, encoding="utf-8")


def adapt_report_author(root):
    revision = checked_khazix_source(root)
    if revision == "d7d6b2b20e6372e9be012d57897b7113d49b4f96":
        # Native HTML support, opt-in escaped attribution and isolated dependencies.
        return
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
    adapters = {"archify": restrict_browser, "storage-analyzer": adapt_storage,
                "hv-analysis": adapt_report_author}
    if name not in adapters:
        raise ValueError(f"Supported tools: {', '.join(sorted(adapters))}")
    if source.resolve() in (output.resolve(), *output.resolve().parents):
        raise ValueError("Choose a staging directory outside the upstream skill")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Review nested symlinks before copying")

    target = output / name
    target.mkdir(parents=True, exist_ok=False)
    try:
        # Keep the upstream attribution and licenses. These files are not a skill.
        shutil.copytree(source, target, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", ".git", "*.pyc"))
        (target / "SKILL.md").rename(target / "UPSTREAM.md")
        adapters[name](target)
    except Exception:
        shutil.rmtree(target)
        raise
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Existing upstream skill directory")
    parser.add_argument("output", type=Path, help="Staging parent, must not contain a copy of this tool")
    args = parser.parse_args()
    print(prepare(args.source, args.output))
