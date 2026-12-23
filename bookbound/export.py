"""`bkbd export NAME as FORMAT`: turn a document into something to share.

    pdf   a print-ready page (US Letter, 1-inch margins, page numbers)
    txt   plain text: formatting removed, lists and quotes kept readable
    ao3   just the document's HTML, no page boilerplate, ready to paste into
          AO3's HTML editor (also copied to the clipboard)

Exports go into an `exports/` folder next to the document, so an export can
never overwrite a document you wrote.
"""

from __future__ import annotations

import html as _html
import re
import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

from .convert import md_to_html
from .files import MD_SUFFIXES, RICH_SUFFIXES, unwrap_html, write_atomic

FORMATS = {"pdf": "pdf", "txt": "txt", "text": "txt", "plain": "txt", "ao3": "ao3"}
BLOCKS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "blockquote", "pre"}


# ---------------------------------------------------------------- reading the document
def body_html(doc: Path) -> str:
    """Any document, as the HTML of its content."""
    text = doc.read_text(encoding="utf-8")
    suffix = doc.suffix.lower()
    if suffix in RICH_SUFFIXES:
        return unwrap_html(text)
    if suffix in MD_SUFFIXES:
        return md_to_html(text)
    # Plain text: blank lines separate paragraphs, single newlines are line breaks
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    return "".join("<p>" + _html.escape(p).replace("\n", "<br>") + "</p>" for p in paras)


def _soup(html: str) -> Tag:
    return BeautifulSoup(f"<body>{html}</body>", "html.parser").body


def _is_empty(el: Tag) -> bool:
    return not el.get_text().strip() and not el.find(["img", "hr"])


def _blocks(parent: Tag):
    """Yield the block-level pieces of `parent`, wrapping loose text in a <p>."""
    loose: list = []
    for child in list(parent.children):
        if isinstance(child, Tag) and child.name in BLOCKS | {"hr"}:
            if loose:
                yield ("inline", loose); loose = []
            yield ("block", child)
        elif isinstance(child, NavigableString) and not child.strip() and not loose:
            continue  # whitespace between blocks
        else:
            loose.append(child)
    if loose and any(not isinstance(c, NavigableString) or c.strip() for c in loose):
        yield ("inline", loose)


# ---------------------------------------------------------------- txt
def to_txt(html: str) -> str:
    out: list[str] = []

    def inline_text(nodes) -> str:
        parts = []
        for n in nodes:
            if isinstance(n, NavigableString):
                parts.append(str(n))
            elif n.name == "br":
                parts.append("\n")
            elif n.name == "a" and n.get("href") and n.get_text().strip() != n["href"]:
                parts.append(f"{n.get_text()} ({n['href']})")
            else:
                parts.append(inline_text(n.children))
        return re.sub(r"[ \t]+", " ", "".join(parts)).strip(" ")

    def list_lines(el: Tag, indent: str) -> list[str]:
        lines = []
        for i, li in enumerate(el.find_all("li", recursive=False), 1):
            marker = f"{i}. " if el.name == "ol" else "- "
            own = [c for c in li.children if not (isinstance(c, Tag) and c.name in ("ul", "ol"))]
            lines.append(indent + marker + inline_text(own).strip())
            for sub in li.find_all(["ul", "ol"], recursive=False):
                lines += list_lines(sub, indent + "    ")      # nested list
        return lines

    def walk(parent: Tag, indent: str = "") -> None:
        for kind, item in _blocks(parent):
            if kind == "inline":
                text = inline_text(item).strip()
                if text:
                    out.append(_indent(text, indent))
                continue
            el = item
            if el.name in ("ul", "ol"):
                out.append("\n".join(list_lines(el, indent)))
            elif el.name == "blockquote":
                walk(el, indent + "    ")
            elif el.name == "pre":
                out.append(_indent(el.get_text().rstrip("\n"), indent))
            elif el.name == "hr":
                out.append(indent + "* * *")
            elif el.name == "div" and el.find(list(BLOCKS)):
                walk(el, indent)
            else:  # p, h1-h6, simple div
                text = inline_text(el.children).strip()
                if text:
                    out.append(_indent(text, indent))
    walk(_soup(html))
    return "\n\n".join(out).strip() + "\n"


