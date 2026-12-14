"""只读核对当前仓库、CC Switch 4.0.52 的技能登记和 Codex 软链接。"""

import argparse
import hashlib
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OWNER, REPO, BRANCH = "threeyang3", "codex-skills", "main"
HOME = Path.home()
CC = HOME / ".cc-switch"


def skill_files(folder):
    for entry in folder.iterdir():
        if entry.name.startswith("."):
            continue
        if entry.is_symlink():
            raise ValueError(f"技能内部含软链接 {entry.name}，跳过读取")
        if entry.is_dir():
            if entry.name != "__pycache__":
                yield from skill_files(entry)
        elif not entry.name.endswith(".pyc"):
            if not entry.is_file():
                raise ValueError(f"非常规文件 {entry.name}")
            yield entry


def content_hash(folder):
    # 与 CC Switch services/skill/update.rs 一致，按路径分量排序。
    digest = hashlib.sha256()
    for path in sorted(skill_files(folder), key=lambda p: p.parts):
        relative = path.relative_to(folder).as_posix().replace("\\", "/")
        digest.update(relative.encode("utf-8") + b"\0")
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        digest.update(b"\0")
    return digest.hexdigest()


def check_skill(db, source):
    name = source.name
    expected = content_hash(source)
    rows = db.execute(
        """SELECT id, COALESCE(repo_host, 'github.com'), repo_owner, repo_name,
                  repo_branch, directory, enabled_codex, content_hash
           FROM skills WHERE directory = ? COLLATE NOCASE""", (name,)
    ).fetchall()
    if len(rows) != 1:
        yield f"登记 {len(rows)} 条"
    else:
        row = rows[0]
        key = f"{OWNER}/{REPO}:{name}"
        if row[:6] != (key, "github.com", OWNER, REPO, BRANCH, name):
            yield "登记来源或路径不符"
        if row[6] != 1:
            yield "未启用 Codex"
        if row[7] != expected:
            yield "登记哈希与仓库不同"

    installed = CC / "skills" / name
    if installed.is_symlink() or not installed.is_dir():
        yield "缺少 CC Switch 实体目录"
    elif content_hash(installed) != expected:
        yield "CC Switch 文件与仓库不同"

    link = HOME / ".codex" / "skills" / name
    if not (link.is_symlink() and link.is_dir() and installed.is_dir()
            and link.samefile(installed)):
        yield "Codex 软链接缺失或指向错误"
    duplicate = HOME / ".agents" / "skills" / name
    if duplicate.is_symlink() or duplicate.exists():
        yield "~/.agents/skills 同名冲突"


def main(argv=None):
    parser = argparse.ArgumentParser(description="只读核对仓库、CC Switch 与 Codex 的技能安装。默认检查全库。")
    parser.add_argument("names", nargs="*", help="只核对指定技能，按目录名列出，可指定多项")
    parser.add_argument("--installed", action="store_true", help="只检查已登记或有安装痕迹的技能")
    args = parser.parse_args(argv)
    if args.installed and args.names:
        parser.error("--installed 和指定技能名不能同时使用")
    sources = {
        p.name: p for p in ROOT.iterdir() if not p.name.startswith(".")
        and not p.is_symlink() and (p / "SKILL.md").is_file()
    }
    if not sources:
        sys.exit("仓库根目录下未找到技能")
    unknown = set(args.names) - sources.keys()
    if unknown:
        parser.error("仓库中没有这些技能 " + "、".join(sorted(unknown)))
    failures = 0
    uri = (CC / "cc-switch.db").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute(
            "SELECT directory, repo_owner, repo_name, COALESCE(repo_host, 'github.com'), "
            "repo_branch FROM skills"
        ).fetchall()
        registered = {row[0].casefold() for row in rows if row[0]}
        managed = {row[0] for row in rows if row[0] and row[1:] == (OWNER, REPO, "github.com", BRANCH)}
        selected = set(args.names or sources)
        retired = set() if args.names else managed - sources.keys()
        for name in sorted(retired):
            print(f"{name}  此仓库当前版本已无该目录，请核对旧安装")
        failures += len(retired)
        skipped = 0
        for name in sorted(selected):
            source = sources[name]
            paths = (CC / "skills" / name, HOME / ".codex/skills" / name, HOME / ".agents/skills" / name)
            if name.casefold() not in registered and not any(p.exists() or p.is_symlink() for p in paths):
                if args.installed:
                    skipped += 1
                    continue
                failures += 1
                print(f"{name}  未安装")
                continue
            try:
                issues = list(check_skill(db, source))
            except (OSError, ValueError) as error:
                issues = [str(error)]
            if issues:
                failures += 1
                print(f"{source.name}  {'，'.join(issues)}")
    print(f"已核对 {len(selected) - skipped + len(retired)} 项，{failures} 项异常"
          + (f"，跳过 {skipped} 项未安装" if skipped else ""))
    return int(bool(failures))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, sqlite3.Error) as exc:
        sys.exit(f"无法完成核对，{exc}")
