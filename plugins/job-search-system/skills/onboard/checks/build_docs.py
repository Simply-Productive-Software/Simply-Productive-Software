#!/usr/bin/env python3
"""Build the Word files for a draft from its plain text (decision 035).

    python3 checks/build_docs.py --workdir DIR [--page letter|a4]

Reads resume.txt and cover_letter.txt (either may be missing) in the shape
shared/draft-layout.md describes, and writes next to them:

- resume.docx, cover_letter.docx: uploaded to Drive as Google Docs.
- resume.html, cover_letter.html: a plainer fallback, for a session that
  cannot upload a .docx. HTML import loses the margins and the right-aligned
  dates.

The script only lays text out. It never adds, drops or rewords anything.
Standard library only, so it runs without installing packages.
Exit codes: 0 built, 2 could not build (JSON error on stdout).
"""
import argparse
import html
import re
import zipfile
from pathlib import Path

import lib
from checkers import OTHER_HEADINGS, ROLE_HEADINGS, SKILLS_HEADINGS, _heading_key

FONT = "Old Standard TT"
GRAY = "6C6C6C"
PAGES = {"letter": (612, 792), "a4": (595.3, 841.9)}

# Everything about how a document looks. Sizes and spaces are in points.
LAYOUT = {
    "resume": {"margin_x": 32.4, "margin_y": 32.4, "size": 10},
    "cover_letter": {"margin_x": 61.2, "margin_y": 57, "size": 11},
}
# kind: Word style, size, bold, italic, color, align, before, after, rule below
KINDS = {
    "resume": {
        "name": ("Heading1", 14.5, True, False, None, "center", 0, 0, False),
        "headline": (None, 10, False, False, None, "center", 0, 0, False),
        "contact": (None, 10, False, False, None, "center", 0, 0, False),
        "section": ("Heading2", 10, True, False, None, None, 3, 1, True),
        "row": ("Heading3", 10, True, False, None, None, 1, 0, False),
        "strong": (None, 10, True, False, None, None, 1, 0, False),
        "location": (None, 10, False, True, None, None, 0, 0, False),
        "text": (None, 10, False, False, None, None, 0, 0, False),
        "bullet": (None, 10, False, False, None, None, 0.5, 0, False),
    },
    "cover_letter": {
        "name": ("Heading1", 17.5, True, False, None, "center", 0, 2, False),
        "contact": (None, 10, False, False, GRAY, "center", 0, 14, True),
        "tight": (None, 11, False, False, None, None, 0, 0, False),
        "text": (None, 11, False, False, None, None, 8, 0, False),
        "closing": (None, 11, False, False, None, None, 14, 4, False),
        "strong": (None, 11, True, False, None, None, 0, 0, False),
    },
}


class LayoutError(Exception):
    pass


# ------------------------------------------------------------------ parsing
# A parsed document is a list of (kind, left, right). In left, a leading
# "Label:" of a skills line is marked by kind "skills" and split later.

def blocks(text):
    """Groups of non-empty lines separated by blank lines. Trailing space is
    dropped; inner runs of spaces are kept because they mark the right side."""
    out = [[]]
    for ln in text.lstrip("\ufeff").splitlines():
        if ln.strip():
            out[-1].append(ln.strip())
        elif out[-1]:
            out.append([])
    return [b for b in out if b]


def split_right(line):
    """'Title | Employer    Jun 2021' gives the left part and the right part."""
    m = re.match(r"^(.*?\S)(?:\t+|\s{3,})(\S.*)$", line)
    return (m.group(1), m.group(2).strip()) if m else (line, "")


def header(block, doc):
    if len(block) == 2:
        return [("name", block[0], ""), ("contact", block[1], "")]
    if len(block) == 3 and doc == "resume":
        return [("name", block[0], ""), ("headline", block[1], ""), ("contact", block[2], "")]
    want = "name, headline (optional), contact line" if doc == "resume" else "name, contact line"
    raise LayoutError(f"{doc}.txt must start with {want}, then a blank line.")