def _indent(text: str, indent: str) -> str:
    return "\n".join(indent + line for line in text.split("\n"))


def _wrap(el: Tag) -> Tag:
    holder = BeautifulSoup("<div></div>", "html.parser").div
    holder.append(el.__copy__())
    return holder


# ---------------------------------------------------------------- ao3
AO3_KEEP_ATTRS = {"a": {"href"}}


def to_ao3(html: str) -> str:
    """AO3 turns line breaks in pasted HTML into <br>/<p>, so each block goes on
    exactly one line (lists included), with a blank line between blocks."""
    root = _soup(html)
    for el in root.find_all(True):
        keep = AO3_KEEP_ATTRS.get(el.name, set())
        for attr in list(el.attrs):
            if attr not in keep:
                del el[attr]
        if el.name in ("b",):
            el.name = "strong"     # AO3 prefers the meaningful tags
        elif el.name == "i":
            el.name = "em"
    lines = []
    for kind, item in _blocks(root):
        if kind == "inline":
            text = "".join(str(n) for n in item).strip()
            if text:
                lines.append(f"<p>{_one_line(text)}</p>")
            continue
        el = item
        if el.name in ("p", "div") and _is_empty(el):
            lines.append("<p>&nbsp;</p>")   # a deliberate blank line; AO3 drops empty <p></p>
            continue
        if el.name == "div":
            el.name = "p"
        lines.append(_one_line(str(el)))
    return "\n\n".join(lines) + "\n"


def _one_line(s: str) -> str:
    s = re.sub(r"\s*\n\s*", " ", s)
    s = re.sub(r">\s+<(/?)(li|ul|ol|p|blockquote)\b", r"><\1\2", s)   # no gaps between list items
    return s.strip()


# ---------------------------------------------------------------- pdf
def _pdf_fonts() -> tuple[str, str, str, str]:
    """Georgia if this Mac has it (it ships with macOS), else the built-in Times."""
    from reportlab.lib.fonts import addMapping
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    base = Path("/System/Library/Fonts/Supplemental")
    files = {"Georgia": "Georgia.ttf", "Georgia-Bold": "Georgia Bold.ttf",
             "Georgia-Italic": "Georgia Italic.ttf", "Georgia-BoldItalic": "Georgia Bold Italic.ttf"}
    if all((base / f).exists() for f in files.values()):
        for name, f in files.items():
            if name not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(name, str(base / f)))
        addMapping("Georgia", 0, 0, "Georgia"); addMapping("Georgia", 1, 0, "Georgia-Bold")
        addMapping("Georgia", 0, 1, "Georgia-Italic"); addMapping("Georgia", 1, 1, "Georgia-BoldItalic")
        return "Georgia", "Georgia-Bold", "Georgia-Italic", "Courier"
    return "Times-Roman", "Times-Bold", "Times-Italic", "Courier"


