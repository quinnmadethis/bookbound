# Changelog

## Unreleased

- **Delete:** `bkbd delete NAME` moves a document and its version history to the Trash (asks first; `--yes` to skip).

## 0.6.1

- README: a step-by-step quickstart for people new to Terminal, and a table of contents.
- Project links point to the repo's new home, github.com/quinnmadethis/bookbound.
- README links to CONTRIBUTING, CHANGELOG and LICENSE now work on PyPI too.

## 0.6.0

- **Markdown view:** add `as md` to `bkbd open` or `bkbd new` to edit a document as Markdown. The file keeps its own format.
- `.md` files now open formatted by default and save back as Markdown.
- The status bar and window title show when you're in the Markdown view.
- **Export:** `bkbd export NAME as pdf`, `as txt` or `as ao3` (HTML for AO3, copied to the clipboard). Exports go into an `exports/` folder.
- **App icon:** Bookbound has its own Dock and ⌘Tab icon, and the menu bar says Bookbound instead of Python.
- The text column now follows the window size: 80% of a small window, capped at 40rem in a big one (`--width-small`, `--width-max` in the theme).

## 0.5.0

- Renamed to **Bookbound**; the command is now `bkbd`.
- Themes and version history from earlier versions carry over automatically.
- Fixed a crash when closing a window with ⌘W.
- Packaging ready for PyPI (macOS only), MIT license.

## 0.4.0

- **Version history:** every save keeps a copy. `bkbd history` lists versions, `bkbd restore` brings one back.
- Saves that remove 20% or more of the text always keep the previous version.

## 0.3.0

- Documents live in folders: `bkbd new NAME`, `bkbd open NAME`, and `bkbd` on its own to list documents.
- The terminal prompt comes straight back while a window is open.
- A document can only be open in one window at a time.

## 0.2.0

- Moved from the terminal into its own Mac window, with normal Mac text editing.
- Rich text: bold, italic, underline, headings, lists, quotes, and Markdown-style shortcuts.
- The theme is now a plain CSS file, with live reload.

## 0.1.0

- First version: a terminal text editor with an editable theme file.
