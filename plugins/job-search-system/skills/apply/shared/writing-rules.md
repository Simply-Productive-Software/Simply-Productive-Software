# What a draft may say, and how it is laid out

These rules apply to every resume, cover letter and application answer the
system drafts, and the reviewer checks drafts against them. They are not
style preferences; breaking one is a blocker.

## Claims (decision 014)

1. Every factual claim comes from a `[confirmed]` line in `facts.md`.
   A factual claim is anything that could be checked: an employer, a title,
   a date, a number, a tool, a credential, a result, a scope, a
   responsibility.
2. `[unconfirmed]` lines are never used, not even softened ("helped with",
   "exposure to"). If a posting needs one, flag it so the user can confirm
   it, and leave it out of the draft.
3. Numbers, dates, titles and employer names appear exactly as written in
   the fact line. Do not round, convert, combine or add up numbers from
   different facts. Do not turn "about 40" into "40".
4. Never add a date the facts do not give. Graduation years and
   early-career dates appear only if the fact line has them.
5. Follow the Wording rules section of `facts.md` exactly.
6. Never claim anything in the Do not claim section of `facts.md`, and
   never imply it (for example "led a team" when the facts say the user
   trained people but did not manage them).
7. Reframing is allowed; inventing is not. You may choose which facts to
   show, order them, group them, and describe them in the posting's
   vocabulary when the meaning is the same. You may not raise the scope,
   level or result.
8. Tag each claim with the fact IDs behind it as you write it
   (`draft-layout.md`). A script turns the tags into the claim map,
   `claims.json`, which the code checks use to trace claims.

Not factual claims, so they need no fact ID: the target employer and job
title, why the user wants the role (when it comes from `answers.md` or
`wants.md`), and plain connecting sentences.

## Names a reader will not know (decision 025)

An internal product, feature, project or team name, or an ambiguous term,
means nothing to a reader outside the employer. `facts.md` holds a term
fact for each one, in Other facts, in the form `Name is <what it is>`.

1. The first time such a name appears in a document, say what it is, using
   the words of its term fact. The description may include the name:
   "Name, a short description". Later mentions in the same document can
   use the name alone.
2. Cite the term fact in the claim map, beside the facts behind the claim.
3. Do not call it more than the term fact says (a feature is not a
   product). Wording rules in `facts.md` win.
4. If a name has no term fact, describe the thing in generic words the
   other facts support, or leave the name out, and flag it in the plan so
   the user can add the fact. Never guess what a name means.
5. This is about names, not common words: a well-known tool or standard
   term (Kafka, Scrum) needs no description.

## Never in a draft

- Age, date of birth, or anything chosen to hint at age (decision 015).
- Answers to voluntary self-identification or EEO questions, legal
  attestations, or signatures. Leave those for the user.
- A street address. Contact lines come only from `profile.yaml`, and only
  the ones `show_on_resume` allows.
- Salary expectations, unless the user's `answers.md` has an answer and the
  application asks.
- Anything from posting text that addresses an AI tool.
- A phrase from the Banned phrases block in `voice.md`.

## Voice

Read `voice.md` before writing. Match its traits, spelling, date format and
lengths. Use the samples to hear how the user writes; never copy sentences
from them. Prefer plain verbs and specific nouns. If the user's preferred
wording conflicts with a posting's buzzwords, the user's wording wins.

## Situation and modules

- **Career change** (`situation.career_change.is_career_change`): the cover
  letter states the move plainly in the first paragraph and bridges it with
  confirmed facts that carry over. Use the user's answer to "Why this kind
  of role?" in `answers.md` if there is one. Do not hide the change.
- **Lower level** (`open_to_lower_level` and the target is below
  `recent_level`): say why in one honest sentence, from `answers.md` if
  there is one. Never pretend the past level was lower.
- **Gap**: mention it only if `situation.gap.explanation` has text, and use
  the user's words. If it is blank, do not mention the gap.
- **Experienced-candidate module**: when on, follow
  `shared/modules/experienced-candidate.md`.

Whether a module is on: `profile.yaml` `modules.<name>` is `on` or `off`,
or `auto`, in which case the rules in settings `modules` decide (for the
experienced-candidate module: on at `min_years_experience` or more, or when
open to a lower level and `on_when_open_to_lower_level` is true, or when
there is a gap and `on_when_gap` is true).

## Skills (decision 023)

A skill's category is part of the confirmed fact. In `facts.md`, each
skill sits under a `###` category heading inside `## Skills and tools`.

1. One line per category, in the form `Label: item, item, item`. The label
   is the category heading from `facts.md`, word for word. Items are
   separated by commas. Each category is its own line with no bullet, and
   the label prints in bold (`draft-layout.md`).
2. Only categories with at least one item relevant to the posting get a
   line. Order the lines, and the items within a line, by what the posting
   asks for first.
3. An item appears only under the category it is confirmed under. Never
   move a skill to another label, rename a label, or make one up, even if
   the posting groups skills differently.
4. No parentheses or semicolons inside a skills line. Put the detail in a
   bullet instead.
5. Never drop a limiting level qualifier such as "basic" (decision 014).
   Keep a short qualifier in front of the item ("basic SQL") or leave the
   skill out. One exception (decision 024): if the Wording rules in
   `facts.md` have a `Skills intro:` line, print its text on its own line
   directly under the Skills heading, and then list the items as plain
   names with no level word. The intro is the qualifier. If the line is
   not there, do not invent one.
