// Bookbound editor front end. Talks to Python through window.pywebview.api.
(() => {
  const ed = document.getElementById("editor");
  const fileLabel = document.getElementById("file");
  const help = document.getElementById("help");
  const userTheme = document.getElementById("user-theme");

  let api = null;
  let rich = true;      // false for .txt/.md/etc: no formatting
  let name = "";
  let viewLabel = "";   // "Markdown" when a document is opened "as md"
  let saved = "";       // content as of last save, for the dirty check
  let wasDirty = false;
  let themeVersion = null;

  // ---------- content in/out ----------
  const ALLOWED_TAGS = new Set(["P","BR","B","STRONG","I","EM","U","S","STRIKE","H1","H2","H3",
    "UL","OL","LI","BLOCKQUOTE","A","CODE","PRE","DIV","SPAN"]);

  // Strip anything that could run code or drag in outside styling.
  function sanitize(html) {
    const doc = new DOMParser().parseFromString(`<body>${html}</body>`, "text/html");
    const walk = (node) => {
      for (const el of [...node.children]) {
        if (!ALLOWED_TAGS.has(el.tagName)) {
          // Keep the text of unknown elements, drop scripts/styles entirely.
          if (["SCRIPT","STYLE","IFRAME","OBJECT","EMBED","LINK","META"].includes(el.tagName)) el.remove();
          else { walk(el); el.replaceWith(...el.childNodes); }
          continue;
        }
        for (const attr of [...el.attributes]) {
          const keep = el.tagName === "A" && attr.name === "href" && !/^\s*javascript:/i.test(attr.value);
          if (!keep) el.removeAttribute(attr.name);
        }
        walk(el);
      }
    };
    walk(doc.body);
    return doc.body.innerHTML;
  }

  function current() { return rich ? ed.innerHTML : ed.innerText; }

  function setContent(content) {
    if (rich) {
      ed.innerHTML = sanitize(content) || "<p><br></p>";
    } else {
      ed.innerText = content;
    }
    saved = current();   // read back so browser normalisation doesn't count as an edit
  }

  function countWords(text) {
    const trimmed = text.trim();
    return trimmed === "" ? 0 : trimmed.split(/\s+/).length;
  }

  // ---------- status ----------
  function refreshStatus() {
    const dirty = current() !== saved;
    const count = countWords(ed.innerText);
    const word = count === 1 ? "word" : "words";
    fileLabel.innerHTML = "";
    fileLabel.append(viewLabel ? `${name} · ${viewLabel}` : name);
    fileLabel.append(` · ${count} ${word}`);
    if (dirty) {
      const dot = document.createElement("span");
      dot.className = "dirty";
      dot.textContent = "  •";
      fileLabel.append(dot);
    }
    if (dirty !== wasDirty) {
      wasDirty = dirty;
      api && api.set_dirty(dirty);
    }
  }

  // ---------- actions ----------
  async function save() {
    const content = current();
    const res = await api.save(content);
    if (res.ok) { saved = content; refreshStatus(); if (res.warning) alert(res.warning); }
    else alert("Couldn't save:\n" + res.error);
  }

  function selectAllInEditor() {
    const r = document.createRange();
    r.selectNodeContents(ed);
    const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  }

  function block(tag) {
    if (!rich) return;
    // Toggle: applying the same heading again returns to a paragraph
    const cur = document.queryCommandValue("formatBlock").toLowerCase();
    document.execCommand("formatBlock", false, cur === tag ? "p" : tag);
  }

  function inline(cmd) { if (rich) document.execCommand(cmd); }
  function currentBlock() {
    const sel = getSelection();
    if (!sel.rangeCount) return null;
    let el = sel.anchorNode.nodeType === 1 ? sel.anchorNode : sel.anchorNode.parentElement;
    while (el && el !== ed && !/^(P|DIV|H\d|LI|BLOCKQUOTE)$/.test(el.tagName)) el = el.parentElement;
    return el && el !== ed ? el : null;
  }

  function list(ordered) {
    if (!rich) return;
    const blk = currentBlock();
    // Browsers nest new lists inside the current <p> (invalid HTML), so for a
    // plain paragraph we swap it for a list ourselves. insertHTML keeps undo working.
    if (blk && blk.tagName === "P" && blk.parentElement === ed) {
      const tag = ordered ? "ol" : "ul";
      const r = document.createRange(); r.selectNode(blk);
      const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
      document.execCommand("insertHTML", false, `<${tag}><li id="bookbound-caret">${blk.innerHTML || "<br>"}</li></${tag}>`);
      // insertHTML leaves the caret after the list; move it into the new item
      const li = document.getElementById("bookbound-caret");
      if (li) {
        li.removeAttribute("id");
        const c = document.createRange(); c.selectNodeContents(li); c.collapse(false);
        const s2 = getSelection(); s2.removeAllRanges(); s2.addRange(c);
      }
      return;
    }
    document.execCommand(ordered ? "insertOrderedList" : "insertUnorderedList");
  }

  // ---------- keyboard ----------
  document.addEventListener("keydown", (e) => {
    document.body.classList.add("typing");
    if (e.key === "Escape" && help.classList.contains("open")) { help.classList.remove("open"); return; }

    const mod = e.metaKey || e.ctrlKey;
    if (!mod) return;
    const k = e.key.toLowerCase();
    const shortcuts = {
      "s": save,
      "a": selectAllInEditor,
      "z": () => document.execCommand(e.shiftKey ? "redo" : "undo"),
      "y": () => document.execCommand("redo"),
      "b": () => inline("bold"),
      "i": () => inline("italic"),
      "u": () => inline("underline"),
      "1": () => block("h1"),
      "2": () => block("h2"),
      "3": () => block("h3"),
      "0": () => block("p"),
      "/": () => help.classList.toggle("open"),
      "w": () => api.request_close(),
      "q": () => api.request_close(),
    };
    // Shift+number keys report the symbol, so match on the physical key too
    if (e.shiftKey && (e.code === "Digit8")) { e.preventDefault(); return list(false); }
    if (e.shiftKey && (e.code === "Digit7")) { e.preventDefault(); return list(true); }
    if (e.shiftKey && (e.code === "Period")) { e.preventDefault(); return block("blockquote"); }

    const fn = shortcuts[k];
    if (fn) { e.preventDefault(); fn(); }
  });

  document.addEventListener("mousemove", () => document.body.classList.remove("typing"));

  // Paste as plain text so web pages don't drag in their fonts and colors
  ed.addEventListener("paste", (e) => {
    e.preventDefault();
    const text = e.clipboardData.getData("text/plain");
    document.execCommand("insertText", false, text);
  });

  // Markdown-style shortcuts: "# " "## " "### " "- " "* " "1. " "> " at the start of a line
  const AUTO = [
    [/^#$/, () => block("h1")], [/^##$/, () => block("h2")], [/^###$/, () => block("h3")],
    [/^[-*]$/, () => list(false)], [/^1\.$/, () => list(true)], [/^>$/, () => block("blockquote")],
  ];
  ed.addEventListener("input", (e) => {
    if (rich && e.inputType === "insertText" && e.data === " ") autoformat();
    refreshStatus();
  });

  function autoformat() {
    const sel = getSelection();
    if (!sel.isCollapsed) return;
    const blockEl = currentBlock();
    if (!blockEl || blockEl.tagName === "LI") return;

    // Text from start of the block up to the caret
    const r = document.createRange();
    r.setStart(blockEl, 0);
    r.setEnd(sel.anchorNode, sel.anchorOffset);
    const typed = r.toString().replace(/[\s\u00a0]$/, "");
    const rule = AUTO.find(([re]) => re.test(typed));
    if (!rule) return;

    sel.removeAllRanges(); sel.addRange(r);
    document.execCommand("delete");
    rule[1]();
  }

  // ---------- theme live reload ----------
  async function pollTheme() {
    try {
      const t = await api.theme(themeVersion);
      if (t.changed) { userTheme.textContent = t.css; themeVersion = t.version; }
    } catch (_) {}
  }

  // ---------- startup ----------
  window.addEventListener("pywebviewready", async () => {
    api = window.pywebview.api;
    document.execCommand("defaultParagraphSeparator", false, "p");
    await pollTheme();
    setInterval(pollTheme, 1000);

    const doc = await api.load();
    name = doc.name;
    rich = doc.rich;
    viewLabel = doc.view || "";
    document.body.classList.toggle("plain", !rich);
    document.title = name;
    setContent(doc.content);
    refreshStatus();
    ed.focus();
  });
})();
