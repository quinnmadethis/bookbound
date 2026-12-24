# Bookbound

A tiny, private rich-text editor you open from the terminal. Local and bite-sized (byte-sized?). For the terminal lovers and the analog nostalgists. 

I made this because I liked the minimalism of Google Docs but hated the privacy policy, loved Ellipsus's human- & content-first approach but thought their web app buggy, and hate hate hate all the optimized frictionless crap that passes as utility these days.

NOTHING you write leaves your device. You can set up sync through GitHub (may add that functionality later) but that's out of my hands. Making a new file or opening an existing project looks like this:

```bash
cd ~/writing/novel
bkbd new chapter one
```

> Bookbound is **macOS only for now.** Windows and Linux are planned.

## Install

With [pipx](https://pipx.pypa.io/), which gives Bookbound its own environment and puts the `bkbd` command on your PATH:

```bash
brew install pipx && pipx ensurepath   # once, if you don't have pipx
pipx install bookbound
```

Or the latest code straight from GitHub:

```bash
pipx install git+https://github.com/quinnmadethis/bookbound
```

Requires macOS and Python 3.9 or newer.

## Quick start

Bookbound works like paper in folders: **a document lives in whatever folder you're in when you make it.**

```bash
mkdir -p ~/writing/novel && cd ~/writing/novel
bkbd new chapter one     # makes "chapter one.html" here and opens it
bkbd open chapter one    # later: opens it again
bkbd                     # lists the documents in this folder, newest first
```

- You can open several documents at once, and closing the terminal won't stop it running. 
- When I said minimalist, I meant it: there is practically zero UI in Bookbound. All the [common shortcuts](#writing) work. Muscle memory for the win, baby! (I never claimed to pass any UI/UX classes in uni.)
- A document can only be open in one window at a time, so two windows can never overwrite each other.
- No extension means formatted text, saved as `.html` (so it also opens in any browser). See [Two ways to see a document](#two-ways-to-see-a-document) for Markdown and plain text.
- Names with spaces don't need quotes, and typos are fine: `bkbd open chaptr one` suggests what you meant.

## Two ways to see a document

Every document opens formatted. Add `as md` to see and edit the same document as Markdown instead (this one goes out to my friend Matt Billman who loves Markdown), like so:

```bash
bkbd open chapter one          # formatted (the default)
bkbd open chapter one as md    # the same document, as Markdown text
bkbd new chapter two as md     # a new document, starting in the Markdown view
```

**`as` only changes how you see a document, not the file type.** `chapter one.html` stays an `.html` file whichever view you save it from, and its version history carries on as usual. The status bar says `· Markdown` when you're in the Markdown view.

The file type comes from the name instead:

| You type | File | Opens as |
|---|---|---|
| `bkbd new notes` | `notes.html` | formatted |
| `bkbd new notes.md` | `notes.md` (real Markdown) | formatted, saved back as Markdown |
| `bkbd new notes.txt` | `notes.txt` | plain text (no formatting, so no `as md`) |

Add `as md` to any `.html` or `.md` document to edit its Markdown directly. Markdown has no underline, so underlined text appears as `<u>like this</u>`.

## Writing

Formatting is all keyboard. Press **⌘/** inside the app to see this list.

| Keys | Does |
|---|---|
| ⌘S | Save |
| ⌘B ⌘I ⌘U | Bold, italic, underline |
| ⌘1 ⌘2 ⌘3 / ⌘0 | Heading 1–3 / normal text |
| ⌘⇧8 ⌘⇧7 | Bullet / numbered list |
| ⌘⇧. | Quote |
| `# ` `## ` `- ` `1. ` `> ` | The same, Markdown-style: type at the start of a line |
| ⌘Z ⌘⇧Z | Undo / redo |
| ⌘W ⌘Q | Close (asks first if there are unsaved changes) |

All the usual Mac text keys work too: ⌘A, ⌘C/⌘V, ⌥⌫ (delete word), ⌘⌫ (delete line), ⌥←/→.
Pasting always pastes plain text, so web pages can't drag in their own fonts and colors.

## Export

Save a copy to share. The document itself never changes.

```bash
bkbd export chapter one as pdf    # print-ready: US Letter, 1-inch margins, page numbers
bkbd export chapter one as txt    # plain text: formatting removed, lists and quotes kept readable
bkbd export chapter one as ao3    # HTML for AO3, also copied to your clipboard
```

Exports go into an `exports/` folder next to the document, so an export can never overwrite something you wrote.

**Posting to AO3:** after `as ao3`, go to the chapter text box on AO3, switch it to **HTML** (not Rich Text) and paste. Bookbound puts each paragraph and each list on a single line, because AO3 turns extra line breaks in pasted HTML into stray breaks, and it keeps your deliberate blank lines as `<p>&nbsp;</p>` so AO3 doesn't drop them.

If the document is open, export uses what was last saved, so press ⌘S first.

## Version history

Every ⌘S also keeps a copy in case you accidentally delete everything and save the file and close it. Geez. Get it together.

```bash
bkbd history chapter one                          # list versions, newest first
bkbd restore chapter one 3                        # bring back version 3
bkbd restore chapter one 3 --as chapter one old   # ...or into a separate copy
```

```
Versions of chapter one.html (newest first):

    1  just now                    0 words   (empty)   ← current
    2  12 min ago                 16 words   … the clocks were striking thirteen. Winston hurried.
    3  yesterday 5:51 am          14 words   … in April, and the clocks were striking thirteen.
```

- **Restoring can be undone:** what the document said before is kept as a version too.
- **Accidents are covered:** a save that removes 20% or more of the text always keeps the previous version, so "select all, delete, save" is recoverable.
- **It won't fill your disk:** saves within 10 minutes of each other update the newest version, and versions older than a day are thinned to two per day (that day's last and its longest).
- Versions live in a hidden `.bkbd-history` folder beside your documents, so they move and back up with the folder. In Finder, ⌘⇧. shows hidden files.
- Close a document's window before restoring over it. `--as` works anytime.

## Make it yours

The whole look is one CSS file (I LOVE CSS RAHH) that you can customize as much or as little as you want.

```bash
bkbd theme           # open ~/.config/bookbound/theme.css in your text editor
bkbd theme path      # print where it is
bkbd theme reset     # put the default back
```

Changes show up **live** in every open window as soon as you save the file. The top of the file has the main settings in one place: colors, fonts (body, headings, plain text), size, line spacing, paragraph spacing, first-line indent, word and letter spacing, alignment, hyphenation, column width (80% of a small window, capped at a comfortable reading width in a big one) and margins. Further down you can style headings, lists, quotes and the status bar one by one.

For a printed-book look, try:

```css
:root {
  --paragraph: 0;        /* no gap between paragraphs */
  --indent: 1.5em;       /* indent first lines instead */
  --align: justify;
  --hyphens: auto;
}
```

## Privacy

Bookbound never connects to the internet, so there's no load time, no login, nothing. It reads and writes only:

- the documents you open, and their `.bkbd-history` folders beside them
- `~/.config/bookbound/`: your theme, an error log, and small lock files that stop a document opening twice

If you keep documents in iCloud Drive, Dropbox or similar, that service has copies too. That's your choice, not Bookbound's, not mine. Please don't get me involved. I do not want to know what you're working on. I'm sure you'll post it on Royal Road or something.

## Troubleshooting

- **`bkbd: command not found`:** run `pipx ensurepath`, then open a new Terminal window.
- **A window won't open:** `bkbd open NAME --wait` runs it in the foreground and prints any error. Errors from background windows go to `~/.config/bookbound/bookbound.log`.
- **"already open in another window" but it isn't:** the window probably crashed. Run the command again: stale locks are cleared automatically once the old process is gone.
- **Hovering over the Dock icon says "Python":** the icon and the menu bar say Bookbound, but the Dock's hover label comes from Python itself. Only a full Mac app would change that, and Bookbound is a `pip install` on purpose.

## Contributing

Bug reports and ideas are welcome in [Issues](https://github.com/quinnmadethis/bookbound/issues). To work on the code, see [CONTRIBUTING.md](CONTRIBUTING.md). Changes between versions are in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
