#!/usr/bin/env python3
"""Build MangaTag MOBI sidecars from verified reader pages and chapter starts."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path, PurePosixPath

MAX_SIDECAR_BYTES = 1024 * 1024


def read_object(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object in {path}")
    return data


def objects(data: dict, key: str, where: str) -> list[dict]:
    values = data.get(key)
    if not isinstance(values, list) or not values or not all(isinstance(item, dict) for item in values):
        raise ValueError(f"{where}: {key} must be a non-empty array of objects")
    return values


def volumes(path: Path) -> dict[str, dict]:
    result = {}
    for volume in objects(read_object(path), "volumes", str(path)):
        remote = volume.get("remote_path")
        if (
            not isinstance(remote, str)
            or not remote.startswith("/")
            or any(part in {"", ".", ".."} for part in remote[1:].split("/"))
            or "\\" in remote
            or "\0" in remote
            or PurePosixPath(remote).suffix.lower() != ".mobi"
        ):
            raise ValueError(f"{path}: invalid MOBI remote_path: {remote!r}")
        if remote in result:
            raise ValueError(f"{path}: duplicate remote_path: {remote}")
        result[remote] = volume
    return result


def build_chapters(native: dict, reviewed: dict, remote: str) -> list[dict]:
    anchors = {}
    for anchor in objects(native, "anchors", remote):
        page = anchor.get("page")
        if type(page) is not int or page < 1 or page in anchors:
            raise ValueError(f"{remote}: invalid or duplicate native page {page!r}")
        anchors[page] = anchor

    result = []
    previous_chapter, previous_page = 0, 0
    for entry in objects(reviewed, "verified_entries", remote):
        chapter, page, title = (entry.get(key) for key in ("chapter", "page", "title"))
        if type(chapter) is not int or chapter <= previous_chapter:
            raise ValueError(f"{remote}: chapters must have unique, ascending positive numbers")
        if type(page) is not int or page < max(1, previous_page):
            raise ValueError(f"{remote}: invalid or out-of-order start page for chapter {chapter}")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{remote}: missing title for chapter {chapter}")
        anchor = anchors.get(page, {})
        page_id = entry.get("pageId")
        if (
            not isinstance(page_id, str)
            or page_id != anchor.get("page_id")
            or not page_id.endswith(f"/mobi/{page - 1}")
        ):
            raise ValueError(f"{remote}: chapter {chapter} does not match the verified native page ID")
        record, filepos = anchor.get("record_number"), anchor.get("html_filepos")
        if type(record) is not int or record < 0 or type(filepos) is not int or filepos < 0:
            raise ValueError(f"{remote}: native page {page} has an invalid MOBI record or file position")
        result.append({
            "title": title.strip(),
            "id": f"mobi-chapter-{chapter:03d}",
            "number": "",
            "parent_id": None,
            "start": {
                "index": page - 1,
                "resource": f"mobi-record-{record}",
                "fragment": f"filepos{filepos}",
                "destination": [],
            },
            "end": None,
            "source": "manjian-reviewed",
            "edited": True,
            "confidence": None,
        })
        previous_chapter, previous_page = chapter, page
    return result


def build(args) -> list[tuple[Path, bytes, int]]:
    if not args.source_dir.is_dir() or not args.output_dir.is_dir():
        raise ValueError("Source and output directories must exist")
    if args.source_dir.resolve() == args.output_dir.resolve() or any(args.output_dir.iterdir()):
        raise ValueError("Output directory must be separate and empty")
    native = volumes(args.native)
    reviewed = volumes(args.reviewed)
    filenames, result = set(), []
    for remote, chapter_volume in reviewed.items():
        original = native.get(remote)
        if original is None:
            raise ValueError(f"{remote}: missing native volume")
        digest = original.get("unchanged_sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError(f"{remote}: missing verified SHA-256")
        if chapter_volume.get("source_fingerprint") != f"mobi-sha256:{digest}":
            raise ValueError(f"{remote}: reviewed volume fingerprint mismatch")
        name = PurePosixPath(remote).name + ".mangatag.json"
        file_key = unicodedata.normalize("NFC", name).casefold()
        if file_key in filenames:
            raise ValueError(f"Duplicate sidecar basename: {name}")
        filenames.add(file_key)
        source = args.source_dir / name
        if source.stat().st_size > MAX_SIDECAR_BYTES:
            raise ValueError(f"{source}: sidecar exceeds reader size limit")
        existing = read_object(source)
        if type(existing.get("version")) is not int or existing["version"] != 1:
            raise ValueError(f"{source}: expected a version 1 sidecar")
        if existing.get("format") != "mobi" or existing.get("sha256") != digest:
            raise ValueError(f"{source}: format or SHA-256 mismatch")
        if existing.get("chapters", []) != []:
            raise ValueError(f"{source}: existing chapters need a deliberate merge")
        chapters = build_chapters(original, chapter_volume, remote)
        payload = (json.dumps({**existing, "chapters": chapters}, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if len(payload) > MAX_SIDECAR_BYTES:
            raise ValueError(f"{name}: result exceeds reader size limit")
        result.append((args.output_dir / name, payload, len(chapters)))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", required=True, type=Path, help="Verified native pages JSON")
    parser.add_argument("--reviewed", required=True, type=Path, help="Verified chapter starts JSON")
    parser.add_argument("--source-dir", required=True, type=Path, help="Directory with existing MOBI sidecars")
    parser.add_argument("--output-dir", required=True, type=Path, help="Separate, empty output directory")
    parser.add_argument("--apply", action="store_true", help="Write new files after validation")
    args = parser.parse_args()
    try:
        plan = build(args)
        for path, payload, count in plan:
            if args.apply:
                with path.open("xb") as stream:
                    stream.write(payload)
            print(f"{path.name}: {count} chapters, {len(payload)} bytes")
        status = "Wrote" if args.apply else "Previewed"
        print(f"{status} {len(plan)} sidecars and {sum(item[2] for item in plan)} chapters.")
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
