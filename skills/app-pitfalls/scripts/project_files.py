"""Local checkup files. Refuse redirected output and invented evidence locations."""
from __future__ import annotations

import os
import re
import stat
import tempfile
from pathlib import Path

STORE = Path(".app-pitfalls") / "checkups"


def folder_for(project: Path, *, create: bool = False) -> Path:
    if not project.is_dir():
        raise ValueError("The project must be an existing folder.")
    folder = project / STORE
    for path in [folder.parent, folder]:
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Expected a regular local directory at {path.name}")
        if create:
            path.mkdir(mode=0o700, exist_ok=True)
    return folder


def previous_runs(project: Path) -> list[Path]:
    folder = folder_for(project)
    return sorted(p for p in folder.glob("*.json")
                  if re.fullmatch(r"\d{8}-\d{6}(?:\d{6})?\.json", p.name)
                  and not p.is_symlink() and p.is_file())


def verify_location(where: str, project: Path, sizes: dict[Path, int]) -> bool:
    match = re.fullmatch(r"([^:\n\r]+):([1-9][0-9]{0,8})(?:-([1-9][0-9]{0,8}))?", where)
    if not match or not where.isprintable():
        return False
    relative = Path(match.group(1))
    if (relative.is_absolute() or '..' in relative.parts or
            any(part in {'.git', '.app-pitfalls', '.ssh', '.aws'} for part in relative.parts)
            or relative.name.lower().startswith(('.env', '.dev.vars'))):
        return False
    path = project / relative
    if path not in sizes:
        try:
            meta = path.lstat()
            if not stat.S_ISREG(meta.st_mode) or meta.st_size > 8 * 1024 * 1024 or path.resolve() != path:
                return False
            with path.open('rb') as source:
                sizes[path] = sum(1 for _ in source)
        except (OSError, RuntimeError):
            return False
    start = int(match.group(2))
    end = int(match.group(3) or start)
    return start <= end <= sizes[path]


def write_report(project: Path, output: str | None, page: str) -> Path:
    if output:
        target = Path(output)
        if target.suffix.lower() != ".html":
            raise ValueError("Choose a new .html file.")
        with target.open("x", encoding="utf-8") as handle:
            handle.write(page)
        return target
    target = folder_for(project, create=True).parent / "report.html"
    if target.is_symlink():
        raise ValueError("Refusing a symlink at report.html")
    fd, tmp = tempfile.mkstemp(dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(page)
        os.replace(tmp, target)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return target
