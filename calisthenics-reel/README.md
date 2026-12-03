# Calisthenics Reel

Turn raw calisthenics clips into a beat-synced, fully edited Instagram Reel (1080×1920) using
only **free, open-source tools**. Claude watches the clips (pose tracking + contact sheets),
picks the best moments, writes an edit plan, and renders the reel.

```
calisthenics-reel/
├── raw/            ← put your clips here (.mp4 / .mov, any orientation)
├── scripts/
│   ├── analyze.py  ← "sees" the clips: pose, positions, reps, holds, highlights, contact sheets
│   ├── peek.py     ← zoomed, finely timed frame grid of one moment (for naming moves exactly)
│   ├── render.py   ← builds the reel from a JSON edit plan
│   ├── audio_fx.py ← royalty-free SFX + phonk-style guide beat, synthesized from scratch
│   └── common.py
├── plans/          ← edit plans (example_plan.json = template)
├── fonts/          ← Anton, Bebas Neue, Inter ExtraBold (all SIL Open Font License)
├── models/         ← MediaPipe pose model (downloaded by setup.sh)
├── output/         ← finished reels, no-music versions, covers
└── work/           ← analysis + intermediates (not committed)
```

## Workflow

```bash
./setup.sh                                  # once: pip packages, EGL libs, pose model
python3 scripts/analyze.py                  # analyse everything in raw/
python3 scripts/analyze.py raw/x.mp4 --roi 0.1,0,0.75,0.8   # athlete small/far away: detect in that region
python3 scripts/peek.py raw/x.mp4 --start 26 --end 37 --every 0.5 --roi 0.2,0,0.6,0.55  # close look
#   -> work/<clip>/sheet.jpg  (look at these)   work/summary.md (best moments first)
python3 scripts/render.py plans/reel.json --preview   # fast half-res draft
python3 scripts/render.py plans/reel.json             # final
#   -> output/<name>.mp4, output/<name>_no_music.mp4, output/<name>_cover.jpg
```

1. **Look**: `analyze.py` runs MediaPipe Pose on every clip at 10 fps. It labels the body position
   (inverted = handstand/HSPU, horizontal = planche/lever/flag, hanging = pull-up/muscle-up,
   L-sit, upright), counts reps from shoulder-height cycles, finds static holds and scores each
   segment. It also draws a contact sheet with the skeleton on every frame. Claude reads the
   sheets (they are images) to confirm what each move actually is, because the labels are only
   geometry-based guesses.
2. **Plan**: Claude writes `plans/<name>.json`, which sets the hook, the order of moves, which beat
   each cut lands on, speed ramps, text and effects.
3. **Render**: `render.py` decodes only the frames it needs and keeps the athlete in frame with a
   body-tracking 9:16 crop (or uses a "fit" layout with a blurred background for wide moves such as
   planche, flags and levers). It generates optical-flow slow motion, then adds punches, shake,
   whips, glitch, flash, black-and-white and colour grading. libass burns in the text (hook,
   labels, rep counter, hold timer). The audio gets SFX, is normalised to −14 LUFS, and the file
   is exported as H.264/AAC with faststart. The renderer also writes a preview sheet with
   Instagram's UI zones shaded in red, so text placement can be checked.

## Research: doing this for free

