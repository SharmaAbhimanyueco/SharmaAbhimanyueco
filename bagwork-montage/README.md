# Bagwork montage: Sunday 20 Dec 2026

Five Snapchat clips from the morning heavy-bag session (about 10:12–11:07 AM, 10 min 9 s of footage). For each video
there are second-by-second notes, and from them a **28.7 s beat-locked montage cut for _Rap Killa_** (Karan Aujla,
MXRCI, Azaad 4L) at 92 BPM.

| File | What it is |
|---|---|
| `output/bagwork_montage_rapkilla_92bpm.mp4` | **The montage.** 1080×1920, 30 fps, 28.7 s. Punch SFX only: add Rap Killa in the app |
| `output/bagwork_montage_rapkilla_92bpm_cover.jpg` | Cover frame (the long-range cross landing, 0:21.5) |
| `notes/01_Snapchat-869955217.md` … `notes/05_Snapchat-1092111766.md` | Second-by-second notes, one file per video |
| `plans/build_plan.py` → `plans/bagwork_montage.json` | The shot list, with every hit time checked frame by frame |
| `scripts/` | Frame sheets, bag tracking, renderer, SFX (all free / open source) |

## Notes per video
Each notes file has a header (when it was shot, camera, stance, a summary) and then **one section per 5 seconds, split
into 1-second rows** describing what is happening: punches (type, hand, head or body, landed or not), footwork,
defence, guard and form, rests, and what the bag does. At the end, the best moments are ranked for the montage.

| Video | Length | In one line |
|---|---|---|
| [01 Snapchat-869955217](notes/01_Snapchat-869955217.md) | 1:37 | Warm-up, then straight-punch work: power burst 0:29, jab–cross–duck–right 0:39.6, 1-2 rhythm 1:05–1:19, lunging 1-2s 1:27.5. Backlit |
| [02 Snapchat-459960062](notes/02_Snapchat-459960062.md) | 2:00 | Long setup and shadow warm-up, then a power drill: about 8 lunging jab–cross reps from a held guard, power entries 1:24–1:50. Backlit |
| [03 Snapchat-1019821053](notes/03_Snapchat-1019821053.md) | 2:00 | Best-lit clip. Step-in 1-2 drill, combo bursts with two ducks into counters (0:58, 1:00), southpaw spell, closing combos |
| [04 Snapchat-1773086020](notes/04_Snapchat-1773086020.md) ⭐ | 1:28 | Close to the camera at the left edge: 1-2 drill, lunging 1-2s, three side-on step-in jab–crosses at 1:13.5 (silhouette) |
| [05 Snapchat-1092111766](notes/05_Snapchat-1092111766.md) | 3:04 | Longest and strongest: roll into a 1-2, rear-hook drill, side-on 1-2s at 1:32, rapid 1-2s and long-range lunges at 2:27–2:39 |

## Adding Rap Killa (Instagram or Snapchat)
- Every cut and every key punch sits on a **92 BPM grid**: one beat every 0.652 s, one bar every 2.61 s.
- **Bar 1 (0:00–0:02.6)** is the black-and-white slow-motion intro. The **colour drop**, the first big cross, is the
  downbeat of **bar 2 at 0:02.6**.
- In the app, set the song's start so that a strong downbeat (the start of a bar, ideally right where a verse or
  the hook kicks in) sits at 0:00. The drop then lands on the next bar, and the cuts follow the beat from there.
- Keep the clip's own sound at about 30–50% so the bag hits punch through under the song, or mute it.
- Tempo: Shazam lists the track at 92 BPM. That was the only source found, but it fits a "jazzy" rap cut. If the
  cuts drift against the song, change `BPM` in `plans/build_plan.py` (or give me the song file to measure) and
  re-render; the hits are re-aligned automatically.

