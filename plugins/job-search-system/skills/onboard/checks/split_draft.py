#!/usr/bin/env python3
"""Make the draft text and the claim map from one marked draft (decision 036).

    python3 checks/split_draft.py --workdir DIR

Reads resume.marked.txt, cover_letter.marked.txt and answers.marked.txt (any
may be missing). A marked draft is the draft text with a tag after each claim:

    - Cut write-offs 31% with a monthly review. [[F-011]]

For each one it writes the clean text (resume.txt and so on) and puts the
claims in claims.json, in the shape of shared/schemas/claim-map.json.
shared/draft-layout.md describes the tags. No other word is changed.

Exit codes: 0 written, 2 could not (JSON error on stdout, nothing written).
"""
import argparse
import json
import re
from pathlib import Path

import lib
import validate
from build_docs import blocks
from checkers import OTHER_HEADINGS, ROLE_HEADINGS, SKILLS_HEADINGS, _heading_key

MAX_CLAIM = 400  # as in claim-map.json
DOCS = ["resume", "cover_letter", "answers"]
TAG = re.compile(r"[ \t]*\[\[([^\[\]]*)\]\]")
FACT_IDS = re.compile(r"F-\d{3,}(?:[\s,]+F-\d{3,})*")


class MarkError(Exception):
    pass


def parse_tag(body, where):
    body = body.strip()
    if FACT_IDS.fullmatch(body):
        return {"kind": "fact", "fact_ids": re.findall(r"F-\d{3,}", body)}
    kind, _, note = (p.strip() for p in body.partition(":"))
    if kind in ("target", "connective") and not note:
        return {"kind": kind, "fact_ids": []}
    if kind == "motivation" and note:
        return {"kind": kind, "fact_ids": [], "source_note": note}
    raise MarkError(f"{where}: [[{body}]] is not a tag. Use fact IDs, target, connective, "
                    "or motivation: <where it comes from>.")


def split_line(line, where):
    """Return (clean line, claims, text left after the last tag)."""
    claims, clean, pos = [], "", 0
    for m in TAG.finditer(line):
        part = line[pos:m.start()]
        text = re.sub(r"^[-*\u2022]\s+", "", part.strip()) if pos == 0 else part.strip()
        if not text:
            raise MarkError(f"{where}: a tag has no text before it: {line.strip()[:80]}")
        if len(text) > MAX_CLAIM:
            raise MarkError(f"{where}: a claim is over {MAX_CLAIM} characters. Put a tag earlier in it: {text[:80]}")
        claims.append({"text": text, **parse_tag(m.group(1), where)})
        clean += part
        pos = m.end()
    rest = line[pos:]
    clean += rest
    if "[[" in clean or "]]" in clean:
        raise MarkError(f"{where}: a tag is not closed: {line.strip()[:80]}")
    return clean.rstrip(), claims, rest.strip()


def exempt_lines(doc, text, extra_headings):
    """Lines that need no tag: contact details, headings, locations, and the
    letter's date, greeting and sign-off. The code checks cover those."""
    bl = blocks(TAG.sub("", text))
    if not bl:
        raise MarkError(f"{doc}.marked.txt is empty.")
    if doc == "cover_letter":
        return {ln for b in (bl[0], *bl[1:2], bl[-1]) for ln in b}
    known = ROLE_HEADINGS | OTHER_HEADINGS | SKILLS_HEADINGS | {_heading_key(h) for h in extra_headings}
    return {bl[0][0], bl[0][-1]} | {ln for b in bl for ln in b
                                    if _heading_key(ln) in known or ln.lower().startswith("location:")}


def split(doc, text, extra_headings=()):
    exempt = exempt_lines(doc, text, extra_headings)
    lines, claims, untagged = [], [], []
    for n, line in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        clean, found, rest = split_line(line, f"{doc}.marked.txt line {n}")
        lines.append(clean)
        claims += found
        # Answers hold questions as well as claims, so they are not held to this.
        if rest and doc != "answers" and clean.strip() not in exempt:
            untagged.append(f"line {n}: {rest[:80]}")
    if untagged:
        raise MarkError(f"{doc}.marked.txt has text with no tag after it. " + "; ".join(untagged))
    return "\n".join(lines).strip("\n") + "\n", claims


def run(workdir):
    voice = lib.parse_voice(lib.read_text(workdir / "voice.md") or "")
    texts, made = {}, {}
    for doc in DOCS:
        marked = lib.read_text(workdir / f"{doc}.marked.txt")
        if marked is not None:
            texts[doc], made[doc] = split(doc, marked, voice["headings"])
    if not texts:
        raise MarkError("No resume.marked.txt, cover_letter.marked.txt or answers.marked.txt in the working folder.")
    old = lib.read_json(workdir / "claims.json") or {}
    lead = lib.read_json(workdir / "lead.json") or {}
    kept = {d["document"]: d["claims"] for d in old.get("documents", [])}
    kept.update(made)
    claims = {"schema_version": 1, "lead_id": lead.get("lead_id") or old.get("lead_id"),
              "documents": [{"document": d, "claims": kept[d]} for d in DOCS if d in kept]}
    errors = validate.validate("claim-map", claims)
    if errors:
        raise MarkError("The claims do not fit the claim map: " + "; ".join(e[:300] for e in errors[:3]))
    for doc, text in texts.items():
        (workdir / f"{doc}.txt").write_text(text, encoding="utf-8")
    (workdir / "claims.json").write_text(json.dumps(claims, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"written": [f"{d}.txt" for d in texts] + ["claims.json"],
            "claims": {d: len(c) for d, c in made.items()}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workdir", required=True, type=Path)
    a = ap.parse_args()
    try:
        print(json.dumps(run(a.workdir)))
    except MarkError as e:
        lib.error_exit(str(e), "Fix the marked draft (shared/draft-layout.md) and run this again.")
    except lib.MissingDependency as e:
        lib.missing_dep_exit(e.name)
    except lib.CannotRun as e:
        lib.error_exit(e.message, e.fix)


if __name__ == "__main__":
    main()
