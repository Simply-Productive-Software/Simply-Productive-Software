# Layout for the resume and cover letter

This file says how a draft is written so that scripts can turn it into the
claim map and the formatted documents (decisions 035 and 036). It does not
say what a draft contains; `writing-rules.md` does that.

You write plain text only, once. The scripts set every font, size, margin
and rule, so there is no HTML or styling to write. They change no words.

## Marked drafts

Write `resume.marked.txt` and `cover_letter.marked.txt`: the text in the
shapes below, with a tag after each claim.

```
- Cut write-offs 31% with a monthly expiration review. [[F-011]]
Title | Employer    Jun 2021 – Present [[F-001]]
I am applying for the Analyst role. [[target]] I run the monthly reconciliation [[F-014]] and write basic SQL. [[F-031]]
```

| Tag | For |
| --- | --- |
| `[[F-011 F-012]]` | A factual claim, with every fact ID behind it |
| `[[target]]` | The employer or job title being applied to |
| `[[motivation: answers.md, Why this kind of role?]]` | Why the user wants the role, and where that comes from |
| `[[connective]]` | A plain sentence that claims nothing |

- A tag covers the text before it on the same line, back to the previous
  tag. Put it after the punctuation. Keep each stretch under 400 characters.
- All text needs a tag, except the name, contact line, section headings and
  `Location:` lines, and in the letter also the date block and the sign-off.
  The script stops and names any line that has none.

```sh
python3 <this skill's folder>/checks/split_draft.py --workdir <working folder>
```

It writes `resume.txt`, `cover_letter.txt` and `claims.json`. Change the
marked draft and run it again; never edit what it wrote.

## Build

```sh
python3 <this skill's folder>/checks/build_docs.py --workdir <working folder> --page letter
```

Use `--page letter` when `contact.country` in `profile.yaml` is US or CA, or
is blank. Use `--page a4` for other countries.

It writes, for each document whose `.txt` is there:

- `resume.docx`, `cover_letter.docx`: these become the Google Docs.
- `resume.html`, `cover_letter.html`: a fallback for a session that cannot
  upload a `.docx`. It keeps the fonts, headings and order, but Google's
  HTML import gives it 1-inch margins and puts dates beside the role
  instead of at the right edge.

Exit code 2 means the text does not have the shape below. The message says
what to fix. Run it again after every run of `split_draft.py`.

## Resume text

```
Full Name
Headline
email · phone · City, ST · link

Summary
Three or four sentences as one paragraph on one line.

Experience

Title | Employer    Jun 2021 – Present
Location: City, ST
- One bullet per line, however long it is.
- Another bullet.

Title | Employer    Mar 2016 – Aug 2020
Location: City, ST
- A bullet.

Skills
Category label: item, item, item
Category label: item, item

Education & Certifications

School Name    City, ST
Degree or certificate

Certification name, issuer
```

- The first block is the name, the headline (optional), then one contact
  line. A blank line ends it.
- A section heading is alone on its line: Summary, Experience, Skills,
  Education & Certifications, or one that `voice.md` allows.
- A role line is `Title | Employer`, at least four spaces, then the dates.
  Those spaces are what move the dates to the right edge. The dash between
  dates is an en dash with a space on each side.
- `Location:` goes on the line under the role, only if the fact has it.
- A `Skills intro:` line (decision 024) goes directly under the Skills
  heading, before the categories.
- In Education & Certifications, a blank line separates entries. The first
  line of each entry is bold. The rest is normal.
- Never break a paragraph or bullet over several lines.

## Cover letter text

```
Full Name
email · phone · City, ST · link

Month D, YYYY
Employer
Dear Hiring Manager,

First paragraph on one line.

Next paragraph on one line.

Sincerely,
Full Name
```

- The date is the day the letter is drafted, in the order the user's
  country uses. The date, employer and greeting have no blank lines
  between them.
- A blank line separates paragraphs.
- The sign-off and the name are the last two lines, with no blank line
  between them.

## What the script sets

| | Resume | Cover letter |
| --- | --- | --- |
| Font | Old Standard TT | Old Standard TT |
| Body | 10 pt, single spaced | 11 pt, slightly open |
| Name | 14.5 pt bold, centered | 17.5 pt bold, centered |
| Contact line | 10 pt, centered | 10 pt gray, centered, thin rule below |
| Margins | 0.45 in | 0.85 in sides, 0.8 in top and bottom |
| Section headings | 10 pt bold with a thin rule below | none |
| Role line | bold, dates normal weight at the right edge | none |
| Location | italic | none |
| Skills | bold label, then the items, no bullets | none |

Do not try to change these to make a draft fit. If a draft is over the
length in `voice.md`, cut text. There are no tables, columns, text boxes,
images or headers, so application portals can read the text in order.

## Checked on

2026-12-22, with the fictional Marisol Teague drafts: `.docx` uploaded
through the Drive connector, converted to a Google Doc, exported as PDF.
Margins, rules, right-aligned dates and font sizes came through, all fonts
were embedded, and the PDF check passed. The HTML fallback was exported the
same way and read cleanly, with the differences described above.
