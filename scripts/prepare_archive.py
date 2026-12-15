#!/usr/bin/env python3
"""Safely inspect or extract the repository's Git-LFS-hosted ZIP archive."""

from __future__ import annotations

import argparse
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "coolify_clone.zip"
DEFAULT_DESTINATION = ROOT / "workspace" / "coolify_clone"
LFS_POINTER_PREFIX = b"version https://git-lfs.github.com/spec/v1"


class ArchiveError(Exception):
    """Raised when the archive is missing, incomplete, or unsafe."""


def get_archive(path: Path) -> zipfile.ZipFile:
    if not path.is_file():
        raise ArchiveError(f"Archive not found: {path}")

    try:
        with path.open("rb") as source:
            header = source.read(128)
    except OSError as exc:
        raise ArchiveError(f"Cannot read archive {path}: {exc}") from exc

    if header.startswith(LFS_POINTER_PREFIX):
        raise ArchiveError(
            f"{path} is a Git LFS pointer, not the ZIP data. Install Git LFS, then run `git lfs pull`."
        )

    try:
        archive = zipfile.ZipFile(path)
        bad_member = archive.testzip()
        if bad_member is not None:
            archive.close()
            raise ArchiveError(f"ZIP integrity check failed for member: {bad_member}")
        _validate_members(archive)
        return archive
    except (OSError, zipfile.BadZipFile) as exc:
        raise ArchiveError(f"Not a readable ZIP archive: {path} ({exc})") from exc


def _validate_members(archive: zipfile.ZipFile) -> None:
    for info in archive.infolist():
        # ZIP paths are POSIX-style, but also reject backslashes so an archive
        # created on Windows cannot smuggle a traversal path onto Windows.
        name = info.filename.replace("\\", "/")
        member = PurePosixPath(name)
        mode = info.external_attr >> 16

        if not name or name.startswith("/") or member.is_absolute():
            raise ArchiveError(f"Unsafe absolute or empty archive path: {info.filename!r}")
        if any(part in ("..", "") for part in member.parts):
            raise ArchiveError(f"Unsafe traversal path in archive: {info.filename!r}")
        if len(member.parts) > 1 and ":" in member.parts[0]:
            raise ArchiveError(f"Unsafe drive-qualified archive path: {info.filename!r}")
        if stat.S_ISLNK(mode):
            raise ArchiveError(f"Symbolic links are not allowed in the archive: {info.filename!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE, help="ZIP archive (default: coolify_clone.zip)")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list", action="store_true", help="validate the ZIP and list its members")
    action.add_argument("--extract", action="store_true", help="validate and safely extract the ZIP")
    parser.add_argument("--extract-to", type=Path, default=DEFAULT_DESTINATION, help="new extraction directory (default: workspace/coolify_clone)")
    args = parser.parse_args()

    try:
        with get_archive(args.archive) as archive:
            if args.list:
                for info in archive.infolist():
                    kind = "directory" if info.is_dir() else "file"
                    print(f"{kind:9} {info.file_size:>12,}  {info.filename}")
                return 0

            destination = args.extract_to.expanduser().resolve()
            if destination.exists():
                raise ArchiveError(
                    f"Destination already exists: {destination}. Choose a new path; extraction never overwrites files."
                )
            destination.parent.mkdir(parents=True, exist_ok=True)
            archive.extractall(destination)
            print(f"Extracted {len(archive.infolist())} archive entries to {destination}")
            return 0
    except (ArchiveError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
