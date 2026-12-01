# Working in this repo

This repo holds the `study-guide` agent skill.

## Agent skills

### Issue tracker

Issues live as local markdown files under `.scratch/<feature-slug>/`. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root, when they exist.

### Skills

Wayfinder maps live at `.scratch/<effort>/map.md` with child tickets in
`.scratch/<effort>/issues/NN-<slug>.md`. That convention is defined in
`docs/agents/issue-tracker.md` under "Wayfinding operations".

## The build tool

`build.py` is the product, not a helper. A guide is a YAML content file with
no mode setting; the tool renders it and checks the PDF. `--figures` is the
figure pass: it renders every SVG at print size in the same engine, reports
label overlap, clipped text, unreadable type and lines crossing labels, and
writes a contact sheet PNG for the eye check. Guides always use full-context,
concise textbook-style topic explanations; pdfcn is the only theme.
No modes, guide types or separate depth setting remain. Anything
a guide needs belongs in `build.py` or `base.css`, and anything a content author needs
to know belongs in `CONTENT-FORMAT.md`. Do not reintroduce per-guide generator
scripts: if a block is rendered differently for one guide, that is a missing option
in `build.py`.

Every guide job runs in one `work/` folder in the current working directory:
source extracts, content files, assets, build directories and the rendered PDF all
stay inside it, and only the verified final PDF is moved out to that directory.
Keep the flags and the docs aligned with that layout.

`theme.py` and `base.css` are the source of truth for appearance. `theme.py`
emits the pdfcn tokens, page geometry, font faces and @page rules into the
build's `theme.css` and copies `fonts/`; `base.css` is the static stylesheet that
follows those tokens. There is one theme, no picker, no grain and no presets.
The guide starts with contents, followed directly by topics. No covers,
preliminary guides, question-bank labels, exam frames or boilerplate instructions.
pdfcn is the light sans-serif theme with blue topic numbers, a pale gray topic
band, plain prose and lightly shaded worked examples. It retains supplied artwork.

`assemble.py` combines ordered worker chapter YAML files into the one canonical
input consumed by `build.py`. Chapter workers own their content/assets/coverage;
the main agent owns shared layout and final compilation. Multiple source files or
chapters use subagents and produce one combined guide unless the user explicitly
requests a different grouping. Figure-generation code
is allowed, but per-guide PDF generator scripts remain prohibited.
