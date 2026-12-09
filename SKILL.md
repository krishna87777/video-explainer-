---
name: chapter-explainer-video
description: Make a narrated, animated explainer video (20–55 min, 1080p60 MP4 + SRT subtitles) for one chapter of a book or PDF, using the Manim + Kokoro-TTS beat-synced pipeline in ~/llmvideo. Use this whenever the user asks to make, continue, or fix a chapter video ("make chapter 6", "next video", "lets generate further video", "redo the voice on ch03", "explain this chapter as an animation"), even if they don't say "skill" or "Manim" — including follow-ups like changing voice, speed, length, or a single section of an existing chapter video.
---

# Chapter explainer video

Turns one book chapter into a whiteboard-style teaching video: white background, flat 2D graphics,
one visual change per narrated sentence, warm American-English narration, and a bold title card for each section.
The engine already exists in `~/llmvideo`, so the work is mostly writing good scripts and scenes, then verifying.

## What the user cares about (learned from chapters 1–5)
- **Voice:** Kokoro-82M `af_heart` at natural speed 1.0, on the local GPU. The user rejected every Deepgram Aura voice
  as "lazy". Never slow the voice down.
- **Depth over brevity:** later chapters are hard. Explain complex code line by line, define every new term,
  and build math step by step with real numbers. Running long is fine (ch05 is 54 min). Skipping explanation is not.
- **Style:** explainer-whiteboard format in our own voice. Don't copy any YouTuber's intro or catchphrases.
- **Visual quality** like the earlier chapters: no overlaps, no off-screen text. Every section's end-of-beat frames
  get checked before the final build.
- Progress updates in plain, short language. The user writes casually.

## Project layout (`~/llmvideo`, venv at `.venv`)
- `engine/tts.py`: one clip per beat, cached by a text hash, writing `audio/<ch>/<stem>/manifest.json` with durations.
  `PRONOUNCE` is a list of regexes for jargon. Add new rules near the top, before the generic ones, because order matters.
  `TTS_ENGINE=deepgram` is still available, with the key in `.env`. Never print the key.
- `engine/beats.py`, `BeatScene`: set `chapter = "chNN"` and `section = "<stem>"`. Then call `self.beat(id, *anims)` or
  `with self.beat_ctx(id):` for every YAML beat, in order. It plays the clip and waits out its duration plus a 0.6 s gap.
  It errors if a beat is unused.
- `engine/style.py`: palette (INK, GREY, TEST blue, GOOD green, BAD red-orange, GOLD, PURPLE, TEAL, PINK, TRAIN red) and helpers:
  - text and layout: `txt/bold/rich`, `title_card`, `box/pill/arrow`, `caption`+`show_caption`, `dim/undim`, `term_card`
  - icons: `gpu/server/cloud/user/robot/db/coin/clock…_icon`
  - charts and tensors: `bar_chart/grow_bars`, `tensor_grid`, `token_chip`, `prob_bars`
  - code: `code_block` + `line_bar` + `focus_lines`
- `build.py chNN [--quality l|h] [--only stem] [--no-tts] [--no-join] [--no-render] [-j N]`:
  - Renders `chNN/scenes/s*.py` to `media/chNN/videos/<stem>/<480p15|1080p60>/`.
  - Concatenates with loudnorm into `out/chNN.mp4`.
  - Writes `out/chNN.srt` from the beat timings.
- Per chapter: `src/chNN.txt` (source), `chNN/BRIEF.md`, `chNN/script/<stem>.yaml`, `chNN/scenes/<stem>.py`.
- Memory note: `~/.claude/projects/-home-krishna/memory/llm-explainer-video.md` records which chapters are done.

## Workflow

### 1. Extract the chapter text
```bash
python3 ~/.claude/skills/chapter-explainer-video/scripts/extract_chapter.py "<book.pdf>" --toc
python3 ~/.claude/skills/chapter-explainer-video/scripts/extract_chapter.py "<book.pdf>" N ~/llmvideo/src/chNN.txt
```
pymupdf is installed for system `python3`, not the venv. Read the whole chapter yourself before planning,
because the plan and the book-error list depend on it.

### 2. Plan sections and write the brief
- Split the chapter into roughly 11–15 sections of about 3–4.5 minutes each. Each section follows one heading or concept;
  start with `s00_intro` and end with `sNN_summary`.
- Copy `references/brief_template.md` to `chNN/BRIEF.md` and fill it in. It needs:
  - color conventions, reusing earlier chapters' colors for recurring ideas;
  - one running example used throughout;
  - book slips to correct;
  - a section plan with the content and source pages for each stem.

  The brief is the only shared context the parallel workers get, so make it specific.
- Before spawning workers, add the chapter's new jargon to `PRONOUNCE` in `engine/tts.py` and test it:
  `.venv/bin/python -c "from engine.tts import spoken; print(spoken({'text': '...'}))"`.
  Workers must not edit `engine/`, because they would collide.

### 3. Build the sections in parallel
- Spawn about 7 `fork` agents, each owning 1–3 sections. Pair related sections so shared visuals stay consistent.
- Prompt each one: "Read ~/llmvideo/chNN/BRIEF.md and follow it exactly. Your sections: …. Write YAML + scene, run TTS,
  render 480p, check contact sheets, fix until clean. Only touch your own files. Report stems, durations, book corrections."
- Each worker loops: TTS, then `build.py chNN --only <stem> --no-tts --no-join --quality l -j 1`, then
  `scripts/sheet.py chNN <stem> <Class> <outdir>`, then look at the sheets, fix, and re-render.
- Tell the user briefly as each worker finishes. Don't predict results that haven't arrived.

### 4. Final build and check
```bash
cd ~/llmvideo && .venv/bin/python build.py chNN --quality h -j 4     # run in background; ~15–25 min
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration out/chNN.mp4
```
Expect h264 1920×1080 at 60 fps, AAC audio, and an `.srt` file. Then update the memory note with the chapter, its duration,
section count and date. Report to the user:
- the duration and output paths;
- the highlights of what's explained;
- which book mistakes were corrected;
- anything drawn without real data, for example charts whose numbers the book doesn't give.

## Fixing or changing an existing chapter
- To change one section, edit its YAML or scene, then run `build.py chNN --only <stem> --quality h --no-join`,
  then `build.py chNN --no-render --no-tts` to rejoin. Only edited beats are re-voiced, thanks to the hash cache.
- To change the voice or speed globally, set `TTS_VOICE`/`TTS_SPEED` and rebuild. Every clip re-synthesizes because
  the hash includes voice and speed, but the visuals stay the same.

## Pitfalls already hit (don't repeat)
- Manim 0.22 `-qh` outputs **1080p60**, not 30. Media is kept per chapter because section stems repeat across chapters.
- `line_bar` must sit on top of the code, translucent. Placed behind the code panel, it disappears.
- Order PRONOUNCE rules from specific to generic, e.g. `TensorRT-LLM` before `LLM` and `FLOPS/B` before `FLOPS`.
- Book code is sometimes wrong (old vLLM flag names, missing parentheses in formulas). Verify the code, show the correct
  version, and label reconstructed code "simplified".
- Don't invent numbers for charts the book only describes. Draw the shape and say it's a trend.
- Shell `rm` with unquoted variables gets blocked. Use literal paths.
- Snap VLC was broken on this machine, so suggest mpv or `sudo snap install kf6-core24` if playback fails.
