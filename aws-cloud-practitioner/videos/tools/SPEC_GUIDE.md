# Video script format and teaching rules

`make_video.py` turns one JSON script into a narrated, captioned MP4 (Kokoro voice, 1920×1080 slides, soft subtitles).

```bash
python3 make_video.py ../scripts/day0a.json --check /tmp/check-day0a   # slides only + layout report (fast)
python3 make_video.py ../scripts/day0a.json ../day0a.mp4               # full render
```

## Top level

```json
{ "title": "Short video title", "kicker": "Day 0 · IT basics", "voice": "af_heart", "speed": 1.0,
  "scenes": [ … ] }
```

## Scene types

Every non-quiz scene has `beats`: a list of `{"say": "narration", "show": N, "pause": seconds}`.
`show` = how many items are visible (items appear one by one; the newest is highlighted). `pause` adds silence after the narration (use 2–4 s after "say it out loud" prompts).

| type | fields | `show` meaning |
|---|---|---|
| `title` | `icon` (emoji), `kicker`, `title`, `subtitle` | — |
| `points` / `recap` | `heading`, `icon`, `items: [{icon, label, text}]`, optional `cols` (1 or 2; default 2 when >4 items) | items visible. Add `"final": true` on the last beat to un-highlight |
| `versus` | `heading`, `left/right: {icon,label,text}`, optional `mid` (default "vs"), optional `takeaway` | 1 = left, 2 = both, 3 = both + takeaway |
| `table` | `heading`, `columns: [...]`, `rows: [[...]]` (max ~6 rows, 3 columns) | rows visible |
| `mnemonic` | `heading`, `letters: [{letter, word}]`, `phrase` | letters visible; `len(letters)+1` also shows the phrase |
| `flow` | `heading`, `steps: [{icon,label,text}]` (max 4–5) | steps visible |
| `key` | `icon`, `statement`, optional `sub` | — (one big idea) |
| `quiz` | `question`, optional `options` ["A) …"], `answer_index` (int or list), `answer`, optional `explain`, `pause` (seconds of countdown, 5–8), `say` (reads the question), `say_answer` | automatic: ask → countdown with ticks → reveal with chime |

Markup in on-screen text: `**word**` = orange highlight (use for the exam keyword), `` `x` `` = code chip.
Narration is spoken text: write numbers and words as they should be said. Acronyms such as AWS, EC2, IaaS, AZ, CapEx, DNS are converted to their spoken form automatically. Don't put emoji or markup in `say`.

## Teaching rules (evidence-based; follow all of them)

1. **3–6 minutes per video, one topic.** About 450–800 narration words plus pauses. Use `--check` to see the estimate.
2. **Open with a prequestion** (a quiz scene right after the title, before teaching: "Before we start: …?" with a 5 s pause). Its answer narration says "Keep that in mind; we'll see why."
3. **Pre-train key terms:** early `points` scene naming the 3–5 terms of the video, each with a one-line meaning.
4. **Segment:** every 60–90 seconds of teaching, insert a `quiz` (retrieval pause, 5–8 s countdown). Exam-style scenario questions are best ("A company wants … Which …?").
5. **Lean slides, rich narration:** on-screen = icon + 2–5 word label + short phrase. Never put the whole narration sentence on screen.
6. **Dual coding + one concrete analogy per concept** (taxi, apartment, coat check, kitchen…). Reuse the lesson file's analogies so the video and notes reinforce each other.
7. **One mnemonic per video where a list must be memorized** (`mnemonic` scene), and make the viewer say it: "Say it out loud with me" + `pause` 3.
8. **Signal exam points:** say "Exam tip:" and highlight the trigger word with `**…**`. Mention common traps.
9. **Conversational voice:** "you", short sentences, friendly and energetic. No filler.
10. **End with a question-based recap:** 2–3 rapid `quiz` scenes (5 s each), then a `recap` points scene and a one-line "next step" (what to do or watch next).
11. Facts must match the lesson files exactly (they are the source of truth, including the ⚠️ real-world notes). Never invent facts.
