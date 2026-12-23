# Changelog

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
