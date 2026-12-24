# Contributing to Bookbound

## Set up

```bash
git clone https://github.com/quinnmadethis/bookbound.git
cd bookbound
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

`-e` ("editable") means your code changes take effect immediately, with no reinstall. Close and reopen a Bookbound window to see them.

To use your development copy as `bkbd` in any folder without activating the venv, link just that one command onto your PATH (don't add the whole `.venv/bin`, or its `python3` and `pip` will take over from your normal ones):

```bash
mkdir -p ~/.local/bin
ln -sf "$PWD/.venv/bin/bkbd" ~/.local/bin/bkbd
# and if ~/.local/bin isn't on your PATH yet:
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && exec zsh
```

Run that from the repo folder. If you move the folder, run the `ln` line again.

## How it's built

```
bookbound/
  __main__.py          the `bkbd` command: new / open / list / history / restore / theme
  files.py             names → paths, saving, theme file, one-window-per-file locks
  history.py           version history: when to keep a copy, thinning, listing
  convert.py           formatted text (HTML) ⇄ Markdown, for the `as md` view and .md files
  export.py            `bkbd export`: PDF (ReportLab), plain text, and AO3-ready HTML
  app.py               the window: runs as its own process, talks to editor.js
  web/index.html       page layout and the ⌘/ shortcut help
  web/editor.js        editing, shortcuts, Markdown-style input, live theme reload
  default_theme.css    shipped theme, copied to ~/.config/bookbound/ on first run
  icon.png             Dock icon (made from the artwork by tools/make_icon.py)
```

The window is a small web page shown by [pywebview](https://pywebview.flowrl.com/). Python handles files; JavaScript handles editing. Any public method on the `Api` class in `app.py` can be called from JavaScript as `await pywebview.api.method_name()`. Names starting with `_` stay hidden from JavaScript.

`bkbd new` / `open` start the window as a separate process (`python -m bookbound.app PATH VIEW`), so the terminal prompt comes straight back.

**Format vs. view:** a document's *format* is its file type (`.html`, `.md`, `.txt`) and never changes. Its *view* (`rich` or `md`) is how the window shows it. `Api.load()` converts from the format to the view, and `Api.save()` converts back, so every format/view pair saves in the file's own format.

## The app icon

`icon.png` in the repo root is the artwork. `bookbound/icon.png` is the Dock icon made from it: the artwork on Apple's rounded-square shape, with the right margin and shadow, so it matches other Mac icons. After changing the artwork:

```bash
pip install pillow                 # only needed for this script
python tools/make_icon.py          # rewrites bookbound/icon.png
```

Keep artwork at 1024×1024 with a solid background. Then commit both files.

## Debugging

- `bkbd open NAME --wait` runs the window in the foreground, so errors print in your terminal.
- Background windows log to `~/.config/bookbound/bookbound.log`.
- Point `XDG_CONFIG_HOME` at a scratch folder to test with a clean theme and no locks: `XDG_CONFIG_HOME=/tmp/bkbd-test bkbd new scratch`.

## Guidelines

- **Keep it small.** Bookbound is meant to stay bite-sized. Before adding a feature, open an issue to talk it over.
- **Never lose writing.** Anything that writes a document goes through `files.write_atomic()` (write a temp file, then swap it in) and records a version with `history.record()`.
- **No network.** Bookbound doesn't connect to the internet, and new code shouldn't either.
- **macOS first.** Windows and Linux support is planned. Known blockers: `files.is_open()` uses `os.kill(pid, 0)`, which sends Ctrl+C on Windows; `history.describe_time()` uses the `%-I` date format, which crashes on Windows; Linux needs GTK or Qt for pywebview.
- One commit per finished change, with a message that says what changed ("Fix ⌘W crash", not "updates").

## Releasing (maintainers)

1. Bump `version` in **both** `pyproject.toml` and `bookbound/__init__.py`. PyPI never accepts the same version twice.
2. Add the release to `CHANGELOG.md`.
3. Build and upload:

   ```bash
   pip install build twine
   rm -rf dist && python -m build     # makes dist/*.whl and dist/*.tar.gz
   twine check dist/*
   twine upload dist/*                # asks for your PyPI API token
   ```

4. Tag it: `git tag v0.5.0 && git push --tags`
