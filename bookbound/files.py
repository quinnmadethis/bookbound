"""Everything about files on disk: documents, the theme, and open-file locks.

Nothing in here needs a window, so the command line can use it quickly.
"""

from __future__ import annotations

import hashlib
import html
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT_THEME = HERE / "default_theme.css"
RICH_SUFFIXES = {".html", ".htm"}
MD_SUFFIXES = {".md", ".markdown"}
DOC_SUFFIXES = RICH_SUFFIXES | MD_SUFFIXES | {".txt"}


# ---------------------------------------------------------------- config / theme
def config_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "bookbound"


def user_theme_path() -> Path:
    return config_dir() / "theme.css"


def ensure_user_theme(reset: bool = False) -> Path:
    path = user_theme_path()
    if reset or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        # Coming from an earlier name of this app? Bring your customized theme along.
        source = DEFAULT_THEME
        if not reset:
            for old_name in ("osmanthus", "jotter"):
                old = path.parent.parent / old_name / "theme.css"
                if old.exists():
                    source = old
                    break
        shutil.copyfile(source, path)
    return path


def log_path() -> Path:
    return config_dir() / "bookbound.log"


# ---------------------------------------------------------------- document names
def doc_path(name: str, folder: Path) -> Path:
    """`notes` -> folder/notes.html. A name with its own extension keeps it."""
    p = Path(name).expanduser()
    if not p.is_absolute():
        p = folder / p
    if p.suffix == "":
        p = p.with_name(p.name + ".html")
    return p.resolve()


def find_doc(name: str, folder: Path) -> Path | None:
    """For `bkbd open`: exact name first, then the name with any document extension."""
    exact = Path(name).expanduser()
    exact = (exact if exact.is_absolute() else folder / exact)
    if exact.is_file():
        return exact.resolve()
    for suffix in (".html", ".htm", ".md", ".markdown", ".txt"):
        candidate = exact.with_name(exact.name + suffix)
        if candidate.is_file():
            return candidate.resolve()
    return None


def docs_in(folder: Path) -> list[Path]:
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in DOC_SUFFIXES
         and not p.name.startswith(".")),
        key=lambda p: p.stat().st_mtime, reverse=True,   # most recently changed first
    )


# ---------------------------------------------------------------- file format
# Rich documents are an ordinary HTML page, so they also open in any browser.
def wrap_html(body: str, title: str) -> str:
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>{html.escape(title)}</title>\n"
        "<style>body{max-width:40rem;margin:4rem auto;padding:0 1rem;"
        "font:18px/1.65 Georgia,serif}</style>\n"
        f"</head>\n<body>\n{body}\n</body>\n</html>\n"
    )


def unwrap_html(text: str) -> str:
    m = re.search(r"<body[^>]*>(.*)</body>", text, re.S | re.I)
    return (m.group(1) if m else text).strip()


def write_atomic(path: Path, text: str) -> None:
    """Write to a temp file, then swap it in: a crash mid-save can't leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".bookbound-tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def create_doc(path: Path) -> None:
    if path.suffix.lower() in RICH_SUFFIXES:
        write_atomic(path, wrap_html("", path.stem))
    else:
        write_atomic(path, "")


# ---------------------------------------------------------------- trash
def move_to_trash(path: Path) -> None:
    """Move a file or folder to the macOS Trash (not a permanent delete).

    Uses macOS's own file manager, so there's no "Terminal wants to control
    Finder" prompt. The Trash renames things itself if a name is already there."""
    if sys.platform != "darwin":
        raise OSError("moving to the Trash only works on macOS for now")
    from Foundation import NSURL, NSFileManager   # comes with pywebview on macOS

    ok, _where, error = NSFileManager.defaultManager().trashItemAtURL_resultingItemURL_error_(
        NSURL.fileURLWithPath_(str(path)), None, None)
    if not ok:
        raise OSError(str(error.localizedDescription()) if error else "couldn't move it to the Trash")


# ---------------------------------------------------------------- one window per file
# A tiny lock file per open document (kept in ~/.config/bookbound/locks, not in your
# folders) holds the window's process id. If that process is gone, the lock is stale.
def _lock_file(path: Path) -> Path:
    key = hashlib.sha1(str(path).encode()).hexdigest()[:16]
    return config_dir() / "locks" / f"{key}.pid"


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)          # signal 0 = "are you there?", doesn't actually kill
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def is_open(path: Path) -> bool:
    lock = _lock_file(path)
    try:
        pid = int(lock.read_text().strip())
    except (OSError, ValueError):
        return False
    return _alive(pid)


def take_lock(path: Path) -> None:
    lock = _lock_file(path)
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(str(os.getpid()))


def release_lock(path: Path) -> None:
    lock = _lock_file(path)
    try:
        if lock.read_text().strip() == str(os.getpid()):
            lock.unlink()
    except OSError:
        pass
