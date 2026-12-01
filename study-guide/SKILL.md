---
name: "study-guide"
description: "Build one comprehensive PDF study guide from supplied slides, textbook chapters, lab manuals, code, and notes, using subagents for multiple files or chapters."
---

# Study Guide

Turn all supplied material into one standalone PDF reference with full-context
coverage and the pdfcn theme. There are no mode or theme choices. The guide opens
with a contents table, followed directly by topics. The shared renderer owns layout,
mathematics, numbering and PDF checks; the agent writes content and figure assets.

## One `work/` folder

Create `work/` in the current working directory and do everything inside it:
source extracts, chapter YAML, manifests, figure assets, contact sheets, coverage
records, build directories and the rendered guide. Nothing of the job sits beside
that folder, and another guide in the same directory reuses `work/` rather than
creating a second workspace folder.

```bash
mkdir -p work/assets
python build.py work/guide.yaml    # -> work/guide.pdf, work/guide.build/
```

`build.py` writes the PDF beside its content file and the build directory beside
that PDF, so a content file inside `work/` keeps both there. The finished guide is
the only file that leaves: once it passes verification, move it to the current
working directory under a descriptive filename and leave the working copies
behind.

```bash
mv work/guide.pdf "Demand and Supply - Study Guide.pdf"
```

## Start from the supplied material

Invoking this skill with files is enough: begin harvesting and produce one
comprehensive guide covering all supplied material. Do not ask the user to choose
a mode, theme, output grouping or confirm these defaults. Use source already
supplied in the conversation (attachments, pasted material, paths or links);
do not ask for it again. If no source was supplied, ask the user to attach, paste
or identify the material, then wait for it
before harvesting or drafting. Request attachments in ordinary chat when the
harness's input tool accepts text only; do not pretend it can receive file
uploads. Ask a later source-dependent clarification only when inspection reveals
an ambiguity that materially blocks the guide.

Explicit user instructions override the default scope and output grouping. For
example, make separate chapter PDFs when requested, or make a separate guide for
one named chapter and combine the remaining material into one guide. Internal
chapter delegation does not imply separate deliverables. Honour a requested
subset or different treatment without introducing a mode selector.

## Full-context content

Write concise, textbook-style answers organised by topic. Cover the examinable
essentials in the requested scope: the definition, important principles,
conditions, formulas and units, plus the steps or examples needed to understand
and apply them. Keep the terminology and distinctions a learner needs to answer
accurately. Use connected explanation where it helps, without exhaustive textbook
detail, repeated definitions or filler.

**Theory subjects.** For a mostly theoretical subject, explain each concept in
plain, connected language while keeping every keyword, key term and technical
phrase the examiner expects. Simplify the sentence structure and the reasoning,
never the vocabulary: the learner must be able to restate the answer in their own
words and still use the terms that earn marks. Do not replace a keyword with a
loose everyday synonym, and do not drop one to make a sentence flow. Say what the
concept is, why it holds or what it assumes, and where it applies, in short
paragraphs or `theory` points.

Code, algorithms, equations, diagrams and worked examples belong naturally where
the source contains them or the concept needs them. There is no separate code
guide, question-bank mode, forced function inventory or mandatory complexity line.

## Harvest and organise

Read every relevant source element, including tables, slide text boxes, formulas
and image-only pages. Inspect examinable figures visually; text extraction alone
does not establish coverage. Preserve source order and meaning where they matter,
especially algorithm steps, code behaviour and definitions.

Keep an inventory in `work/` mapping topics and figures to source locations and
output sections. Check coverage across every supplied file, consolidate repeated
explanations without losing distinct concepts or examples, and record any explicit
scope exclusions or unreadable material. Do not silently omit topics for brevity.
The PDF itself is source-neutral: no author/student details, course codes,
copied experiment identifiers or source
citations unless the learner explicitly asks for them. Its own chapter and topic
numbers are navigation and are allowed.

All guides begin with **contents, then topics**. Do not add a cover, terminal card,
preliminary guide, paper pattern, checklist, board-selection prompt, exam-answer
frame, question/answer label, likely-question star, or printed instructions on
how to write an answer. Do not print generic readiness claims. Genuine content
headings and concise, content-specific notes are useful; boilerplate is not.

### Figure policy

Reuse existing SVG or raster diagrams and keep their content, colours, labels, and
proportions intact. Use short, concept-specific `h3` headings to
introduce a mechanism or example when it helps the reader follow a topic.

Check the smallest labels in the final PDF. Report missing or unrecoverable
figures rather than claiming coverage. Figure-generation code is allowed;
per-guide PDF generator scripts are not. Use the shared `fig`, `table`,
`math` and other semantic blocks instead of exchanging arbitrary chapter HTML.

### Labels that cannot overlap

