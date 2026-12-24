"""Bookbound: a tiny rich-text editor you launch from the terminal.

The window is a small web page (web/index.html + web/editor.js) shown by
pywebview. Python handles files; JavaScript handles editing.
"""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

import webview

from . import history
from .convert import html_to_md, md_to_html
from .files import (MD_SUFFIXES, RICH_SUFFIXES, DEFAULT_THEME, ensure_user_theme, release_lock,
                    take_lock, unwrap_html, user_theme_path, wrap_html, write_atomic)

WEB = Path(__file__).parent / "web"
ICON = Path(__file__).parent / "icon.png"     # made by tools/make_icon.py


# ---------------------------------------------------------------- JS bridge
class Api:
    """Every public method here can be called from editor.js as
    `await pywebview.api.method_name(...)`. Names starting with _ are hidden."""

    def __init__(self, path: Path, view: str = "rich") -> None:
        self._path = path
        # What the FILE is...
        suffix = path.suffix.lower()
        self._format = "html" if suffix in RICH_SUFFIXES else "md" if suffix in MD_SUFFIXES else "text"
        # ...and how you're looking at it. Plain-text files only have one view.
        self._view = "text" if self._format == "text" else view
        self._window: webview.Window | None = None
        self._dirty = False
        self._closing = False

    def load(self) -> dict:
        """File on disk → what the editor shows."""
        text = self._path.read_text(encoding="utf-8") if self._path.exists() else ""
        if self._format == "html":
            text = unwrap_html(text)
            if self._view == "md":
                text = html_to_md(text)
        elif self._format == "md" and self._view == "rich":
            text = md_to_html(text)
        labels = {"rich": "", "md": "Markdown", "text": ""}
        return {"name": self._path.name, "rich": self._view == "rich",
                "content": text, "view": labels[self._view]}

    def save(self, content: str) -> dict:
        """What the editor shows → file on disk, in the file's own format."""
        try:
            if self._format == "html":
                body = content if self._view == "rich" else md_to_html(content)
                out = wrap_html(body, self._path.stem)
            elif self._format == "md" and self._view == "rich":
                out = html_to_md(content)
            else:
                out = content
            write_atomic(self._path, out)
        except OSError as e:
            return {"ok": False, "error": str(e)}
        try:
            history.record(self._path, out)
        except OSError as e:
            # The document itself saved fine; only the backup copy failed.
            self.set_dirty(False)
            return {"ok": True, "warning": f"Saved, but couldn't keep a history copy: {e}"}
        self.set_dirty(False)
        return {"ok": True}

    def set_dirty(self, dirty: bool) -> None:
        self._dirty = bool(dirty)
        # pywebview reads this when the window's close button / Cmd+Q is used
        if self._window:
            self._window.confirm_close = self._dirty

    def request_close(self) -> None:
        """Called by ⌘W / ⌘Q in editor.js.

        The actual closing happens on a separate thread, a moment later. If we
        destroyed the window right here, JavaScript would still be waiting for
        this call to return, and WebKit crashes trying to answer a window
        that no longer exists."""
        if self._closing:
            return                      # already closing (e.g. ⌘W held down)
        self._closing = True
        threading.Thread(target=self._close, daemon=True).start()

    def _close(self) -> None:
        time.sleep(0.05)                # let the JS call above finish first
        if not self._window:
            return
        if self._dirty and not self._window.create_confirmation_dialog(
            "Unsaved changes", f"{self._path.name} has unsaved changes. Close without saving?"
        ):
            self._closing = False       # user chose to keep editing
            return
        self._window.destroy()

    def theme(self, known_version=None) -> dict:
        path = user_theme_path()
        try:
            version = path.stat().st_mtime_ns
        except OSError:
            return {"changed": False}
        if version == known_version:
            return {"changed": False}
        return {"changed": True, "version": version, "css": path.read_text(encoding="utf-8")}


# ---------------------------------------------------------------- run
def build_page() -> str:
    page = (WEB / "index.html").read_text(encoding="utf-8")
    page = page.replace("/*__DEFAULT_THEME__*/", DEFAULT_THEME.read_text(encoding="utf-8"))
    page = page.replace("/*__EDITOR_JS__*/", (WEB / "editor.js").read_text(encoding="utf-8"))
    return page


def _mac_app_name(name: str) -> None:
    """Make the menu bar say "Bookbound" instead of "Python".

    Bookbound runs inside Python rather than as its own .app, so macOS would
    show Python's name. pywebview builds the app menu from this name entry, so
    setting it before the window starts is enough for the menu bar. (The Dock's
    hover label still comes from Python itself; only a real .app changes that.)"""
    if sys.platform != "darwin":
        return
    try:
        from Foundation import NSBundle
        bundle = NSBundle.mainBundle()
        for info in (bundle.localizedInfoDictionary(), bundle.infoDictionary()):
            if info is not None:
                info["CFBundleName"] = name
    except Exception:
        pass        # cosmetic only: never stop a document opening over this


def run(path: Path, view: str = "rich") -> None:
    """Open one window for one document. Blocks until the window closes."""
    ensure_user_theme()
    take_lock(path)
    try:
        api = Api(path, view)
        window = webview.create_window(
            f"{path.name} (Markdown)" if api._view == "md" else path.name,
            html=build_page(),
            js_api=api,
            width=960,
            height=760,
            min_size=(420, 300),
            background_color="#1c1c1c",
            text_select=True,
        )
        api._window = window
        _mac_app_name("Bookbound")
        webview.start(
            icon=str(ICON) if ICON.exists() else None,   # the Dock / ⌘Tab icon
            localization={"global.quitConfirmation": f"{path.name} has unsaved changes. Quit anyway?"},
        )
    finally:
        release_lock(path)


if __name__ == "__main__":
    # `python -m bookbound.app /path/to/doc.html [rich|md]`: how the command line starts a window
    run(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "rich")