def to_pdf(html: str, out: Path, title: str, mono: bool = False) -> None:
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (ListFlowable, ListItem, Paragraph, Preformatted,
                                    SimpleDocTemplate, Spacer)

    regular, bold, italic, code = _pdf_fonts()
    if mono:
        regular = bold = italic = code
    size = 10.5 if mono else 12
    body = ParagraphStyle("body", fontName=regular, fontSize=size, leading=size * 1.45,
                          spaceAfter=size * 0.6, alignment=TA_LEFT)
    styles = {
        "p": body,
        "h1": ParagraphStyle("h1", parent=body, fontName=bold, fontSize=22, leading=27, spaceBefore=6, spaceAfter=10),
        "h2": ParagraphStyle("h2", parent=body, fontName=bold, fontSize=16, leading=21, spaceBefore=10, spaceAfter=6),
        "h3": ParagraphStyle("h3", parent=body, fontName=bold, fontSize=12.5, leading=17, spaceBefore=8, spaceAfter=4),
        "quote": ParagraphStyle("quote", parent=body, fontName=italic, leftIndent=0.35 * inch, textColor="#444444"),
        "pre": ParagraphStyle("pre", parent=body, fontName=code, fontSize=10, leading=13),
    }
    for h in ("h4", "h5", "h6"):
        styles[h] = styles["h3"]

    def markup(nodes) -> str:
        """HTML inline content → ReportLab's mini markup (b, i, u, strike, a, br)."""
        parts = []
        for n in nodes:
            if isinstance(n, NavigableString):
                parts.append(_html.escape(str(n), quote=False))
                continue
            inner = markup(n.children)
            tag = {"b": "b", "strong": "b", "i": "i", "em": "i", "u": "u",
                   "s": "strike", "strike": "strike", "del": "strike"}.get(n.name)
            if tag:
                parts.append(f"<{tag}>{inner}</{tag}>")
            elif n.name == "br":
                parts.append("<br/>")
            elif n.name == "a" and n.get("href"):
                href = _html.escape(n["href"], quote=True)
                parts.append(f'<a href="{href}" color="#1a4fa0"><u>{inner}</u></a>')
            elif n.name == "code":
                parts.append(f'<font face="{code}">{inner}</font>')
            else:
                parts.append(inner)
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def flow(parent: Tag, quote: bool = False) -> list:
        items = []
        for kind, item in _blocks(parent):
            if kind == "inline":
                text = markup(item)
                if text:
                    items.append(Paragraph(text, styles["quote" if quote else "p"]))
                continue
            el = item
            if el.name in ("ul", "ol"):
                entries = []
                for li in el.find_all("li", recursive=False):
                    own = [c for c in li.children if not (isinstance(c, Tag) and c.name in ("ul", "ol"))]
                    parts = [Paragraph(markup(own) or "&nbsp;", styles["p"])]
                    for sub in li.find_all(["ul", "ol"], recursive=False):
                        parts += flow(_wrap(sub))
                    entries.append(ListItem(parts))
                items.append(ListFlowable(entries, bulletType="1" if el.name == "ol" else "bullet",
                                          start=None if el.name == "ol" else "•",
                                          bulletFormat="%s." if el.name == "ol" else None,
                                          leftIndent=0.3 * inch, bulletFontName=regular,
                                          bulletFontSize=size, spaceAfter=size * 0.6))
            elif el.name == "blockquote":
                items += flow(el, quote=True)
            elif el.name == "pre":
                items.append(Preformatted(el.get_text().rstrip("\n"), styles["pre"]))
            elif el.name == "hr":
                items.append(Paragraph("* &nbsp; * &nbsp; *", ParagraphStyle("hr", parent=body, alignment=1)))
            elif el.name == "div" and el.find(list(BLOCKS)):
                items += flow(el, quote)
            elif _is_empty(el):
                items.append(Spacer(1, size))
            else:
                style = styles.get(el.name, styles["quote" if quote else "p"])
                items.append(Paragraph(markup(el.children), style))
        return items

    def page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont(regular, 9)
        canvas.setFillGray(0.45)
        canvas.drawCentredString(letter[0] / 2, 0.55 * inch, str(doc.page))
        canvas.restoreState()

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".bkbd-tmp")
    pdf = SimpleDocTemplate(str(tmp), pagesize=letter, title=title, author="",
                            creator="Bookbound", leftMargin=inch, rightMargin=inch,
                            topMargin=inch, bottomMargin=inch)
    story = flow(_soup(html)) or [Spacer(1, 1)]
    pdf.build(story, onFirstPage=page_number, onLaterPages=page_number)
    tmp.replace(out)


# ---------------------------------------------------------------- putting it together
def export(doc: Path, fmt: str) -> tuple[Path, bool]:
    """Returns (where it was written, whether it was copied to the clipboard)."""
    html = body_html(doc)
    folder = doc.parent / "exports"
    plain_source = doc.suffix.lower() not in RICH_SUFFIXES | MD_SUFFIXES
    if fmt == "pdf":
        out = folder / f"{doc.stem}.pdf"
        to_pdf(html, out, title=doc.stem, mono=plain_source)
        return out, False
    if fmt == "txt":
        out = folder / f"{doc.stem}.txt"
        write_atomic(out, to_txt(html))
        return out, False
    # ao3
    text = to_ao3(html)
    out = folder / f"{doc.stem} - AO3.txt"
    write_atomic(out, text)
    copied = False
    if sys.platform == "darwin":
        try:
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
            copied = True
        except (OSError, subprocess.CalledProcessError):
            pass
    return out, copied