### Seeing what's in the clips
| Tool | License | What it gives us |
|---|---|---|
| [MediaPipe Pose Landmarker](https://goo.gle/2Yct3FB) | Apache-2.0 | 33 body landmarks per frame, CPU-only. Basis for move detection, reps, holds and auto-crop. Used here. |
| Joint-angle state machines (as in [FormCheck](https://github.com/ctsc/FormCheck), [AutoRep](https://github.com/TylerVenner/AutoRep), [Exercise Recognition AI](https://github.com/chrisprasanna/Exercise_Recognition_AI)) | various | Proven approach for rep counting. `analyze.py` uses the same idea on shoulder height. |
| [Ultralytics YOLO workouts monitoring](https://docs.ultralytics.com/guides/workouts-monitoring) | AGPL-3.0 | Push-up and pull-up counters with angle thresholds. Good, but AGPL and needs a model download. |
| Claude vision on contact sheets | (this session) | Names the actual skill (tuck vs straddle planche, etc.), judges form and finds the "money shot". |
| PySceneDetect / `kino detect-scenes` | BSD / Apache-2.0 | Scene cuts, only needed if a clip is already a compilation. |
| [Whisper](https://dev.to/thinknimble/automatically-caption-your-videos-with-whisper-and-ffmpeg-3mmi) / [captions-cli](https://awesome.ecosyste.ms/projects/github.com%2Fjurczykpawel%2Fcaptions-cli) | MIT | Word-level captions if you talk in the clips. The model download is blocked in this cloud container, so this is optional. |

### Editing: MCP servers and engines
| Option | License / cost | Verdict |
|---|---|---|
| **ffmpeg + OpenCV + librosa** (this folder) | LGPL/GPL, Apache-2.0, ISC: free | Full control: pose-tracked crop, beat-locked speed ramps, optical-flow slow motion. **Used.** |
| [Kinocut (formerly mcp-video)](https://github.com/KyaniteLabs/kinocut) ([PyPI](https://pypi.org/project/mcp-video/), [listing](https://mcpservers.org/servers/kyanitelabs/mcp-video)) | Apache-2.0: free | Video-editing MCP server + `kino` CLI on top of ffmpeg: trim, merge, speed, colour grade, stabilize, subtitles, scene detection, Shorts/Reels repurposing. Installed and checked here (v2.2). Add it to Claude Code with `claude mcp add mcp-video -- uvx mcp-video`; it loads in the next session. A good fit for quick one-off edits. Our custom scripts go further on beat sync and tracking. |
| [video-creator/ffmpeg-mcp](https://enterprisedna.co/directories/mcp/video-creator-ffmpeg-mcp) | MIT: free | Small MCP (info, clip, concat). Too basic for a reel. |
| [DaVinci Resolve MCP (samuelgursky)](https://github.com/samuelgursky/davinci-resolve-mcp), [Tooflex](https://github.com/tooflex/davinci-resolve-mcp), [resolve-mcp](https://pypi.org/project/resolve-mcp/) | MIT, but needs Resolve **Studio** (paid) | Lets Claude drive Resolve on your own computer. |
| [davinci-resolve-lua-mcp](https://mcpservers.org/servers/saadk408/davinci-resolve-lua-mcp), [AI-bridge MCP](https://enterprisedna.co/directories/mcp/flamexnreal-davinci-resolve-ai-bridge-mcp) | free, works with free Resolve | Option if you want a GUI timeline to fine-tune on your laptop. Low adoption, so treat as experimental. |
| Higgsfield / Canva connectors (already attached to this account) | paid credits / proprietary | **Not used.** They aren't free or open source. |

### What makes calisthenics / gym reels perform (2026)
- **Hook in the first 1.5 s**: 3–8 words of on-screen text at 0 s and the payoff by 1.5–3 s; the sound
  should hit (beat drop / impact) in the same window ([upgrow](https://www.upgrow.com/blog/instagram-fitness-reels-meme-hook-guide), [motionbox](https://motionbox.io/blog/how-to-make-ai-instagram-reels-that-go-viral-in-2026)).
- **Beat-synced cuts + speed ramps**: fast → slow-mo at the peak of the rep → fast, with the speed change landing
  on a beat; the contrast drives replays ([earnedits](https://earnedits.com/?p=7281), [edicionvideopro](https://edicionvideopro.com/?p=2264)).
- **Dark, high-contrast grade**, beat-drop colour shifts (e.g. B&W intro → colour on the drop)
  ([opus.pro](https://www.opus.pro/blog/editing-aesthetics-dominating-short-form-2026), [filmora](https://filmora.wondershare.com/video-creative-tips/instagram-fitness-luts-high-contrast-look.html), [fiverr gym editors](https://fiverr.com/chaitanyaedit/edit-viral-gym-workout-reels)).
- **Rep counters / hold timers**, move labels, and a loopable ending (the last frame flows back into the hook).
- **Trending audio is added inside Instagram.** Songs picked from the in-app library link the reel to the
  sound's page (extra reach) and are licensed. So every render also exports `<name>_no_music.mp4` (SFX only, cut to
  the song's BPM) for adding the trending sound in-app, next to `<name>.mp4`, which has the royalty-free guide beat or a
  song file you provide.

## Edit plan reference (`plans/*.json`)
```jsonc
{
  "name": "reel_v1", "fps": 30, "grade": "moody",        // punchy | moody | gritty_bw | warm | none
  "music": {"synth": true, "bpm": 140, "intro_bars": 1},  // royalty-free guide beat, drop after 1 bar
  // or {"path": "music/song.mp3", "drop_at": 1.7}        // your file: librosa finds beats + the drop
  // or {"bpm": 128}                                      // grid only (for in-app trending audio)
  "segments": [
    {"clip": "raw/IMG_0001.MOV", "in": 3.2, "out": 6.0,   // source seconds ("out" optional)
     "beats": 4,                                         // length on the beat grid (or "dur": s)
     "speed": [[0,1.2],[0.4,0.3],[0.8,0.3],[0.9,1.6]],   // ramp keys: [position 0-1, speed]
     "crop": "auto", "zoom": [1.0, 1.15],                // auto|track|fit ; zoom number|[from,to]|"auto"
     "punch": 0.12, "beat_pulse": 0.05, "rep_pulse": 0.06, "shake": [0.0], "rep_shake": true,
     "flash": true, "glitch": true, "whip_in": true, "whip_out": true, "bw": true, "fade_out": 0.3,
     "impact": true, "whoosh": true, "riser": 1.5,       // synthesized SFX at the cut
     "sfx": [{"kind": "unlock", "at": 0.1}],           // extra SFX: whoosh impact tick unlock
     "gamma": 0.72,                                    // <1 brightens a backlit / dark clip
     "counter": {"suffix": ""},                          // rep counter from analysis reps
     "timer": {"from": 4.0, "to": 7.5},                  // hold timer (source seconds)
     "text": [{"text": "NO GYM. NO *EXCUSES*", "style": "hook", "anim": "words", "dur": 1.6}]}
  ],                                                     // styles: hook hook2 label big counter sub box tag
  "cover_t": 0.8                                         // *word* = yellow accent, ~word~ = struck out,
}                                                        // "pos": [x, y] places a text, → arrow supported
```

## Export specs
1080×1920, 30 fps, H.264 High 4.2, yuv420p, AAC 48 kHz 192 kb/s, −14 LUFS / −1.5 dBTP, `+faststart`.
The text stays out of the zones Instagram covers: the top 220 px, the bottom 420 px, and the button column on the right.

## Reel #1: Inverted hang unlocked (155 kg → 78 kg)
Made from the three clips shot on 3 Dec 2026 (rings session plus park B-roll). Plan: `plans/unlocked_reel.json`.

| File | What it is |
|---|---|
| `output/inverted_hang_unlocked.mp4` | Final reel: 15.4 s, 1080×1920, beat-synced royalty-free phonk-style track |
| `output/inverted_hang_unlocked_no_music.mp4` | The same cut with SFX only, for adding a trending sound in the Instagram app |
| `output/inverted_hang_unlocked_cover.jpg` | Cover frame |
| `output/inverted_hang_unlocked_caption.txt` | Caption, hashtags and posting checklist |

Story: result first (155→78 kg, upside down on the rings), then a rewind in black and white (empty rings: "at 155 kg I couldn't even
hang", "it took practice…"). The beat drops into colour as you kick up ("but I finally did it"), then come SKILL UNLOCKED with a chime,
a "worth it" slow-mo, and a looping outro on the empty rings ("if I can, so can you" and "what should I unlock next?").
