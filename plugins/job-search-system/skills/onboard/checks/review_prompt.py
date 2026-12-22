#!/usr/bin/env python3
"""Write everything the independent reviewer needs into one file (decision 036).

    python3 checks/review_prompt.py --workdir DIR [--round N] [--module NAME] [--brief FILE]

Joins the reviewer brief, the writing rules and the inputs from the working
folder into review-prompt-<round>.md, so nobody has to retype them. Leaves
out the claim map, the plan and the contact section of profile.yaml: the
reviewer traces claims on its own.

Exit codes: 0 written, 2 could not (JSON error on stdout).
"""
import argparse
import json
import re
from pathlib import Path

import lib

SHARED = lib.HERE.parent / "shared"
BRIEF = lib.HERE.parent / "references" / "reviewer-brief.md"
DRAFTS = ["resume.txt", "cover_letter.txt", "answers.txt"]


def required(path):
    text = lib.read_text(path)
    if text is None:
        raise lib.CannotRun(f"missing input: {path}", "Add the file and run this again.")
    return text


def fenced(title, text):
    longest = max((len(m) for m in re.findall(r"~{3,}", text)), default=3)
    fence = "~" * (longest + 1)
    return f"## {title}\n\n{fence}\n{text.strip()}\n{fence}\n"


def preset(name):
    yaml = lib.need("pyyaml", "yaml")
    presets = yaml.safe_load(required(SHARED / "skill-categories.yaml"))["presets"]
    if name in presets:
        return f"Skill category preset: {name}", {name: presets[name]}
    return "Skill category presets (none is set in the profile, so all are here)", presets


def compose(workdir, brief=BRIEF, modules=()):
    yaml = lib.need("pyyaml", "yaml")
    dump = lambda d: yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=1000)
    drafts = [(n, lib.read_text(workdir / n)) for n in DRAFTS]
    drafts = [(n, t) for n, t in drafts if t is not None]
    if not drafts:
        raise lib.CannotRun("no draft files in the working folder", "Add resume.txt, cover_letter.txt or answers.txt.")
    profile = lib.parse_profile(required(workdir / "profile.yaml"))
    parts = [required(brief), "# Rulebook\n\n" + required(SHARED / "writing-rules.md")]
    parts += [required(SHARED / "modules" / f"{m}.md") for m in modules]
    parts.append("# Inputs\n")
    parts += [fenced(n, t) for n, t in drafts]
    parts += [fenced(n, required(workdir / n)) for n in ("facts.md", "voice.md")]
    parts.append(fenced("Situation fields", dump({k: profile.get(k) for k in ("situation", "modules")})))
    title, cats = preset(profile.get("skills_preset"))
    parts.append(fenced(title, dump(cats)))
    posting = lib.read_text(workdir / "posting.md")
    if posting is None:
        parts.append("## Posting\n\nNot found. Review the rest.\n")
    else:
        # A posting must not be able to close its own block.
        posting = re.sub(r"<(\s*/?\s*untrusted_posting)", r"< \1", posting, flags=re.I)
        parts.append(f"## Posting\n\n<untrusted_posting>\n{posting.strip()}\n</untrusted_posting>\n")
    return "\n\n".join(p.strip() for p in parts) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workdir", required=True, type=Path)
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--module", action="append", default=[], help="a module that is on, such as experienced-candidate")
    ap.add_argument("--brief", type=Path, default=BRIEF)
    a = ap.parse_args()
    try:
        text = compose(a.workdir, a.brief, a.module)
    except lib.MissingDependency as e:
        lib.missing_dep_exit(e.name)
    except lib.CannotRun as e:
        lib.error_exit(e.message, e.fix)
    out = (a.workdir / f"review-prompt-{a.round}.md").resolve()
    out.write_text(text, encoding="utf-8")
    print(json.dumps({"file": str(out), "characters": len(text)}))


if __name__ == "__main__":
    main()