Prevent collisions by reserving space, not by shrinking text after the fact. Put
axis titles in the margins, tick labels outside the axis, legends and keys in
their own band, and callouts in a clear column; keep graphics inside the plot
area and keep about 1% of the width clear between text and any stroke. End a
leader line or curve 6-10 units before its label, or give the label a white halo
(`paint-order="stroke" stroke="#fff" stroke-width="3"`). Keep labels at 10px or
more in a 720-unit figure that prints at 180mm (12px for body labels), and keep
text at least 6 units inside the viewBox edge. Full rules:
[CONTENT-FORMAT.md](CONTENT-FORMAT.md#draw-figures-so-labels-cannot-collide).

One command checks this: `python build.py work/guide.yaml --figures` (or a chapter
file, or an asset directory) renders every SVG at print size in the guide's own
PDF engine and reports label overlap, clipped text, unreadable type and lines
crossing labels. It also writes one contact-sheet PNG with all figures
(`!n` marks n errors). Fix the reported problems, rerun until clean, view the
sheet once for what geometry cannot judge, and zoom into an individual figure
only when the sheet flags it. The numeric check also runs on every normal build.
Never deliver a figure that has not passed both the numeric check and one sheet
pass. Keep the loop fast: one render and one image check all figures, so do not
re-check figures one at a time or draft each figure before knowing its labels fit.
When one agent drew every figure, it may give the final sheet to a fresh verifier
subagent for an independent eye pass; the verifier reports defects, it does not
redraw.

## Delegate chapter work

Use subagents whenever multiple source files are supplied, for a multi-chapter
guide, or for multiple explicitly requested guides. Group related files and
overlapping material into coherent chapter assignments rather than making one
guide per file. A single-file, single-chapter job does not need artificial splits.

1. The main agent inventories every source and defines scope, chapter boundaries,
   terminology, figure conventions and the requested deliverable grouping. Default
   to one guide containing all material; give workers the relevant source locations
   and enough surrounding context to preserve dependencies between chapters.
2. Assign one substantial chapter or two short related chapters per worker. Give
   each worker exclusive ownership of its chapter YAML, assets and coverage record
   under `work/`. Tell workers they share the workspace, must keep every file they
   create inside `work/`, and must not overwrite other chapters or edit global
   renderer/styles. Each worker runs `python build.py <chapter> --figures`, fixes
   every reported label problem and views its own contact sheet before returning.
   Workers return content, figures, unresolved issues and relevant
   numerical/code validation; they do not make final contents or PDFs.
3. Run workers in waves within available slots. Avoid nested guide/chapter fan-out.
   The main agent checks accuracy, coverage and figure fidelity, resolves
   overlaps and cross-references, then compiles one canonical YAML file per guide.
4. Render and inspect the complete PDF, so contents, pagination and numbering are
   global. Run `python build.py work/guide.yaml --figures` once on the canonical
   guide and view the combined sheet; this is the only cross-chapter figure pass.
   Do not concatenate independently styled chapter PDFs.

If delegation is unavailable, disclose the limitation and continue the same
chapter workflow serially; never claim subagents ran when they did not.

## Write, assemble and build

The schema and practical examples are in [CONTENT-FORMAT.md](CONTENT-FORMAT.md).
Use only the content primitives the renderer supports: `p`, `pts`, `h2`, `h3`,
`theory`, `math`, `fig`, `table`, `note`, `tip`, `work`, `code`, and `algo`.
They are building blocks, not separate guide modes.

```bash
python build.py --example work/guide.yaml
python build.py work/guide.yaml
```

For chapter workers, put the chapter paths in a manifest under `work/` and
assemble first:

```bash
python assemble.py work/manifest.yaml -o work/guide.yaml
python build.py work/guide.yaml
```

Write prose that carries a definition, condition, distinction or explanation;
remove sentences that add no information. Use `pts` for short pointers and
`theory` for related paragraphs/points. Display equations belong in `math`;
short inline mathematics can use `$…$`. Highlight meaningful terms with `**…**`.

Use real code when source code or the concept needs it. Check syntax and run
examples when an appropriate runtime exists; report any unverified code. Do not
turn a topic into an automatic function-by-function inventory. State complexity
only where useful. Preserve an algorithm's meaningful steps and order without
adding artificial Start/Stop bookends.

No content-mode setting is needed. Old `mode`/`type`/`depth` keys and
`--mode`/`--type`/`--depth` flags are rejected rather than silently mapped. Migrate
by deleting those settings, ensuring full-context coverage, and replacing removed
question-bank/function/exam blocks with the supported primitives.

## Verify and deliver

Read build diagnostics, fix the content or shared renderer, and rebuild. Do not
hand-edit generated HTML/CSS. Retain delivery checks and visually inspect rendered
pages, including chapter transitions, equations, tables, code and figures.

- Contents links and printed page numbers reach the right topics; contents is the
  first material in the guide.
- The guide covers all supplied material within the user's explicit scope, with
  clear explanations and no false completeness or exam-likelihood claims.
- Figures preserve their technical meaning and have readable labels. The figure
  check reports no errors or warnings, the contact sheet was viewed, and there is
  no clipping, overflow, raw markup or missing asset.
- Topic headings stay with their content; long blocks flow without large avoidable
  gaps. Naturally short contents and final pages are acceptable.
- Each logical table has one header per page. Keep all rows in one `table` block
  and let the renderer repeat the header when the table continues on a new page.
- The pdfcn theme's type scale, blue topic numbers and gray heading bands are intact.
- No obsolete guide-type, question-bank, exam-frame or preliminary-page machinery
  appears in the PDF. Genuine content-specific note titles remain allowed.

Deliver the PDF from the current working directory — moved out of `work/`, with
nothing else copied alongside it — under a descriptive filename. State material
verification limits truthfully and keep the coverage record in `work/`
for follow-up topics.
