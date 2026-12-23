"""The `bkbd` command (Bookbound).

    bkbd                  list documents in this folder
    bkbd new NAME         make a document here and open it
    bkbd open NAME        open a document here
    bkbd history NAME     list saved versions of a document
    bkbd restore NAME N   bring back version N (add --as OTHER to restore into a copy)
    bkbd theme [edit|path|reset]
"""

from __future__ import annotations

import argparse
import difflib
import os
import subprocess
import sys
import time
from pathlib import Path

from . import __version__, history
from .files import (RICH_SUFFIXES, config_dir, create_doc, doc_path, docs_in, ensure_user_theme,
                    find_doc, is_open, log_path, write_atomic)


def say(msg: str) -> None:
    print(msg)


def fail(msg: str) -> None:
    print(f"bkbd: {msg}", file=sys.stderr)
    sys.exit(1)


def short(path: Path, folder: Path) -> str:
    try:
        return str(path.relative_to(folder))
    except ValueError:
        return str(path)


# ---------------------------------------------------------------- windows
def launch(path: Path, wait: bool) -> None:
    """Open a window for `path`. By default it runs as its own process so your
    terminal prompt comes straight back and you can open another document."""
    if is_open(path):
        fail(f"{path.name} is already open in another window.")

    cmd = [sys.executable, "-m", "bookbound.app", str(path)]
    if wait:
        sys.exit(subprocess.call(cmd))

    config_dir().mkdir(parents=True, exist_ok=True)
    log = open(log_path(), "a")
    log.write(f"\n--- {time.ctime()}  {path}\n"); log.flush()
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                            start_new_session=True)   # survives closing the terminal
    # Give it a moment: if it crashes on startup, say so instead of failing silently.
    try:
        code = proc.wait(timeout=1.5)
    except subprocess.TimeoutExpired:
        return
    if code != 0:
        last = log_path().read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1]
        fail(f"the window couldn't start:\n  {last}\n  Full details: {log_path()}\n"
             f"  Or run it in the foreground to see everything:  bkbd open {path.stem} --wait")


# ---------------------------------------------------------------- commands
def cmd_list(folder: Path) -> None:
    docs = docs_in(folder)
    if not docs:
        say("No documents in this folder yet. Start one with:  bkbd new NAME")
        return
    say(f"Documents in {folder.name}/ (newest first):")
    for d in docs:
        mark = "  (open)" if is_open(d) else ""
        say(f"  {d.stem if d.suffix == '.html' else d.name}{mark}")
    say("\nOpen one with:  bkbd open NAME")


def cmd_new(name: str, folder: Path, wait: bool) -> None:
    path = doc_path(name, folder)
    if path.exists():
        fail(f"{short(path, folder)} already exists. Open it with:  bkbd open {name}")
    create_doc(path)
    say(f"Created {short(path, folder)}")
    launch(path, wait)


def must_find(name: str, folder: Path) -> Path:
    path = find_doc(name, folder)
    if path is None:
        names = [d.stem if d.suffix == ".html" else d.name for d in docs_in(folder)]
        close = difflib.get_close_matches(name, names, n=3, cutoff=0.5)
        hint = f" Did you mean: {', '.join(dict.fromkeys(close))}?" if close else ""
        fail(f"no document called '{name}' here ({folder}).{hint}\n"
             f"  Make it with:  bkbd new {name}\n  See what's here:  bkbd")
    return path


def cmd_open(name: str, folder: Path, wait: bool) -> None:
    launch(must_find(name, folder), wait)


def cmd_history(name: str, folder: Path) -> None:
    path = must_find(name, folder)
    rich = path.suffix.lower() in RICH_SUFFIXES
    vs = list(reversed(history.versions(path)))          # newest first
    if not vs:
        say(f"No saved versions of {path.name} yet. They appear as you save with ⌘S.")
        return
    say(f"Versions of {path.name} (newest first):\n")
    current = path.read_text(encoding="utf-8") if path.exists() else None
    marked = False
    for i, v in enumerate(vs, 1):
        text = v.read_text(encoding="utf-8")
        tag = ""
        if text == current and not marked:
            tag, marked = "   ← current", True
        words = history.word_count(text, rich)
        say(f"  {i:>3}  {history.describe_time(history.when(v)):<22} {words:>6} words   "
            f"{history.last_words(text, rich)}{tag}")
    say(f"\nBring one back:     bkbd restore {name} NUMBER"
        f"\nOr into a copy:     bkbd restore {name} NUMBER --as {name} old")


