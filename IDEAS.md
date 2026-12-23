# Ideas parking lot

**Rule:** when you think of a feature, write it here and get back to what you were doing.
You only pull from this list after the current milestone is *done and used for a few days*.
Ideas don't get lost here, and they don't stall the work either.

## 0.1: "I can write in it" ✅
- [x] open a file from the terminal; edit, save, quit with unsaved-changes guard
- [x] user-editable theme file, live reload

## 0.2: "real window, rich text" ✅
- [x] native window (pywebview), normal Mac text editing
- [x] bold/italic/underline, headings, lists, quotes, Markdown-style typing
- [x] theme is now plain CSS

## 0.3: "documents live in folders" ✅
- [x] `bkbd new NAME` / `bkbd open NAME` / `bkbd` (list), relative to the current folder
- [x] terminal isn't blocked while a window is open
- [x] one window per document

## 0.4: "never lose work" ✅
- [x] version history on every save, `bkbd history` / `bkbd restore`
- [x] renamed to Bookbound (`bkbd`)

## 0.5: "ready to publish" ✅
- [x] renamed to Bookbound (`bkbd`); old themes and history carried over
- [x] packaging fixed, MIT license, PyPI metadata (macOS only)

## 0.6: pick at most 2. Ship. Use it.
- [ ] Word count in the status bar  ← good first one to do yourself, in editor.js
- [ ] Find (⌘F)
- [ ] Links (⌘K)
- [ ] Save as Markdown (.md) with formatting, not just plain text

## Decided against (on purpose)
- Open / Save As inside the window: documents are opened from the terminal

## Later: Windows + Linux
- [ ] `files.is_open`: os.kill(pid, 0) sends Ctrl+C on Windows; use a different check there
- [ ] `history.describe_time`: `%-I` date format crashes on Windows
- [ ] Linux needs GTK or Qt for pywebview; document it or add `pywebview[qt]`

## Someday / maybe (do NOT touch until 0.6 ships)
- [ ] Package as a real Mac .app (so the Dock says "Bookbound", not "Python")
- [ ] Multiple themes + `bkbd theme use NAME`
- [ ] Open multiple files / tabs
- [ ] Floating formatting toolbar when you select text
- [ ] Settings file (font size, spellcheck, autosave)
-