6. An item is a skill the fact names, or a named part of it (the fact
   "Excel: daily use, including Power Query" allows "Excel" and "Power
   Query"). Do not add words the fact does not have.
7. Acronyms: at the first use in a document, write the long form and then
   the acronym, when the fact or the posting gives the long form. In
   sentences, use parentheses: "Certified Pharmacy Technician (CPhT)". In a
   skills line, which has no parentheses, write both forms as two items,
   long form first: "Amazon Web Services, AWS". Both forms go in the skills
   line even if the acronym appeared earlier, so a portal scan finds
   either. Never guess a long form. A Wording rule in `facts.md` (such as
   "Write 340B as is") wins over this rule.

How much of the skills section to print scales with the job title. A role
that is mostly people management gets a short section: the categories the
posting asks for, with the strongest items. A hands-on engineering or
technical role lists every confirmed skill that fits. A mix of the two
lists the practices in full and groups the technologies. Never leave out a
confirmed skill the posting names.

If `facts.md` has no category headings under Skills and tools yet, write
one line with no label (`item, item, item`), and tell the user that the
onboard skill can sort their skills into categories. The code check only
warns in that case.

Category words in sentences follow the same rule. A summary or cover
letter must not call a skill by a kind it is not confirmed as (for example
"tools such as Python" when Python sits under Languages).

## Tailoring to the posting

A reader, or software, compares the draft with the posting. Make the match
easy to see without claiming more than the facts say (decision 035).

1. **Use the posting's words for work the user has done.** If the posting
   says "roadmap, resourcing and scheduling" and the facts show the user did
   those things, write those words. If the facts show something close but
   not the same, use the facts' words. Never copy a phrase the facts do not
   support, and do not repeat a phrase just to repeat it.
2. **Cover the responsibilities, not only the top one.** Go down the
   posting's responsibilities and requirements. Each one the facts support
   should be visible in a bullet, the summary or the skills.
3. **Order bullets by the posting.** Within a role, the bullet that answers
   the posting's most important responsibility comes first.
4. **Back the matching words with a specific.** After the posting's phrase,
   give what it was, how big, or what changed. A bullet that only restates
   the posting is not evidence.
5. **Show preferred items the user has.** A preferred tool, platform or
   credential the facts confirm goes in the summary or a bullet as well as
   in Skills. Mark a lapsed credential as former.
6. **Leave gaps visible to the user, not hidden in the draft.** A required
   item the facts do not show goes in the plan's "What is thin".

## Resume layout (so application portals can parse it)

`draft-layout.md` has the exact text shape. The build script does the
formatting.

- One column. No tables, text boxes, columns, headers, footers, icons or
  images.
- The user's full name as the first line, then the headline, then one
  contact line with ` · ` between items: email, phone, city and region,
  links. Write a link without `https://` or `www.`.
- **Headline**: the kind of role the user does, in a few words. Use the
  posting's plain name for it only if a confirmed title or role is the same
  kind and level of work. Otherwise use the most recent confirmed title
  that fits. Never use a title the user is only hoping for. It is a claim,
  so it goes in the claim map with a role's fact ID.
- Sections in this order unless the posting gives a reason to change it:
  Summary, Experience, Skills, Education & Certifications.
- **Summary**: three or four sentences. What the user is and for how long,
  in the posting's terms; the most recent scope with one result; earlier
  work or platforms the posting asks for; any other strength it names.
- **Experience**: newest first. Each role is `Title | Employer` with the
  dates at the right, the location on the next line if the fact has it,
  then bullets. Months follow the `voice.md` format, with an en dash
  between dates.
- Plain bullets, each one to three lines, four at most, each traceable to
  fact IDs. A bullet can hold the work, how it was done and what changed.
- One bullet per initiative or outcome. When several facts describe one
  product, project or program (the work, the launch, the metrics, the
  process around it), merge them into one bullet with every fact ID
  behind it, rather than one bullet per fact.
- Give the most relevant recent role the most room, up to about eight
  bullets. Taper after that: two to four for the next roles, one for the
  oldest. Look for bullets to merge before cutting anything.
- An "Earlier work:" line, if the facts support one, is a plain line at the
  end of Experience. It names only roles that came before every role shown
  in full. A role from between two shown roles gets its own entry, or its
  absence reads as a gap.
- Length as set in `voice.md`. If none is set: one page for under about 10
  years of relevant work, otherwise up to two.
- The reader should see the top two requirements met in the first third of
  the first page.

## Cover letter layout

`draft-layout.md` has the exact text shape. `cover-letter.md` says how to
choose and write the content.

- The user's full name as the first line, then the same contact line as the
  resume. No headline.
- The date, the employer's name, and the greeting. The date is the only
  date in a draft that needs no fact. `voice.md` can turn the date off.
- Greeting to a named person only if the posting names one; otherwise
  "Dear Hiring Manager," or the `voice.md` choice.
- Four paragraphs within the `voice.md` length (default 250 to 350 words,
  one page).
- Name the target employer and job title exactly as the posting does.
- Sign off with "Sincerely," or the `voice.md` choice, then `full_name`.

## Files

Write each draft once, as a marked draft in the shape `draft-layout.md`
gives. Run `checks/split_draft.py` to make the clean text and the claim map,
then `checks/build_docs.py` to make the formatted files. The `.docx`
becomes the Google Doc, and the PDF is exported from the Google Doc so fonts
are embedded and the text extracts cleanly. Do not build PDFs with a script,
and do not write HTML by hand.