def cmd_restore(name: str, number: int, as_name: str | None, folder: Path) -> None:
    path = must_find(name, folder)
    vs = list(reversed(history.versions(path)))
    if not 1 <= number <= len(vs):
        fail(f"{path.name} has versions 1 to {len(vs)}. See them with:  bkbd history {name}"
             if vs else f"{path.name} has no saved versions yet.")
    chosen = vs[number - 1]
    text = chosen.read_text(encoding="utf-8")
    when = history.describe_time(history.when(chosen))

    if as_name:
        target = doc_path(as_name, folder)
        if target.suffix != path.suffix:
            target = target.with_suffix(path.suffix)
        if target.exists():
            fail(f"{target.name} already exists. Pick another name for the copy.")
        write_atomic(target, text)
        say(f"Copied the version from {when} into {short(target, folder)}.\n"
            f"{path.name} is unchanged. Open the copy with:  bkbd open {as_name}")
        return

    if is_open(path):
        fail(f"{path.name} is open in a window. Close it first (so it can't save over "
             f"the restored version), or restore into a copy with --as.")
    # Keep what's there now as a version first, so restoring can itself be undone.
    if path.exists():
        history.record(path, path.read_text(encoding="utf-8"), force_new=True)
    write_atomic(path, text)
    history.record(path, text, force_new=True)
    say(f"Restored {path.name} to the version from {when}.\n"
        f"What it said before is saved too: it's version 2 in  bkbd history {name}")


def cmd_theme(action: str) -> None:
    if action == "reset":
        say(f"Theme reset: {ensure_user_theme(reset=True)}")
    elif action == "path":
        say(str(ensure_user_theme()))
    else:  # edit
        path = ensure_user_theme()
        say(f"Opening {path}\nChanges show up live in any open Bookbound window.")
        if sys.platform == "darwin":
            subprocess.run(["open", "-t", str(path)])
        elif sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            subprocess.run(["xdg-open", str(path)])


# ---------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> None:
    try:
        _main(argv)
    except BrokenPipeError:          # e.g. `bkbd history notes | head`
        sys.stderr.close()


def _main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(
        prog="bkbd",
        description="Bookbound: a tiny rich-text editor. Documents live in whatever folder you're in.",
        epilog="Run `bkbd` on its own to list the documents in this folder.",
    )
    p.add_argument("--version", action="version", version=f"Bookbound {__version__}")
    sub = p.add_subparsers(dest="command")

    for name, help_ in (("new", "make a document in this folder and open it"),
                        ("open", "open a document in this folder")):
        s = sub.add_parser(name, help=help_)
        s.add_argument("name", nargs="+",
                       help="document name; no extension means .html (rich text). "
                            "Spaces are fine: bkbd new chapter one")
        s.add_argument("--wait", action="store_true",
                       help="keep the terminal busy until the window closes (handy for debugging)")

    h = sub.add_parser("history", help="list saved versions of a document")
    h.add_argument("name", nargs="+")

    r = sub.add_parser("restore", help="bring back an earlier version of a document")
    r.add_argument("name", nargs="+", help="document name, then the version number from `bkbd history`")
    r.add_argument("--as", dest="as_name", nargs="+", metavar="NEW_NAME",
                   help="restore into a new document instead of replacing this one")

    t = sub.add_parser("theme", help="customize how Bookbound looks")
    t.add_argument("action", nargs="?", default="edit", choices=["edit", "path", "reset"])

    args = p.parse_args(argv)
    folder = Path.cwd()

    if args.command == "new":
        cmd_new(" ".join(args.name), folder, args.wait)
    elif args.command == "open":
        cmd_open(" ".join(args.name), folder, args.wait)
    elif args.command == "history":
        cmd_history(" ".join(args.name), folder)
    elif args.command == "restore":
        *words, number = args.name
        if not words or not number.isdigit():
            fail("usage: bkbd restore NAME NUMBER   (the number comes from `bkbd history NAME`)")
        cmd_restore(" ".join(words), int(number), " ".join(args.as_name) if args.as_name else None, folder)
    elif args.command == "theme":
        cmd_theme(args.action)
    else:
        cmd_list(folder)


if __name__ == "__main__":
    main()
