# CHNN SHARED BRIEF — "<chapter title>"

(Copy to `~/llmvideo/chNN/BRIEF.md` and fill in. Every parallel worker reads this file first, so it must
stand on its own. A real example: `~/llmvideo/ch05/BRIEF.md`.)

Source text: `src/chNN.txt` (PDF pages A–B, `=== PAGE n ===` markers). Read the pages for your sections fully.

## Format (same as earlier chapters)
- Explainer-whiteboard style in our own voice: white background, flat 2D, ONE visual change per narrated beat (slide-build),
  finished parts dimmed with `dim()`, color-coded terms (`rich(terms=...)`), captions with curved arrows (`caption`/`show_caption`),
  bold `title_card` per section. Calm, friendly, slightly playful teacher; signposting ("First…", "Remember…");
  restate the takeaway at the end of every section.
- Do NOT copy any YouTuber's intro/catchphrases (no "BAM", no "StatQuest", no "Hooray").
- Every new term gets defined the first time (term_card). Math is built step by step with REAL numbers, one factor per beat.
  Code/JSON/CLI shown with `code_block` + `line_bar` and explained line by line (each flag on its own beat).
- Section length: ~450–550 words of narration (≈3–3.5 min). Dense sections may go to ~700.

## Mechanics
- YAML: `chNN/script/<stem>.yaml` → `title:` + `beats:` list of `{id, text, optional say}`. One or two sentences per beat.
  `say` overrides the spoken text (formulas, odd product names).
  Common jargon is auto-pronounced by `engine/tts.py` PRONOUNCE. Do NOT edit engine/*.py — use `say` instead.
- Scene: `chNN/scenes/<stem>.py`, `class SNNName(BeatScene)` with `chapter = "chNN"` and `section = "<stem>"`.
  Every YAML beat used exactly once, in order, via `self.beat(id, *anims)` or `with self.beat_ctx(id): ...`.
  Imports: `from engine.beats import BeatScene` / `from engine.style import *`.
  Read `engine/style.py` and 1–2 earlier scenes for patterns. Shared helpers for several sections go in a
  non-`s`-prefixed module (e.g. `chNN/scenes/roof_vis.py`) so build.py doesn't treat it as a section.
  Don't edit other workers' files or engine/.
- Workflow per section:
  1. write YAML + scene
  2. `cd ~/llmvideo && .venv/bin/python -m engine.tts chNN <stem>`
  3. `.venv/bin/python build.py chNN --only <stem> --no-tts --no-join --quality l -j 1`
  4. `python3 ~/.claude/skills/chapter-explainer-video/scripts/sheet.py chNN <stem> <ClassName> <outdir>` → view `<outdir>/sheet*.png`.
     Fix overlaps, text off-screen (frame 14.2 × 8 units), tiny text, leftovers, empty frames. Re-render until clean.
- Final report: stems done, rendered duration of each, book corrections made.

## Color conventions
(List the chapter's recurring concepts → palette names: TEST, GOOD, BAD, GOLD, PURPLE, TEAL, PINK, GREY, TRAIN.
Reuse earlier chapters' assignments for recurring ideas, e.g. prefill TEST, decode GOOD, compute-bound BAD, memory-bound GOLD.)

## Running examples
(One model / chip / prompt used throughout so numbers connect across sections.)

## Book slips to correct quietly
(Anything wrong you noticed while reading: missing parentheses, wrong flag names, typos in product names.)

## Section plan (stem — content — pages)
- s00_intro — …
- s01_… — …
- sNN_summary — recap with key numbers; teaser for the next chapter.
