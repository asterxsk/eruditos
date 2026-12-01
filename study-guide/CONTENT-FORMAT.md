# Content format

One YAML or JSON file is the input to `build.py`. The agent writes full-context
topic explanations; the pdfcn theme controls appearance. Every guide opens with
contents, followed by topics.

```bash
python build.py --example work/guide.yaml
python build.py work/guide.yaml
```

There is no mode or theme selection. Given source files, begin work and combine
all supplied material into one comprehensive guide unless the user explicitly
requests a different scope or grouping. Ask for source only if none was supplied.
Output is `<content-stem>.pdf` beside the content file, with
intermediate files in `<content-stem>.build/`, unless `-o` supplies a path. Keep
the content file, assets, build directory and PDF inside one `work/` folder in
the current working directory; only the verified final PDF is moved out to that
directory.

Write concise textbook-style topic answers with the definitions, principles,
conditions, formulas, steps and examples needed to understand the supplied
material. Coverage is an authoring responsibility; the renderer does not decide
which source topics to include or establish completeness.

## A practical guide file

```yaml
meta:
  title: Demand and Supply
sections:
  - title: Demand
    items:
      - h2: Movement along versus shift of demand
      - theory:
          paragraphs:
            - "A change in the commodity's **own price** moves quantity demanded along the same demand curve, with other determinants held constant."
          points:
            - "A fall in price produces an extension; a rise produces a contraction."
            - "A change in another determinant shifts the entire curve."
      - table:
          head: [Change, Cause, Result]
          rows:
            - [Quantity demanded, Own price, Movement along the same curve]
            - [Demand, Another determinant, Shift of the curve]
      - note:
          title: Holding other factors constant
          text: "The movement comparison assumes income, tastes and related prices are unchanged."
```

`sections` is an ordered list of topic groups; each has a `title` and `items`.
Use `h2` and `h3` for content-specific headings within a group. Contents navigation
and page numbers are global. `meta.title` identifies the document; it does not
create a cover. Do not encode preliminary guides or checklists as extra sections.

## Content primitives

Each item is a single-key mapping; a bare string is shorthand for `p:`.

| Key | Shape | Purpose |
|---|---|---|
| `p` | `"text"` | explanatory paragraph |
| `pts` | `["point", ...]` | concise pointers |
| `h2` | `"Topic title"` | topic heading |
| `h3` | `"Subtopic title"` | subordinate heading |
| `theory` | `{paragraphs: [...], points: [...]}` | related prose/points without a generic printed label |
| `math` | `{tex: '...', num: 1}` or `'...'` | display equation rendered as SVG |
| `fig` | `{file: img.svg, caption: "...", alt: "...", width: "100%"}` | SVG or raster figure |
| `table` | `{head: [...], rows: [[...]], caption: "..."}` | comparison or reference table |
| `note` | `{title: "Specific concept", text: "..."}` | content-specific caution or clarification |
| `tip` | `{title: "Specific concept", text: "..."}` | content-specific useful observation |
| `work` | `{title: "...", steps: [...]}` | worked example or derivation |
| `code` | `{file: a.c, lang: c}` or `{text: "...", lang: c}` | source listing or concise snippet |
| `algo` | `{title: "...", steps: [...]}` | meaningful ordered algorithm steps |

`theory.paragraphs` and `theory.points` are lists of strings, not nested blocks;
omit either when unused. Use `pts` for concise supporting points.
Do not automatically add paragraphs, function listings or complexity fields to
fill a template. For `note`, `tip` and `work`, use a genuine content-specific title
when useful. Generic semantic headings are not printed.

For `pdfcn`, use `h3` for a specific explanation or a worked example's setup,
`p` for short paragraphs, and `work` for the calculation itself. Existing
SVG and raster figures keep their artwork and can use the usual sizing fields.
The theme uses locally installed SF Pro Display or bundled Guide Sans. Set
`SF_PRO_DISPLAY_DIR` to the directory containing the local SF Pro Display OTF
files if the PDF builder needs an explicit path.

### Tables across pages

A `work` block may use `items: [...]` instead of `steps` to group paragraphs,
math and tables together. Its optional `keep_together: true` keeps that group on
one page when it fits; `plain: true` removes the panel treatment in pdfcn. These
options do not change default work blocks. Nested `work` or `h2` blocks are not
allowed inside `work.items`.

Use one `table` block per logical table, with one `head` and all its `rows`.
The renderer paginates long tables and repeats the header only on continuation
pages. Keep distinct tables in separate blocks even if their column labels match.

### Inline markup and equations

Prose strings, table cells and captions accept:

| Syntax | Result |
|---|---|
| `**term**` | meaningful emphasis |
| `` `code` `` | inline code |
| `*emphasis*` | italic |
| `$O(n \log n)$` | inline mathematics rendered as SVG |

Use a `math` block for display equations. Single-quote TeX in YAML so backslashes
are preserved rather than interpreted as YAML escape sequences:

```yaml
- math:
    tex: 'E_s = \frac{\Delta Q_s}{\Delta P}\frac{P}{Q_s}'
```

### Code and algorithms

Code appears when the source contains it or the concept needs it. The same block
can carry a complete program or a concise, accurate snippet as needed to explain
the topic. `file` resolves from the content file's directory, with its `code/`
directory as a fallback. Missing files are errors.

```yaml
- code:
    text: |
      total = sum(values)
      mean = total / len(values)
    lang: python
- algo:
    title: Binary search
    steps:
      - Compare the target with the middle value of the sorted interval.
      - If equal, return its position.
      - Otherwise continue in the half that can contain the target.
      - If the interval becomes empty, report that the target is absent.
```