def parse_resume(text, extra_headings=()):
    bl = blocks(text)
    if not bl:
        raise LayoutError("resume.txt is empty.")
    out = header(bl[0], "resume")
    extra = {_heading_key(h) for h in extra_headings}
    known = ROLE_HEADINGS | OTHER_HEADINGS | SKILLS_HEADINGS | extra
    section = None
    for block in bl[1:]:
        first = True
        for ln in block:
            key = _heading_key(ln)
            if key in known:
                section = key
                out.append(("section", ln, ""))
                first = True
                continue
            if section is None:
                raise LayoutError(f"resume.txt has text before the first section heading: {ln[:80]}")
            if re.match(r"^[-*\u2022]\s+", ln):
                out.append(("bullet", re.sub(r"^[-*\u2022]\s+", "", ln), ""))
            elif section in SKILLS_HEADINGS:
                label, sep, rest = ln.partition(":")
                out.append(("skills" if sep and rest.strip() else "text", ln, ""))
            elif section in ROLE_HEADINGS:
                left, right = split_right(ln)
                if right:
                    out.append(("row", left, right))
                elif ln.lower().startswith("location:"):
                    out.append(("location", ln, ""))
                else:
                    out.append(("text", ln, ""))
            elif "education" in section or "certif" in section or "licens" in section:
                left, right = split_right(ln)
                out.append(("row" if right else "strong" if first else "text", left, right))
            else:
                out.append(("text", ln, ""))
            first = False
    if section is None:
        raise LayoutError("resume.txt has no section headings.")
    return out


def parse_cover_letter(text):
    bl = blocks(text)
    if len(bl) < 4:
        raise LayoutError("cover_letter.txt needs a header, a greeting block, at least one paragraph "
                          "and a sign-off, separated by blank lines.")
    out = header(bl[0], "cover_letter")
    out += [("tight", ln, "") for ln in bl[1]]
    for b in bl[2:-1]:
        out.append(("text", " ".join(b), ""))
    last = bl[-1]
    if len(last) == 1:
        out.append(("closing", last[0], ""))
    else:
        out.append(("closing", " ".join(last[:-1]), ""))
        out.append(("strong", last[-1], ""))
    return out


# --------------------------------------------------------------------- docx

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def esc(s):
    # XML 1.0 has no place for control characters.
    return html.escape(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s), quote=False)


def tw(points):
    return str(round(points * 20))


def run(text, size, bold=False, italic=False, color=None, tab=False):
    pr = (f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}" w:eastAsia="{FONT}"/>'
          f'<w:b w:val="{int(bold)}"/><w:i w:val="{int(italic)}"/><w:color w:val="{color or "000000"}"/>'
          f'<w:sz w:val="{round(size * 2)}"/><w:szCs w:val="{round(size * 2)}"/>')
    return (f'<w:r><w:rPr>{pr}</w:rPr>{"<w:tab/>" if tab else ""}'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>')


def paragraph(doc, item, text_width):
    kind, left, right = item
    base = "text" if kind == "skills" else kind
    style, size, bold, italic, color, align, before, after, rule = KINDS[doc][base]
    pr = f'<w:pStyle w:val="{style}"/>' if style else ""
    if kind in ("section", "row"):
        pr += "<w:keepNext/>"
    if kind == "bullet":
        pr += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
    if rule:
        pr += f'<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="{6 if kind == "contact" else 0}" w:color="000000"/></w:pBdr>'
    if right:
        pr += f'<w:tabs><w:tab w:val="right" w:pos="{tw(text_width)}"/></w:tabs>'
    line = 264 if doc == "cover_letter" else 240
    pr += f'<w:spacing w:before="{tw(before)}" w:after="{tw(after)}" w:line="{line}" w:lineRule="auto"/>'
    if kind == "bullet":
        pr += f'<w:ind w:left="{tw(14.6)}" w:hanging="{tw(9)}"/>'
    if align:
        pr += f'<w:jc w:val="{align}"/>'
    if kind == "skills":
        label, _, rest = left.partition(":")
        runs = run(label + ":", size, True) + run(rest, size)
    else:
        runs = run(left, size, bold, italic, color)
    if right:
        runs += run(right, size, tab=True)
    return f"<w:p><w:pPr>{pr}</w:pPr>{runs}</w:p>"


def heading_style(n):
    return (f'<w:style w:type="paragraph" w:styleId="Heading{n}"><w:name w:val="heading {n}"/>'
            f'<w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'
            f'<w:pPr><w:outlineLvl w:val="{n - 1}"/></w:pPr></w:style>')


def docx_parts(doc, items, page):
    width, height = PAGES[page]
    lay = LAYOUT[doc]
    body = "".join(paragraph(doc, i, width - 2 * lay["margin_x"]) for i in items)
    mx, my = tw(lay["margin_x"]), tw(lay["margin_y"])
    sect = (f'<w:sectPr><w:pgSz w:w="{tw(width)}" w:h="{tw(height)}"/>'
            f'<w:pgMar w:top="{my}" w:right="{mx}" w:bottom="{my}" w:left="{mx}" '
            f'w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>')
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    ct = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    pk = "http://schemas.openxmlformats.org/package/2006/"
    return {
        "[Content_Types].xml": head + f'<Types xmlns="{pk}content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'<Override PartName="/word/document.xml" ContentType="{ct}document.main+xml"/>'
        f'<Override PartName="/word/styles.xml" ContentType="{ct}styles+xml"/>'
        f'<Override PartName="/word/numbering.xml" ContentType="{ct}numbering+xml"/></Types>',
        "_rels/.rels": head + f'<Relationships xmlns="{pk}relationships">'
        f'<Relationship Id="rId1" Type="{rel}officeDocument" Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": head + f'<Relationships xmlns="{pk}relationships">'
        f'<Relationship Id="rId1" Type="{rel}styles" Target="styles.xml"/>'
        f'<Relationship Id="rId2" Type="{rel}numbering" Target="numbering.xml"/></Relationships>',
        "word/styles.xml": head + f'<w:styles {W}><w:docDefaults><w:rPrDefault><w:rPr>'
        f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}" w:eastAsia="{FONT}"/>'
        f'<w:color w:val="000000"/><w:sz w:val="{lay["size"] * 2}"/></w:rPr></w:rPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
        + "".join(heading_style(n) for n in (1, 2, 3)) + "</w:styles>",
        "word/numbering.xml": head + f'<w:numbering {W}><w:abstractNum w:abstractNumId="0">'
        '<w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/><w:lvlText w:val="\u2022"/><w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="{tw(14.6)}" w:hanging="{tw(9)}"/></w:pPr></w:lvl></w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>',
        "word/document.xml": head + f"<w:document {W}><w:body>{body}{sect}</w:body></w:document>",
    }


