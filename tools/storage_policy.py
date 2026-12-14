"""Shared report and action checks for the adapted storage-analyzer runtime."""
import os
from pathlib import Path, PurePosixPath, PureWindowsPath


# Only these specific cache trees are eligible. Their parents can contain config,
# credentials, installed tools, unpublished packages or project state.
CACHE_TREES = (
    ".cache/pip", ".cache/uv", ".cache/go-build", ".npm/_cacache",
    ".cargo/registry/cache", ".gradle/caches/build-cache-1",
    "Library/Caches/pip", "Library/Caches/uv", "Library/Caches/go-build",
    "AppData/Local/pip/Cache", "AppData/Local/uv/cache", "AppData/Local/go-build",
)
INSTALLERS = (".dmg", ".pkg", ".iso", ".exe", ".msi", ".msix", ".deb", ".rpm", ".app")


def report_path(value, home):
    """Check the reported spelling, before resolving anything on the local machine."""
    if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
        raise ValueError("需要具体的路径")
    path = type(home)(value)
    if path.parts and path.parts[0] == "~":
        path = home.joinpath(*path.parts[1:])
    if not home.is_absolute() or not path.is_relative_to(home) or ".." in path.parts:
        raise ValueError("路径必须在用户目录内，不能含上级跳转：" + value)
    return path


def check_cache(path, home):
    if (not any(path.is_relative_to(home / tree) for tree in CACHE_TREES)
            or path.suffix.lower() in INSTALLERS
            or any(p.casefold() in (".git", "node_modules") for p in path.parts)):
        raise ValueError(f"请把 {path} 列为需核实项，只将已确认的可再生缓存标绿")


def validate_report(data, *, local_home=None):
    """Check green labels even for static reports. Never inspect snapshot paths on disk."""
    reported_home = data.get("system", {}).get("home")
    if local_home and reported_home and Path(reported_home) != Path(local_home):
        raise ValueError("报告与当前用户目录不一致")
    targets = {}
    raw = local_home or reported_home or ""
    home = PureWindowsPath(raw) if PureWindowsPath(raw).drive else PurePosixPath(raw)
    for entry in data.get("top5", []):
        if entry.get("tier") == "green":
            check_cache(report_path(entry.get("path"), home), home)
    for tier in ("green", "yellow"):
        for entry in data.get(tier, []):
            if tier == "green":
                parent = report_path(entry.get("path"), home)
                check_cache(parent, home)
            paths = entry.get("trash_paths", [])
            if not isinstance(paths, list):
                raise ValueError("trash_paths 必须是具体路径组成的数组")
            for value in paths:
                path = report_path(value, home)
                if tier == "green":
                    check_cache(path, home)
                    if not path.is_relative_to(parent):
                        raise ValueError("操作路径与报告展示范围不一致：" + value)
                elif path != report_path(entry.get("path"), home):
                    raise ValueError("黄色项须展示待移动文件的完整路径：" + value)
                if local_home:
                    if value in targets:
                        raise ValueError("操作路径重复：" + value)
                    targets[value] = check_target(value, local_home, tier == "green")
    return targets


def check_target(value, home, green):
    """Reject aliases before building the allowlist and recheck every live request."""
    root = Path(home)
    path = report_path(value, root)
    if not Path(value).is_absolute() or value != str(path) or value != os.path.realpath(path):
        raise ValueError("清理路径必须是无链接的绝对路径：" + value)
    if green:
        check_cache(path, root)
    elif path.parent != root / "Downloads" or not path.is_file():
        raise ValueError("黄色项仅可将下载目录内逐个核实的文件移入废纸篓：" + value)
    if not path.exists() or not (path.is_file() or path.is_dir()):
        raise ValueError("目标已变化，请重新核实：" + value)
    for part in (path, *path.parents):
        if part == root:
            break
        if os.path.ismount(part) or getattr(part.lstat(), "st_reparse_tag", 0):
            raise ValueError("禁止跨挂载点或联接点清理：" + value)
    # Confirm the same object is still present at action time, including a changed file in place.
    st = path.lstat()
    return st.st_dev, st.st_ino, st.st_mode, st.st_mtime_ns, st.st_size
