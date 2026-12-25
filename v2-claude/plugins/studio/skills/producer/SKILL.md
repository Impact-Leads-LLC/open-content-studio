---
name: producer
description: "The producer for every video piece (reels, shorts, full episodes): one look and one bar across all of them. Before the edit it writes a half-page brief (the idea, the hook line, the payoff, the cover, the B-roll list, the sound); after it, it runs qc.py on the finished file (cover, flash cuts, caption read time and one caption line, loudness, voices level, dead air, coughs, B-roll holds, contact sheets) and looks at every frame before the member sees anything. Holds the member's video house style in playbooks/video.md. Use for: produce this, QC this video, is this reel ready, check this episode, before cutting any reel and before any first look."
---

# Producer

The producer owns cohesion and the bar. It does not edit: the `reel` skill (and the member's own editor, or the full
tool's reel engine) does the cutting. The producer writes the brief before the cut and runs the QC after it, so every
reel, short and episode looks and sounds like one show.

**Rules.** The house style is the member's `studio/playbooks/video.md` (when it's missing, the plugin's
`templates/playbooks/video.md`). Its values in angle brackets come from `studio/brand/palette.json` (fonts, the board
colour, the accent, ink) and `brand/settings.json` (the call to action), so a new brand needs no edits to the rules.
What wins: `brand/banned.md` > the playbook's "Your changes" > the rest of `video.md` and `reels.md` > this skill.

**Scripts.** `P="<this skill's base directory>/scripts"`, `S="<this skill's base directory>/../../scripts"`. The QC
needs ffmpeg and Python 3 with Pillow (`python3 -m pip install pillow`); the cough check also uses whisper.cpp, which
`node "$S/doctor.mjs"` checks. Run it in the Code tab.

## 1. Before the edit: the brief

Write `<piece>/brief.md` (half a page) before the cut, and read it back against `video.md`:

1. **The piece**: reel, short or episode; the source and the stretch; the length target (reels 20 to 75 s, most
   25 to 50).
2. **The idea**: one plain sentence the viewer leaves with.
3. **The hook line**: the first words heard, from the transcript, and why they stop a scroll. No warm-up, no
   interviewer question.
4. **The payoff line**: the line it lands on. Nothing covers it (no B-roll, no box).
5. **The cover**: the line (2 to 8 words, from the `hooks` skill, written as the payoff a stranger wants, never a
   phrase lifted from the clip: see `studio/playbooks/hooks.md`, Cover lines), its 1 to 3 key words for the accent
   chip, photo or type, and which photo: `node "$S/photos.mjs" pick <studio>` (none used in the last 90 days), then
   `photos.mjs use <studio> <photo> --piece <id>`. A photo without the member (a place, a desk, a sign) counts; the
   words go on its empty space. The same promise goes on screen as big words for the first 2 to 3 s.
6. **B-roll list**: each picture with the word that triggers it, its time, the real file it shows and why it is the
   literal thing. Look in the episode's `broll/` folder and the member's library first. Zero is a fine answer; filler
   is not. (The studio's own `reel.mjs` adds no B-roll: the list goes to whoever finishes the reel in an editor.)
7. **Sound**: who speaks; whether each voice was levelled (reel.mjs levels by default); any cough, throat clear or
   crosstalk heard in the transcript to cut around.
8. **Known risks**: a short join (a part under 0.7 s is a flash cut), a speaker change mid-line, a guest close to the
   camera (the cover may need to go type).

Then hand off to the `reel` skill (or the member's editor) with the stretch, the hook line, the cover and the payoff.

## 2. After the edit: the QC, before the member sees anything

```bash
python3 "$P/qc.py" <video.mp4> --out <piece>/qc [--no-cover] [--kind reel|episode]
```

It writes `qc.md`, `qc.json` and contact sheets (a frame every 0.5 s, stamped with its time; every 5 s past three
minutes). It checks: the 0.5 s cover and the hard cut after it, flash cuts under 0.7 s, loudness (-14 LUFS reels, -16
episodes, true peak -1 dB), dead air over 0.6 s, coughs (whisper.cpp's non-speech marks). With the full tool's reel
engine (`--engine <job>/stack-engine/reel`) it also checks the camera's shot list, caption read time, the caption
layout and the one caption line, voices level by speaker, the rhythm and every B-roll hold. `--no-cover` for a reel
made without the cover frame (a warning, not a pass).

The 0.5 s sheets miss motion, so also pull a 10 fps sheet of the caption band and of every B-roll window and
transition:

```bash
ffmpeg -i <video.mp4> -vf "fps=10,crop=1080:520:0:1140,scale=432:208,tile=5x10" <piece>/qc/band-%02d.jpg
```

Then look at every frame yourself:

- a word on a face (the cover, captions over a picture, a box);
- captions that jump height, cover each other or run off the frame;
- a B-roll picture that isn't the thing said, held under 2.5 s, not moving, soft, or cropping a face in half;
- a box or word touching an edge, two things fighting for attention;
- the cover: the right line, the key words on the accent chip, the face clear, a guest credited. The line is a hook,
  not a quote from the clip; `photos.mjs check` passes (not on another piece in the last 90 days);
- a box or card touching the speaker: boxes own the top half, the speaker the bottom half, never on top of each other;

A FAIL or a flaw you can see is fixed and the piece made again, or it isn't shown. Never show a known defect with a
caveat. A WARN is read and either fixed or explained in one line. Then the first look goes to the member with the QC
table under it.

**Episodes.** Use `video.md`'s "Full episodes" rules, and add: a 0.25 s frame sheet of the first minute and around every
graphic (look for any shot under 2 s and any camera flip while nobody speaks), 10 fps caption-band sheets of the teaser,
the shot list with lengths, and the cough list with final times for the member's ear. Anything that can't be measured
(sound by ear) is named in the first look, with the times.

## 3. Changing the rules

- The member's house style lives in `studio/playbooks/video.md`; reel cutting in `reels.md`. When the member rules on
  something ("hold pictures longer", "captions in capitals", "no B-roll"), write it in that file's "Your changes", the
  same day, and say what changed. When they keep asking for the same fix, offer to make it a rule.
- Their colours and fonts change in `studio/brand/palette.json`; the call to action in `brand/settings.json`. The
  rules pick them up with no other edit.
- To go back to the default, say "reset my video playbook". The originals live in the plugin's
  `templates/playbooks/`.

The measured reference behind the numbers is in `references/reference-reel.md`.
