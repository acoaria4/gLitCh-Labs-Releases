"""Add the legacy studio's public assets to a generated Pages directory."""

import argparse
import re
import shutil
import stat
from pathlib import Path


def check_path(path):
    """Reject symlinks, dangling links, and Windows junctions along the path."""
    for entry in (path, *path.parents):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Linked path is not supported: {entry}")


def include_legacy(stage, repo_root):
    stage = stage.absolute()
    repo_root = repo_root.absolute()
    for directory in (stage, repo_root):
        check_path(directory)
        if not directory.is_dir():
            raise ValueError(f"Expected a directory: {directory}")

    manifest = Path(__file__).with_name("legacy-assets.txt").absolute()
    check_path(manifest)
    pending = []
    seen = set()
    for name in manifest.read_text(encoding="utf-8").splitlines():
        parts = name.split("/")
        if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", part) for part in parts):
            raise ValueError(f"Invalid public asset path: {name!r}")
        if not (name.startswith("assets/") or (len(parts) == 1 and name.endswith((".css", ".js")))):
            raise ValueError(f"Outside the legacy public assets: {name!r}")
        if name.casefold() in seen:
            raise ValueError(f"Duplicate asset path: {name!r}")
        seen.add(name.casefold())
        source = repo_root.joinpath(*parts)
        target = stage.joinpath(*parts)
        check_path(source)
        check_path(target)
        if target.is_file():
            continue
        if target.exists() or not source.is_file():
            raise ValueError(f"Expected a regular file for {name}")
        pending.append((source, target))

    for source, target in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    print(f"Included {len(pending)} legacy assets. All {len(seen)} legacy URLs are present.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("repo_root", type=Path)
    args = parser.parse_args()
    try:
        include_legacy(args.stage, args.repo_root)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