For numbered natural-language procedures in the body typeface, set `algo.format: prose`.
Omit this option to retain the existing compact algorithm card typography.

Keep code behaviour and algorithm order faithful to the source. Do not insert
automatic Start/Stop bookends, force a function inventory, or require complexity
lines on every listing. Include a complexity fact in topic prose when it helps.
Validate runnable examples in the available runtime and report verification limits.

### Figures

```yaml
- fig:
    file: assets/demand.svg
    caption: Movement along a demand curve versus a shift of the curve.
    alt: Two price–quantity panels contrasting own-price movement with a change in demand.
    width: 100%
```

`file` resolves from the content file's directory. The renderer copies assets with
collision-safe names, so different chapters can use different images with the
same basename. `alt` defaults to the caption. `width` is a percentage or millimetre
length such as `100%`, `75%`, or `140mm`. Without `width`, figures keep their
natural sizing constrained to the text column. Size figures for legibility, not
just to fit them onto a page.

For a detailed portrait diagram, `fig.max_height: 180mm` overrides the default
94mm height cap without changing its aspect ratio. Use a positive millimetre
length up to 230mm; leave room for the caption. Split combined diagrams into
separate figures when that makes their source labels easier to read.

Existing SVG and raster diagrams keep their content, colours, labels, and
proportions intact. Preserve source labels, values, axes, units, shapes, relative
layout and connections. Figure-generation code is allowed; custom
per-guide PDF renderers and arbitrary chapter HTML are not the content interface.
Do not rely on remote assets or browser JavaScript. Never invent empirical data.

### Draw figures so labels cannot collide

Place labels before drawing shapes. Give every label a reserved zone: axis titles
in the margins, tick labels outside the axis, keys and legends in their own band,
callouts in a clear column. Never put text over another label, and keep about 1%
of the figure width clear between text and any line, arrow or shape. End a leader
line or curve 6-10 units before its label. If a label must sit on a line, give it
a white halo with `paint-order="stroke" stroke="#fff" stroke-width="3"`.

Prefer a second `tspan` line over shrinking type. In a 720-unit-wide figure that
prints at 180mm, 10px is about 7.1pt: keep every label at 10px or more and body
labels at 12px or more. Keep text at least 6 units inside the viewBox edge, and
give the root `width`, `height` and `viewBox` with matching aspect ratios. Keep
labels as `<text>`, not outlined paths, so the checker can measure them.

Check every figure before assembly and again on the final guide:

```bash
python build.py work/assets/ --figures      # or: python build.py work/guide.yaml --figures
```

The command renders each SVG at the width it will actually print at - the
declared `fig.width`, capped by the 94mm default height or `fig.max_height` -
through the guide's own PDF engine. It reports labels that overlap, text clipped
by the viewBox, type below the readable size and lines crossing labels, then
writes a contact-sheet PNG of every figure (`!n` marks n errors). Fix everything
it reports, run it again, then view the
sheet once and fix what only an eye can judge: balance, stray whitespace, an
arrow aimed at the wrong thing, a disconnected box. Zoom into a single figure
only when the sheet flags it. The same numeric check runs on every normal build,
so a redraw cannot skip it.

## Chapter assembly

For multiple source files or a multi-chapter guide, chapter workers write separate
files with `sections: [...]` under `work/`. Their figure/code paths are relative
to their own chapter file. The
main agent defines the title and order in a manifest. Worker files are internal
fragments; the default deliverable is one combined PDF. Separate chapter PDFs or
mixed grouping require an explicit user request.

```yaml
# work/chapters/economics/chapter.yaml
sections:
  - title: Demand
    items:
      - p: "Demand describes quantities consumers are willing and able to buy at different prices."
```

The manifest:

```yaml
# work/manifest.yaml
meta:
  title: Economics and Management
chapters:
  - chapters/economics/chapter.yaml
  - chapters/management/chapter.yaml
```

```bash
python assemble.py work/manifest.yaml -o work/guide.yaml
python build.py work/guide.yaml
```

Chapter paths resolve from the manifest. The assembler preserves their order and
writes one canonical YAML file with absolute figure/code references. Keep assets
available until rendering; assembled YAML is not an asset archive. The main agent
reviews chapter content and coverage across all sources before assembly, then
checks the global contents, numbering, pagination and figures in the final PDF. Workers do
not produce final PDFs or contents tables.

## Migration

Old top-level `mode`, `type` and `depth` settings and their
`--mode`/`--type`/`--depth` flags are rejected. Delete these settings from content
files and manifests, remove the flags from build commands, and ensure the content
covers the supplied material within the user's requested scope.
There are no hidden guide-type aliases. Removed `qa`, `qna`, `question`, `answer`,
`fn`, `function`, `explain`, and `exam` blocks must become topic prose, pointers,
figures, tables or code where needed. Do not preserve question/answer labels,
likely stars, exam frames or boilerplate instructions in replacement text.

## Verification

Build diagnostics check sparse pages, margin seams, leaked markup and bundled
fonts. Review warnings rather than bypassing them. Visually inspect the rendered
PDF for correct contents destinations, readable formulas/figures, missing assets,
clipped tables or code, orphaned headings and avoidable empty areas. Contents and
the final page can naturally be short. A successful render does not establish
source accuracy or coverage; those remain authoring checks.


### Formula and symbol glossary

A `math` mapping optionally accepts `align: left|center` (default `center`),
`where: ["$x$: observed value", ...]`, and `where_position: right|below`
(default `right`). The equation and its **Where** glossary stay together.
Use `below` for equations too wide for the 63% formula column. Definitions
accept the usual inline markup. Omit these fields to preserve normal display math.