def write_docx(path, parts):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, xml in parts.items():
            # A fixed date makes the same text give the same file.
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, xml)


# ------------------------------------------------------------ html fallback

def to_html(doc, items):
    tags = {"name": "h1", "section": "h2", "row": "h3", "bullet": "li"}
    out, in_list = [], False
    for kind, left, right in items:
        base = "text" if kind == "skills" else kind
        _, size, bold, italic, color, align, before, after, rule = KINDS[doc][base]
        css = (f"font-family:'{FONT}',serif;font-size:{size}pt;color:#{color or '000000'};"
               f"font-weight:{'bold' if bold else 'normal'};font-style:{'italic' if italic else 'normal'};"
               f"margin:{before}pt 0 {after}pt 0;")
        if align:
            css += f"text-align:{align};"
        if rule:
            css += "border-bottom:1pt solid #000000;"
        if (kind == "bullet") != in_list:
            in_list = kind == "bullet"
            out.append('<ul style="margin:0">' if in_list else "</ul>")
        text = esc(left)
        if kind == "skills":
            label, _, rest = left.partition(":")
            text = f"<b>{esc(label)}:</b>{esc(rest)}"
        if right:
            text += f'<span style="font-weight:normal"> | {esc(right)}</span>'
        tag = tags.get(kind, "p")
        out.append(f'<{tag} style="{css}">{text}</{tag}>')
    if in_list:
        out.append("</ul>")
    return "<html><body>\n" + "\n".join(out) + "\n</body></html>\n"


# --------------------------------------------------------------------- main

def build(workdir, page="letter"):
    """Build every document whose .txt is present. Returns the file names."""
    voice = lib.parse_voice(lib.read_text(workdir / "voice.md") or "")
    parsed = {}
    text = lib.read_text(workdir / "resume.txt")
    if text is not None:
        parsed["resume"] = parse_resume(text, voice["headings"])
    text = lib.read_text(workdir / "cover_letter.txt")
    if text is not None:
        parsed["cover_letter"] = parse_cover_letter(text)
    if not parsed:
        raise LayoutError("No resume.txt or cover_letter.txt in the working folder.")
    made = []
    for doc, items in parsed.items():
        write_docx(workdir / f"{doc}.docx", docx_parts(doc, items, page))
        (workdir / f"{doc}.html").write_text(to_html(doc, items), encoding="utf-8")
        made += [f"{doc}.docx", f"{doc}.html"]
    return made


def main():
    import json
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workdir", required=True, type=Path)
    ap.add_argument("--page", choices=sorted(PAGES), default="letter")
    a = ap.parse_args()
    try:
        made = build(a.workdir, a.page)
    except LayoutError as e:
        lib.error_exit(str(e), "Fix the text to match shared/draft-layout.md and run this again.")
    print(json.dumps({"built": made, "page": a.page}))


if __name__ == "__main__":
    main()
