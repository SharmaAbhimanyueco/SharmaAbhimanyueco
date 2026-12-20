# Brief: second-by-second notes for one part of a bagwork video

You are one of 15 agents working in parallel. Each writes the notes for one time range of one
heavy-bag boxing video. Follow this format exactly so the parts can be merged into one notes file
per video. Your assignment (clip, time range, output file) is in your prompt.

## Context
- Footage: Snapchat videos the athlete shot this morning (20 Dec 2026) in an indoor gym: a big hall
  with metal roof trusses, blue/red floor mats and one black heavy bag with a purple top band
  hanging from a beam. The phone sits on the floor: low, wide, static angle, portrait 544x960,
  about 25 fps. The athlete wears a black sleeveless tee with a red skull-style print and dark
  pants. He's the only one training in frame (people lying or resting in the background aren't
  worth mentioning).
- **Stance: orthodox (left foot and left hand lead).** When he faces the camera with the bag on the
  viewer's right, his LEFT (lead) arm is the one on the VIEWER'S RIGHT. Always describe from HIS
  side (his left/right) and use: jab (lead straight), cross (rear straight), lead hook, rear hook,
  lead uppercut, rear uppercut, overhand, body jab, body hook (say "to the body"). If he circles to
  the other side of the bag or turns his back to the camera, the sides flip on screen. Work it out,
  and say so if he switches stance.
- The first and last few seconds of each clip usually show the phone being set down or picked up
  (blurry, tilted, close-ups). Say that plainly. Don't invent action.
- c1, c2 and c4 have a burned-in Snapchat caption ("life at 10:xx") in the middle of the frame.
  Mention it only in the montage-candidate flags, not in every row.

## Materials
- **Sheets:** `/home/user/SharmaAbhimanyueco/bagwork-montage/work/<clip>/sheets/block_SSS-EEE.jpg`, one
  per 5 seconds (for example `block_015-020.jpg` = 15-20 s). Each sheet has 5 rows, and each row is
  one second (labelled like `15-16s` on the left) with 5 frames at +0.0, +0.2, +0.4, +0.6 and +0.8 s
  (the exact time is in each frame's yellow box). The frames show the full width and the lower ~70%
  of the picture. Open them with the Read tool (they're images). Read every sheet in your range, in
  order. That is the core of the job.
- **Zoom tool**, for ambiguous moments (unclear punch type or hand, or a fast combo between the
  sampled frames):
  ```
  cd /home/user/SharmaAbhimanyueco/bagwork-montage && mkdir -p work/peeks && \
  python3 scripts/peek.py raw/<clip>.mp4 --start 15.0 --end 16.2 --every 0.08 \
    --roi 0.15,0.2,0.85,0.8 --cols 8 --tile 200 --out work/peeks/<clip>_<start>.jpg
  ```
  Then Read the output image. `--roi x0,y0,x1,y1` is the box around him as fractions of the frame.
  Use it sparingly (a handful of peeks at most, mainly to confirm your montage candidates), because
  speed matters.

## What each one-second row should say
Short, concrete, pronoun-free phrases (one or two short sentences per row), for example:
`Steps in, jab–cross to the head, both land; bag swings away; hands back to chin.`
- **Punches:** how many, which type, which hand, head or body, whether they land.
- **Footwork:** steps in or out, pivots, circling left or right, angle changes. **Defence:** slips,
  rolls, ducks, pull-backs, blocks, parries, feints.
- **Form, when visible:** hands back to the chin? chin tucked? full extension? hip and shoulder
  rotation? feet balanced? rear hand dropping?
- **Resting or resetting:** hands down, shaking out the arms, walking, catching breath, steadying
  the bag, fixing wraps or gloves. Also the bag's reaction (still, swinging, jolted).
- **Honesty:** write "likely …" or "unclear (motion blur)" rather than guessing confidently. Never
  invent punches you can't see. If nothing changes, say so briefly ("Holds stance, light bounce,
  guard up").

## Output: one markdown file at the path given in your prompt, with exactly this structure
```
<!-- c5 p3: 120-183.7 s -->
### 2:00 – 2:05
| Time | What I'm doing |
|---|---|
| 2:00–2:01 | … |
| 2:01–2:02 | … |
| 2:02–2:03 | … |
| 2:03–2:04 | … |
| 2:04–2:05 | … |

**In short:** one line summing up these 5 seconds.

### 2:05 – 2:10
…

## Montage candidates (c5, 120-183.7 s)
| # | Source time (s) | What happens | Why it's good | Score /10 | Flags |
|---|---|---|---|---|---|
| 1 | 153.2–154.6 | Jab–cross–lead hook, steps out to the left | full extension, guard returns, bag jolts hard | 8 | none |

**Overall (c5 p3):** one or two lines on this part (energy, what was trained: jab drill, combos,
footwork, power shots, defence, rest).
```
- Times are m:ss in headings and rows (for example `1:05–1:06`). One row per full second. A
  partial last block (for example 95–97.4 s) gets rows only for the seconds that exist (the last
  row can read `1:37–1:37.4`).
- **Montage candidates:** the 3–6 best moments in your range (more only if they're exceptional),
  each 1–4 s long, with exact source times in seconds to 0.1 s. Rank by what would look best in a
  hard-hitting bagwork montage:
  - clean technique: full extension, rotation, hands back to guard, balance
  - fast multi-punch combos
  - powerful shots that visibly move the bag
  - sharp footwork or angle changes, or a defensive move followed by a counter
  - clear visibility: whole body in frame, not hidden by the bag, no camera handling
  Score 1–10. Flags: `caption`, `blur`, `partly out of frame`, `bag hides him`, `camera moving`,
  `dark`, or `none`.

## Rules
- Create only your one output file (plus any peek images under `work/peeks/`). Don't edit any other
  file, don't run git and don't install anything.
- When you're done, reply only with: the output path, how many 5-second blocks you wrote, and your
  top 3 candidates (source time, one-line description, score).