## The montage, shot by shot
| # | Time | From | Moment | On the beat |
|---|---|---|---|---|
| 1 | 0:00.0–0:02.6 | V5 0:39.1 | Dips under the bag, springs back into a high guard. B&W slow motion, "SUNDAY BAG WORK" | bar 1 |
| 2 | 0:02.6–0:03.9 | V5 0:40.4 | **The cross lands on the drop**: colour, flash, boom, slow-motion follow-through as the bag swings away | bar 2 downbeat |
| 3 | 0:03.9–0:05.2 | V3 0:49.9 | Jab–cross with full rotation, and the bag flies | cross on the beat |
| 4 | 0:05.2–0:07.8 | V5 1:32.1 | Side-on 1-2s at full extension, hands straight back to the chin: the cleanest form of the day | 2nd cross on the beat |
| 5 | 0:07.8–0:09.8 | V4 1:13.0 | Two step-in 1-2s in silhouette against the windows | cross on the beat |
| 6 | 0:09.8–0:11.7 | V2 1:50.2 | Stepping jab into a deep lunging power shot, in slow motion | impact on the beat |
| 7 | 0:11.7–0:13.7 | V5 0:47.9 | Bob-and-weave roll into a jab–cross | |
| 8 | 0:13.7–0:15.0 | V3 1:32.0 | Deep duck, then a rising right into the middle of the bag | right on the beat |
| 9 | 0:15.0–0:17.0 | V3 1:15.0 | Two 1-2s on the moving bag | |
| 10 | 0:17.0–0:19.6 | V3 0:59.4 | Jab–cross, deep duck, explosive lunging cross in slow motion | impact on beat 3 |
| 11 | 0:19.6–0:22.2 | V5 2:35.0 | Explodes in from long range on a big step: two straights at full extension, in slow motion (cover frame) | impact on beat 3 |
| 12 | 0:22.2–0:24.1 | V5 2:36.8 | Long side-on straights at full extension | |
| 13 | 0:24.1–0:28.7 | V5 2:59.4 | Last four combos, the walk up to the camera, end card "SUNDAY BAG WORK · 20 · 12 · 2026", fade to black | ends on a bar |

Video 1 isn't in the cut: it's the most backlit clip, and its best combos have brighter equivalents in videos 3 and 5.

**Look:** cinema grade with local-contrast "clarity", 100 px letterbox bars, black-and-white intro into a colour drop,
blackout hits on two cuts, zoom pulses and shake synced to the punches, and optical-flow slow motion (DIS) on the power
shots. The burned-in Snapchat captions ("life at 10:xx") in videos 2 and 4 are inpainted out frame by frame.
**Sound:** a synthesized bag thud on every punch (a deep boom on slow-motion hits), whooshes on some cuts, and a riser
into the drop, normalised to −16 LUFS so it sits under the song.

## How it was made
1. **Frame sheets** (`scripts/notes_sheets.py`): for every 5 seconds, 5 rows (one per second) × 5 frames (every
   0.2 s), 123 sheets in all.
2. **Notes**: 15 agents in parallel (3 per video) read every sheet and zoomed into unclear moments with
   `scripts/peek.py` (brief: `docs/agent_brief.md`). Rests and setup are described as such, and uncertain punch
   types are marked "likely". `scripts/assemble_notes.py` merges the parts.
3. **Hit times**: the audio is too flat to hear the bag (Snapchat's noise suppression), so impacts were found by
   tracking the bag's purple band (`scripts/bag_track.py`) and then checked by eye on frame grids every 0.08 s.
4. **Edit**: `plans/build_plan.py` solves each shot's in-point (through the speed ramps too) so the main punch
   lands on a beat. `scripts/render.py` renders the result (adapted from the calisthenics-reel pipeline).

```bash
pip install -r requirements.txt
# put the five clips in raw/ as c1.mp4 … c5.mp4 (recording order: Snapchat-869955217, -459960062, -1019821053, -1773086020, -1092111766)
python3 plans/build_plan.py
python3 scripts/render.py plans/bagwork_montage.json --preview   # fast half-resolution draft
python3 scripts/render.py plans/bagwork_montage.json             # final
```
