# Bookbound

A tiny, private rich-text editor you open from the terminal. No account, no cloud, no AI: your documents are ordinary files in folders you choose. It opens in its own window and you style it with a plain CSS file.

The command is `bkbd`.

**macOS only for now.** (Windows and Linux are planned.)

## Install

For writing with it, use [pipx](https://pipx.pypa.io/), which gives Bookbound its own private environment and puts `bkbd` on your PATH:

```bash
brew install pipx && pipx ensurepath   # once, if you don't have pipx
pipx install bookbound
```

Check first that nothing else on your Mac uses the name: `type bkbd` should say "not found".

### Working on the code

```bash
cd ~/Documents/Claude/"Writing App"
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

`-e` means "editable": your code changes take effect immediately, no reinstall.
To use `bkbd` in any folder without activating the venv, link just the command onto your PATH:

```bash
mkdir -p ~/.local/bin
ln -sf ~/Documents/Claude/"Writing App"/.venv/bin/bkbd ~/.local/bin/bkbd
```

### Publishing a new version (maintainer notes)

```bash
pip install build twine
rm -rf dist && python -m build          # makes dist/*.whl and dist/*.tar.gz
twine upload dist/*                     # asks for your PyPI API token
```

Bump `version` in `pyproject.toml` **and** `bookbound/__init__.py` first: PyPI never accepts the same version number twice.

## Use

Bookbound works like paper in folders: **your documents live wherever you are in the terminal.**

```bash
mkdir -p ~/writing/novel && cd ~/writing/novel
bkbd new chapter one     # makes "chapter one.html" here and opens it
bkbd open chapter one    # later: opens it again
bkbd                     # lists the documents in this folder (newest first)
```

- Your prompt comes straight back, so you can `bkbd open` another document while the first is still open.
- ⌘S saves into the same folder. There is deliberately no Open or Save As inside the window: to start or open a document, go back to the terminal.
- A document can only be open in one window at a time, so two windows can't overwrite each other.
- No extension means rich text (`.html`). `bkbd new todo.txt` or `notes.md` gives a plain-text document.
- Typos are OK: `bkbd open chaptr one` suggests what you probably meant.

## Version history

Every ⌘S also keeps a copy, so a bad edit is never permanent.

```bash
bkbd history chapter one            # list versions, newest first
bkbd restore chapter one 3          # bring back version 3
bkbd restore chapter one 3 --as chapter one old   # ...or into a separate copy
```

```
    1  just now          0 words   (empty)                                   ← current
    2  12 min ago       16 words   … the clocks were striking thirteen. Winston hurried.
    3  yesterday 5:51 am 14 words  … in April, and the clocks were striking thirteen.
```

- Restoring is itself undoable: what the document said before is kept as a version too.
- Close the document's window before restoring over it (`--as` works anytime).
- Versions live in a hidden `.bkbd-history` folder beside your documents, so they move and back up with the folder. In Finder, ⌘⇧. shows hidden files.
- Not every ⌘S makes a new version: saves within 10 minutes of each other update the newest one. **But a save that removes 20% or more of the text always keeps the previous version**, which covers "select all, delete, save".
- Versions older than a day are thinned to two per day: that day's last version and its longest.

### Shortcuts (⌘/ inside the app shows these)

| Keys | Does |
|---|---|
| ⌘S | Save |
| ⌘B ⌘I ⌘U | Bold, italic, underline |
| ⌘1 ⌘2 ⌘3 / ⌘0 | Heading 1–3 / normal text |
| ⌘⇧8 ⌘⇧7 | Bullet / numbered list |
| ⌘⇧. | Quote |
| `# ` `## ` `- ` `1. ` `> ` | Markdown-style: type at the start of a line |
| ⌘Z ⌘⇧Z | Undo / redo |
| ⌘W | Close (asks if unsaved) |

**If a window won't open:** `bkbd open NAME --wait` runs it in the foreground and prints any error. Errors from background windows go to `~/.config/bookbound/bookbound.log`.

All the normal Mac text keys work too: ⌘A, ⌘C/⌘V, ⌥⌫ (delete word), ⌘⌫ (delete line), ⌥←/→, and so on.
Pasting always pastes plain text, so web pages can't drag in their own fonts and colors.

## Customize the look

```bash
bkbd theme           # opens ~/.config/bookbound/theme.css in your text editor
bkbd theme path      # just print where it is
bkbd theme reset     # broke it? get the default back
```

It's plain CSS, loaded after Bookbound's own styles, so your rules win. **Changes show up live** in any open Bookbound window as soon as you save the file. Start with the variables at the top (`--bg`, `--font`, `--size`, `--width`...).

## How it's built

```
bookbound/
  __main__.py          the `bkbd` command: new / open / list / history / restore / theme
  files.py             names → paths, saving, theme file, one-window-per-file locks
  history.py           version history: when to keep a copy, thinning, listing
  app.py               the window: talks to editor.js, runs as its own process
  web/index.html       page layout + shortcut help
  web/editor.js        JavaScript side: editing, shortcuts, Markdown-style input
  default_theme.css    shipped theme, copied to ~/.config/bookbound/ on first run
IDEAS.md               where feature ideas go instead of into the code
```

Python and JavaScript talk through [pywebview](https://pywebview.flowrl.com/): any public method on the `Api` class in `app.py` can be called from JavaScript as `await pywebview.api.method_name()`.
