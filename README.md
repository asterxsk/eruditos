# Eruditos

**A skills library for AI coding agents — interactive tutoring, print-ready study guides, and finished assignments.**

[![Skills: 3](https://img.shields.io/badge/skills-3-FF8A5C)](#whats-inside)

Built on the [skills](https://skills.sh) CLI from [vercel-labs/skills](https://github.com/vercel-labs/skills).

```bash
npx skills add asterxsk/eruditos --skill study-guide --skill professor --skill assign-to-ai -g -y
```

That installs all three skills to your user directory. Add `--agent claude-code codex ...` to target specific agents, or drop `-g` to install into the current project.

One at a time:

```bash
npx skills add asterxsk/eruditos --skill study-guide   -g -y
npx skills add asterxsk/eruditos --skill professor     -g -y
npx skills add asterxsk/eruditos --skill assign-to-ai  -g -y
```

Restart your agent afterwards so it picks up the new skills.

---

## What's inside

Two skills that share the same subject: turning source material into durable learning.

| Skill | Role |
|---|---|
| **study-guide** | Combines supplied material into one comprehensive pdfcn PDF reference, with concise textbook-style topic explanations. |
| **professor** | Teaches interactively in chat, drilling the hardest questions from the learner's own material, and keeps a persistent Markdown progress tracker across compaction and new sessions. |
| **assign-to-ai** | Completes a written assignment in the learner's own Word document: writes the code, runs it in the app they name, screenshots the run, crops to the output, and pastes each answer in under `Code:` and `Output:` headings. |

They complement each other. `study-guide` produces a document to revise from; `professor` runs the revision — asking the questions, not just listing them. `assign-to-ai` is the odd one out: it does the work rather than teaching it, so reach for the other two when the goal is understanding rather than a submitted file.

### study-guide

A standalone reference builder. The agent harvests the source material (`.pptx`, `.docx`, `.pdf`, images, pasted text), then writes **one YAML content file** and calls the tool:

```bash
python study-guide/build.py work/guide.yaml
```

`build.py` owns theme assets, semantic blocks, LaTeX-to-SVG maths, global contents,
the WeasyPrint render and delivery checks. `CONTENT-FORMAT.md` documents the schema;
`build.py --example work/guide.yaml` writes a sample.

Invoke the skill and supply the files to begin. It always writes full-context
explanations covering all supplied material: definitions, important principles,
conditions and formulas, with needed steps or examples and no filler. There are
no mode or theme questions. If no source was supplied, it asks for the material.
The default output is one combined study guide. Explicit requests can change the
scope or grouping, including separate chapter guides or one separate chapter and
the rest combined.

Code, figures and algorithms appear where the source or concept needs them;
there is no separate question-bank or function-inventory guide type.
pdfcn is the single theme: light sans-serif pages, blue topic numbers on pale gray
heading bands, plain prose and lightly shaded worked examples. Every guide opens
with contents, then topics, without covers, preliminary guides or exam frames.
`build.py --figures` renders every figure at print size, reports label overlap,
clipped text, unreadable type and lines crossing labels, and writes one contact
sheet for a single eye pass. No author names, course codes, or source citations
reach the finished guide.

For multiple source files or a multi-chapter guide, subagents draft one substantial
chapter or two short related chapters each, with separate YAML and figure assets.
The main agent reviews their work, assembles the content, and renders one globally
paginated PDF:

```bash
python study-guide/assemble.py work/manifest.yaml -o work/guide.yaml
python study-guide/build.py work/guide.yaml
```

See [the content format](study-guide/CONTENT-FORMAT.md) for the manifest and block
schema.

### professor

A tutoring loop, not a study guide generator. It reads the course folder and an existing `learning-progress.md` tracker before resuming, records the exact scope and watched exclusions, then asks a configurable number of the hardest questions per topic — recommending 2–5. Progress is written back to the tracker so a new chat or a context compaction does not lose where the lesson stopped. Exposure is never treated as mastery.

### assign-to-ai

Takes a lab manual, question sheet, or worksheet and fills it in. It asks four things up front — which app and language (VS Code in C, RStudio in R, a Matplotlib script, anything), which document and which questions, whether the screenshot should be cropped to the output pane, and anything else specific — then asks the learner to **close the file in Word** before it writes, because an open document is locked and edits will not land.

From there it reads the document, writes one beginner-level source file per question, and runs each one in the app the learner named. Screenshots are taken through `capture_app.py`, which verifies the target window actually holds focus before sending a single keystroke and aborts with `FOCUSFAIL` otherwise — blind `SendKeys` lands in whatever window is focused, which is how you end up typing into your own terminal. Each screenshot is then cropped down to the output text alone: no tab bar, no editor, no status bar.

`docx_code_inserter.py` pastes the result into the document. Every block is inserted *after* a paragraph the learner wrote — nothing existing is rewritten — and the document is backed up first. Code renders on a dark `#181818` background in Courier New with syntax highlighting (C, Python, R, or plain); body text stays Times New Roman 12.

It finishes by asking whether the result meets the learner's standard, then deletes the working files: screenshots, crops, binaries, `in.txt`, and backups. Source files and the document stay.

Requires `python-docx` and `Pillow`. The screenshot step is Windows-only; elsewhere the skill falls back to the platform's own capture tool, keeping the same focus check.

## Manual install

A skill is just a folder with a `SKILL.md`. Clone and copy the ones you want:

```bash
git clone --depth 1 https://github.com/asterxsk/eruditos
cp -r eruditos/study-guide  ~/.claude/skills/study-guide
cp -r eruditos/professor    ~/.claude/skills/professor
cp -r eruditos/assign-to-ai ~/.claude/skills/assign-to-ai
```

## Repository layout

```text
study-guide/
├── SKILL.md            the skill instructions
├── CONTENT-FORMAT.md   the content-file schema build.py accepts
├── build.py            content file in, checked PDF out
├── assemble.py         chapter files to one canonical content file
├── AGENTS.md           notes for agents working on the skill
├── docs/
├── theme.py            pdfcn tokens, page geometry, fonts and @page rules
├── base.css            the static stylesheet theme.py emits ahead of its tokens
├── fonts/              bundled woff2: Guide Sans (Lato) and DejaVu Sans Mono
└── ...
professor/
├── SKILL.md
├── agents/
└── assets/             learning-progress template
assign-to-ai/
├── SKILL.md            the skill instructions
└── scripts/
    ├── docx_code_inserter.py   Code:/Output: blocks + syntax highlighting
    ├── capture_app.py          run in the named app, screenshot it
    └── cleanup.py              dry-run cleanup of working files
```

## License

Not yet specified.
