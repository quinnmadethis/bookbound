"""Version history: every save also keeps a copy you can go back to.

Where versions live
    In a hidden folder next to your documents:

        novel/
          chapter one.html
          .bkbd-history/
            chapter one.html/
              2026-12-17_14-52-03.html
              2026-12-17_15-10-40.html

    Hidden so Finder stays tidy, but it travels with the folder: copy or back up
    the folder and the history comes along. (In Finder, ⌘⇧. shows hidden files.)

How many versions are kept
    Writers press ⌘S constantly, so not every save gets its own version:
      - A new version starts when the newest one is 10+ minutes old.
      - Saves in between just update the newest version.
      - EXCEPT when a save would shrink the document by 20% or more: then the
        old version is always kept. That's the "select all, delete, save" accident.
      - Versions older than a day are thinned out: per day, the last one and
        the longest one stay.
    Text is tiny, so this keeps years of history in a few megabytes.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path

HISTORY_DIR = ".bkbd-history"
STAMP = "%Y-%m-%d_%H-%M-%S"
NEW_VERSION_AFTER = timedelta(minutes=10)
SHRINK_GUARD = 0.8          # keep the old version if new size < 80% of it
THIN_AFTER = timedelta(days=1)


OLD_HISTORY_DIRS = (".osm-history",)      # from when this app was called Osmanthus


def history_dir(doc: Path) -> Path:
    new = doc.parent / HISTORY_DIR / doc.name
    if not new.exists():
        # Move versions saved under an older name, so none are left behind.
        for old_dir in OLD_HISTORY_DIRS:
            old = doc.parent / old_dir / doc.name
            if old.is_dir():
                new.parent.mkdir(parents=True, exist_ok=True)
                old.rename(new)
                try:
                    old.parent.rmdir()        # only succeeds once it's empty
                except OSError:
                    pass
                break
    return new


def versions(doc: Path) -> list[Path]:
    """Oldest first."""
    d = history_dir(doc)
    if not d.is_dir():
        return []
    return sorted(p for p in d.iterdir() if p.is_file() and _when(p) is not None)


def _when(p: Path) -> datetime | None:
    try:
        return datetime.strptime(p.stem, STAMP)
    except ValueError:
        return None


def _new_name(doc: Path, now: datetime) -> Path:
    path = history_dir(doc) / (now.strftime(STAMP) + doc.suffix)
    n = 1
    while path.exists():                       # two saves in the same second
        path = path.with_name(f"{now.strftime(STAMP)}-{n}{doc.suffix}")
        n += 1
    return path


def record(doc: Path, text: str, now: datetime | None = None, force_new: bool = False) -> Path:
    """Call after every save with what was saved."""
    now = now or datetime.now()
    existing = versions(doc)
    latest = existing[-1] if existing else None

    if latest is not None and latest.read_text(encoding="utf-8") == text:
        return latest                                            # nothing changed
    if latest is not None and not force_new:
        recent = now - _when(latest) < NEW_VERSION_AFTER
        shrank = len(text) < len(latest.read_text(encoding="utf-8")) * SHRINK_GUARD
        if recent and not shrank:
            latest.write_text(text, encoding="utf-8")            # update newest version
            return latest

    path = _new_name(doc, now)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _thin(doc, now)
    return path


def _thin(doc: Path, now: datetime) -> None:
    """Older than a day: keep each day's last version AND its longest one,
    so a day that ended with an accidental deletion still keeps the good text."""
    by_day: dict[str, list[Path]] = {}
    for p in versions(doc):
        if now - _when(p) > THIN_AFTER:
            by_day.setdefault(p.stem[:10], []).append(p)
    for day in by_day.values():
        keep = {day[-1], max(day, key=lambda p: p.stat().st_size)}
        for p in day:
            if p not in keep:
                p.unlink()


# ---------------------------------------------------------------- for display
def word_count(text: str, rich: bool) -> int:
    if rich:
        text = unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(head|style|script).*?</\1>", " ", text)))
    return len(text.split())


def last_words(text: str, rich: bool, n: int = 8) -> str:
    """The end of the text: that's usually where a draft changes, so it's the
    quickest way to tell versions apart."""
    if rich:
        text = unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(head|style|script).*?</\1>", " ", text)))
    words = text.split()
    if not words:
        return "(empty)"
    return ("… " if len(words) > n else "") + " ".join(words[-n:])


def describe_time(when: datetime, now: datetime | None = None) -> str:
    now = now or datetime.now()
    delta = now - when
    if delta < timedelta(minutes=1):
        return "just now"
    if delta < timedelta(hours=1):
        m = int(delta.total_seconds() // 60)
        return f"{m} min ago"
    if when.date() == now.date():
        return "today " + when.strftime("%-I:%M %p").lower()
    if when.date() == (now - timedelta(days=1)).date():
        return "yesterday " + when.strftime("%-I:%M %p").lower()
    if when.year == now.year:
        return when.strftime("%b %-d, %-I:%M %p").replace("AM", "am").replace("PM", "pm")
    return when.strftime("%b %-d %Y")


def when(p: Path) -> datetime:
    return _when(p)  # type: ignore[return-value]
