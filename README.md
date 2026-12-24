# Bookbound (bkbd)

Do you miss the old days where Microsoft Word came on your family computer and writing on it was the default option? Do you miss Google Docs before they decided to feed all your work to train Gemini? Do you like Obsidian's quick & local setup but don't like writing fiction in Markdown? Do you not understand the hype around Notion? Have you tried Ellipsus and liked it but wanted more customization & faster performance?

Phew. That was a lot. Maybe I made this program just for me, but I'm betting there's at least a couple more of us out there looking for a completely local, hyper-customizable offline editor. And I bet there's a BUNCH of us sick of the optimized frictionless crap that passes as utility these days.

Bookbound operates out of your computer terminal, using simple and straightforward commands to make files, export your work, and customize your workspace appearance. NOTHING you write leaves your device. You can set up sync through GitHub (may add that native functionality later) or some other cloud service, but I don't plan on implementing anything that would require any sort of login or account.

> Bookbound is **macOS only for now.** Windows and Linux are planned.

## Contents

- [Quickstart & install for the tech-savvy](#quickstart--install-for-the-tech-savvy)
- [Quickstart & install for dummies (affectionate)](#quickstart--install-for-dummies-affectionate)
  - [Terminal survival kit](#terminal-survival-kit)
- [Notes](#notes)
- [Make it yours](#make-it-yours)
- [Two ways to see a document](#two-ways-to-see-a-document)
- [Writing](#writing)
- [Export](#export)
- [Version history](#version-history)
- [Deleting](#deleting)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Disclaimer & License](#disclaimer--license)

## Quickstart & install for the tech-savvy

Use [pipx](https://pipx.pypa.io/), which gives Bookbound its own environment and puts the `bkbd` command on your PATH (basically means you can run `bkbd` no matter which directory you're in.):

```bash
brew install pipx && pipx ensurepath   # once, if you don't have pipx
pipx install bookbound
```

Or the latest code straight from GitHub:

```bash
pipx install git+https://github.com/quinnmadethis/bookbound
```

You'd navigate and use your terminal how you usually would. Here's a [good reference list](https://gist.github.com/bradtraversy/cc180de0edee05075a6139e42d5f28ce) of handy Terminal commands! All you'll really need is `cd` (change directory) and `mkdir` (make directory) to create and find your writing files.


```bash
mkdir -p ~/writing/novel && cd ~/writing/novel
bkbd new chapter one     # makes "chapter one.html" here and opens it
bkbd open chapter one    # later: opens it again
bkbd                     # lists the documents in this folder, newest first
```

## Quickstart & install for dummies (affectionate)

Never opened Terminal before? That's fine. It's all copy+paste, baby.

**1. Open Terminal.** Press ⌘Space, type `Terminal`, press Return. You'll get a window with a blinking cursor.

**2. Install Homebrew** (a free app installer for the terminal). Skip this if you already have it: type `brew --version` and press Return. If it prints a version number, you're set. Otherwise, copy this whole line, paste it into Terminal, and press Return[^1]:

[^1]: "Wait, but my mom told me never to paste anything by strangers into my computer." Really? Your mom's pretty cool. I'm not going to lie, this won't sound very trustworthy, but it's what all the cool kids do, okay? Pinky promise.


```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

It explains what it's about to do and waits for you to press Return. If it asks for your password, that's your Mac login password, and yes, **nothing shows up while you type it**. Type it blindly and press Return. When it finishes, read the last few lines: if there's a **"Next steps"** section with commands in it, copy and run those too.

**3. Install Bookbound.** Run these one at a time:

```bash
brew install pipx
pipx ensurepath
```

Now **quit Terminal (⌘Q) and open it again**, so it notices what you just installed. Then:

```bash
pipx install bookbound
```

**4. Make a folder for your writing and start a story:**

```bash
mkdir writing
cd writing
bkbd new my first story
```

`mkdir` makes a folder, `cd` goes into it, and `bkbd new` makes a document and opens it in a window. Write! Press ⌘S to save and ⌘W to close. Press ⌘/ in the window for every shortcut.

**5. Next time**, open Terminal and:

```bash
cd writing
bkbd                          # shows what's in this folder
bkbd open my first story      # opens it again
```

**What if I wanted to find my files without the terminal?** They're in a normal folder called `writing` in your home folder. Type `open .` (with the dot) in Terminal and Finder opens wherever you are. Each story is an ordinary file you can back up, copy, or email like anything else.

### Terminal survival kit

| Type this | It does |
|---|---|
| `cd writing` | go into the folder called writing |
| `cd ..` | go back up one folder |
| `cd ~` | go home (where you start when Terminal opens) |
| `ls` | list what's in this folder |
| `pwd` | "where am I?" |
| `open .` | open this folder in Finder |
| `mkdir poems` | make a folder called poems |

- **Press Tab** while typing a name and Terminal finishes it for you.
- **Press ↑** to bring back the last command instead of retyping it.
- **Folder names with spaces need quotes** for `cd`: `cd "short stories"`. (Bookbound's own commands don't care: `bkbd open my first story` works as is.)
- **`command not found: bkbd`?** Quit Terminal and open it again. Still nothing? Run `pipx ensurepath` and quit and reopen once more.
- **Stuck in something weird?** ⌃C (Control and C together) cancels whatever's running and gives you your prompt back.


## Notes

- You can open several documents at once, and closing the terminal won't stop it running. 
- When I said minimalist, I meant it: there is practically zero UI in Bookbound. All the [common shortcuts](#writing) work. Muscle memory for the win, baby! (I never claimed to pass any UI/UX classes in uni.)
- A document can only be open in one window at a time, so two windows will never overwrite each other.
- No extension means formatted text, saved as `.html` (so it also opens in any browser). See [Two ways to see a document](#two-ways-to-see-a-document) for Markdown and plain text.
- Names with spaces don't need quotes, and typos are fine: `bkbd open chaptr one` will auto-suggest what you meant.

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

## Two ways to see a document

By default, documents open as rich text files. Add `as md` to see and edit the same document as Markdown instead (this one goes out to my friend Matt who loves Markdown), like so:

```bash
bkbd open chapter one          # formatted (the default)
bkbd open chapter one as md    # the same document, as Markdown text
bkbd new chapter two as md     # a new document, starting in the Markdown view
```

**`as` only changes how you see a document, not the file type.** `chapter one.html` stays an `.html` file regardless of how you open it. The file type comes from the name instead:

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

Save a copy to share. Exports go into an `exports/` folder next to the document.


```bash
bkbd export chapter one as pdf    # print-ready: US Letter, 1-inch margins, page numbers
bkbd export chapter one as txt    # plain text: formatting removed, lists and quotes kept readable
bkbd export chapter one as ao3    # HTML for AO3, also copied to your clipboard
```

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


## Deleting

```bash
bkbd delete chapter one         # asks first, then moves it to the Trash
bkbd delete chapter one --yes   # no question
```

Nothing is erased: the document goes to the macOS Trash, along with its version history (as "chapter one.html (history)"), so you can drag either back out. Close the document's window first. Exports in `exports/` are left alone.

## Privacy

Everything stays on your device. Yeah, yeah, that's what all the microservices and slop apps say these days -- "Everything lives in your browser" or whatever -- but Bookbound takes it to an extreme. Nothing goes to the internet. No one can access your work but you.

Well, if you keep documents in iCloud Drive, Dropbox or similar, that service can see your stuff. That's your choice, not Bookbound's, not mine. The point I'm trying to make is that this isn't a 'if it's free, you're the product' situation. I don't want your data. I do not want to know what you're working on. If you wanted me to know, I'm sure you'll post it on Royal Road or something.

## Troubleshooting

- **`bkbd: command not found`:** run `pipx ensurepath`, then open a new Terminal window.
- **A window won't open:** `bkbd open NAME --wait` runs it in the foreground and prints any error. Errors from background windows go to `~/.config/bookbound/bookbound.log`.
- **"already open in another window" but it isn't:** the window probably crashed. Run the command again: stale locks are cleared automatically once the old process is gone.
- **Hovering over the Dock icon says "Python":** the icon and the menu bar say Bookbound, but the Dock's hover label comes from Python itself. Only a full Mac app would change that, and Bookbound is a `pip install` on purpose.

## Contributing

Bug reports and ideas are welcome in [Issues](https://github.com/quinnmadethis/bookbound/issues). To work on the code, see [CONTRIBUTING.md](https://github.com/quinnmadethis/bookbound/blob/main/CONTRIBUTING.md). Changes between versions are in [CHANGELOG.md](https://github.com/quinnmadethis/bookbound/blob/main/CHANGELOG.md).

## Disclaimer & License

Bookbound was made with the assistance of Claude, which handled structure, feature implementation, and debugging. I understand the knee-jerk reaction of most creatives at the idea of genAI being used in anything, and I totally get if this means you think disparaging things about Bookbound. 

However, I did not use generative AI in any creative aspect of this project. Description, icon, concept (if that counts) was all me. I'm a professional writer & artist and would rather maim myself than use any sort of AI tool to do creative work. I made Bookbound because even though I always knew once I posted stuff on the internet it sort of no longer belonged to me, I always thought the process of making it -- the messy, rambly, incoherent jumble of words that form a draft -- was sacred. I'm not happy about it, but web scrapers and bots can have whatever stuff I *choose* to give them, however reluctantly. But they can't have the shit in my heart and brain. In your heart and brain.

[MIT](https://github.com/quinnmadethis/bookbound/blob/main/LICENSE)
