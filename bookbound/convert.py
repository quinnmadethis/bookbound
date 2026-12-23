"""Turning formatted text (HTML) into Markdown and back.

Bookbound's editor only ever makes a small set of formatting: paragraphs,
headings 1-3, bold, italic, underline, lists, quotes, links and code. These all
have Markdown spellings except underline (and strikethrough), which Markdown
doesn't have, so those are kept as tiny bits of HTML inside the Markdown:
<u>like this</u>. Markdown allows that, and it survives the trip both ways.
"""

from __future__ import annotations

import markdown as _markdown
from markdownify import MarkdownConverter


class _ToMarkdown(MarkdownConverter):
    def convert_u(self, el, text, *args, **kwargs):
        return f"<u>{text}</u>" if text.strip() else text

    def convert_s(self, el, text, *args, **kwargs):
        return f"<s>{text}</s>" if text.strip() else text

    convert_strike = convert_s
    convert_del = convert_s


def html_to_md(html: str) -> str:
    text = _ToMarkdown(
        heading_style="ATX",        # "# Heading", not underlined headings
        bullets="-",                # "- item"
        strong_em_symbol="*",       # **bold**, *italic*
        escape_underscores=False,   # don't turn snake_case into snake\_case
    ).convert(html)
    # Collapse the extra blank lines markdownify leaves behind
    lines, blank = [], 0
    for line in text.strip().splitlines():
        blank = blank + 1 if not line.strip() else 0
        if blank <= 1:
            lines.append(line.rstrip())
    return "\n".join(lines) + "\n" if lines else ""


def md_to_html(text: str) -> str:
    # sane_lists: a numbered list and a bullet list next to each other stay separate
    return _markdown.markdown(text, extensions=["sane_lists"], output_format="html")
