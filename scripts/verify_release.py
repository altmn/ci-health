#!/usr/bin/env python3
"""Check downloaded CI Health assets against a reviewed checkout and its local build record."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import sys
import zipfile
import zlib

import release


def verify(args: argparse.Namespace) -> str:
    info = json.loads(args.build_info.read_text(encoding="utf-8"))
    if (not isinstance(info, dict) or type(info.get("schema_version")) is not int
            or info["schema_version"] != 1 or info.get("source_dirty") is not False):
        raise ValueError("expected a clean build record with schema version 1")
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", args.reviewed_commit):
        raise ValueError("supply the full reviewed merge commit ID")
    if info.get("source_commit") != args.reviewed_commit or args.tag_commit != args.reviewed_commit:
        raise ValueError("reviewed merge, build and resolved tag commits must match")

    manifest = json.loads(release.regular(release.ROOT, "plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or args.published_tag != f"v{version}":
        raise ValueError("published tag does not match the checkout version")
    filename = f"ci-health-{version}.zip"
    if info.get("version") != version or info.get("archive") != filename:
        raise ValueError("wrong build version or archive name")

    archive = release.regular(args.assets, filename)
    checksum = release.regular(args.assets, archive.with_suffix(".sha256").name)
    for directory in {args.build_info.resolve().parent, release.ROOT / "dist"}:
        for download in (archive, checksum):
            local = directory / download.name
            if local.exists() and download.samefile(local):
                raise ValueError("use separately downloaded assets, not the build outputs")
    data = archive.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != info.get("sha256"):
        raise ValueError("downloaded ZIP differs from the reviewed build")
    if checksum.read_text(encoding="utf-8") != f"{digest}  {filename}\n":
        raise ValueError("downloaded checksum or filename mismatch")

    expected = release.runtime_bytes(release.ROOT, manifest)
    hashes = {name: hashlib.sha256(content).hexdigest() for name, content in expected.items()}
    if info.get("runtime_files") != hashes:
        raise ValueError("build file inventory differs from the reviewed checkout")
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        if package.namelist() != sorted(expected):
            raise ValueError("ZIP members differ from the runtime allowlist")
        for member in package.infolist():
            content = expected[member.filename]
            if (not stat.S_ISREG(member.external_attr >> 16)
                    or member.file_size != len(content) or package.read(member) != content):
                raise ValueError(f"ZIP content mismatch for {member.filename}")
    return f"Verified supplied {args.published_tag} assets at {args.reviewed_commit}, {len(expected)} files, SHA-256 {digest}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed-commit", required=True, help="full reviewed merge commit ID")
    parser.add_argument("--tag-commit", required=True, help="full commit ID resolved from the published tag")
    parser.add_argument("--published-tag", required=True, help="published release tag, including the v prefix")
    parser.add_argument("--assets", type=Path, required=True, help="directory of separately downloaded assets")
    parser.add_argument("--build-info", type=Path, default=release.ROOT / "dist/build-info.json")
    args = parser.parse_args()
    try:
        print(verify(args))
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile, zlib.error, RuntimeError) as exc:
        print(f"verify-release: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
