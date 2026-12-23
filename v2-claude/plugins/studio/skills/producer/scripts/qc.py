#!/usr/bin/env python3
"""The producer's final QC on a finished video (a reel, a short or a full podcast episode).

Usage:
  python3 qc.py <video.mp4> [--engine <job>/stack-engine/reel] [--out <folder>] [--kind reel|episode] [--no-cover]

Works on any finished file: a reel from the studio's reel.mjs, one from the member's own editor, or one from the full
tool's reel engine. --engine (the engine's reel folder) adds the engine's own records; leave it out otherwise.
--no-cover: a reel made without the 0.5 s cover frame (the cover check becomes a warning).
Needs ffmpeg and Pillow; the cough check also needs whisper.cpp (whisper-cli) and a model (WHISPER_MODEL, or one in
~/.cache/whisper, ~/.cache/whisper.cpp, ~/whisper-models or Homebrew's share folder).

What it checks, from the file itself (and from the reel engine's own records when --engine is given):
  cover     the first 0.5 s is one still frame and the video cuts at 0.5 s (reels and shorts); the cover's words sit
            inside y 420-1500 and off the face (work/cover.json)
  cuts      no shot under 0.7 s (scene cuts in the file; with --engine, the camera's own shot list too)
  captions  no caption group on screen under 0.5 s (--engine: index.html); caption layout: no word box (chip included)
            touches another (gap at least 0.2 em), every box inside an 8 % side margin, no word entry that changes size
            (scale) or two groups on screen at once; caption line: every group on the same top y and centred on the
            same x for the whole reel (--engine: plan_out.json "captions", index.html word tweens)
  audio     about -14 LUFS integrated (reels) / -16 (episodes), true peak at or under -1 dB, no dead air over 0.6 s
            inside speech, voices level within 3 LU of each other (--engine: who speaks when, from plan_out.json)
  coughs    whisper-cli's non-speech tokens (cough, throat, sneeze) in the audio
  B-roll    each picture holds 2.5-3.0 s (FAIL under 2.5), at most three, 6 s apart, off the hook and the payoff, each with
            a reason
            (--engine: plan_out.json)
  frames    a contact sheet: one frame every 0.5 s (every 5 s for anything over 3 minutes), each stamped with its time

Writes <out>/qc.md, qc.json and contact-*.jpg. Exit 1 when anything FAILs. It reports; it never edits the video.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--engine", help="the reel engine's reel folder (<job>/stack-engine/reel)")
ap.add_argument("--out")
ap.add_argument("--kind", choices=["reel", "episode"], default=None)
ap.add_argument("--no-cover", action="store_true", help="the reel has no 0.5 s cover frame")
args = ap.parse_args()
V = Path(args.video).resolve()
OUT = Path(args.out or V.parent / f"{V.stem}-qc").resolve()
OUT.mkdir(parents=True, exist_ok=True)
ENG = Path(args.engine).resolve() if args.engine else None


def find_model():
    env = os.environ.get("WHISPER_MODEL")
    if env and Path(env).exists():
        return Path(env)
    H = Path.home()
    dirs = [H / ".cache/whisper", H / ".cache/whisper.cpp", H / ".cache/hyperframes/whisper/models", H / "whisper-models",
            Path("/opt/homebrew/share/whisper-cpp"), Path("/usr/local/share/whisper-cpp")]
    found = [f for d in dirs if d.is_dir() for f in d.glob("ggml-*.bin")]
    rank = lambda f: (30 if "small" in f.name else 25 if "medium" in f.name else 20 if "base" in f.name else 15 if "large" in f.name else 10) + (5 if ".en" in f.name else 0)
    return max(found, key=rank) if found else None


WHISPER_MODEL = find_model()
WHISPER = shutil.which("whisper-cli") or shutil.which("whisper-cpp")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(entries, stream=None):
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", stream] if stream else []) + ["-show_entries", entries, "-of", "json", str(V)]
    return json.loads(run(cmd).stdout or "{}")


DUR = float(probe("format=duration")["format"]["duration"])
KIND = args.kind or ("episode" if DUR > 180 else "reel")
R = {"video": str(V), "kind": KIND, "duration": round(DUR, 2), "checks": []}


def check(name, ok, detail, warn=False):
    R["checks"].append({"check": name, "result": "PASS" if ok else ("WARN" if warn else "FAIL"), "detail": detail})


def eng(p):
    f = ENG / p if ENG else None
    return f if f and f.exists() else None


cover_info = json.loads(eng("work/cover.json").read_text()) if eng("work/cover.json") else {}
HOLD = float(cover_info.get("hold", 0.5)) if KIND == "reel" and not args.no_cover else 0.0
END_CARD = 3.7 if ENG else 0.0      # the full tool's reel engine ends on a 3.7 s end card
plan_out = json.loads(eng("plan_out.json").read_text()) if eng("plan_out.json") else {}

# ---- frames + contact sheet -------------------------------------------------------------------------------------------
step = 0.5 if DUR <= 180 else 5.0
tmp = Path(tempfile.mkdtemp())
run(["ffmpeg", "-v", "error", "-y", "-i", str(V), "-vf", f"fps=1/{step},scale=216:-2", str(tmp / "f%05d.jpg")])
frames = sorted(tmp.glob("f*.jpg"))
COLS, PER = 10, 60
for sheet_i in range(math.ceil(len(frames) / PER)):
    chunk = frames[sheet_i * PER:(sheet_i + 1) * PER]
    if not chunk:
        break
    w, h = Image.open(chunk[0]).size
    rows = math.ceil(len(chunk) / COLS)
    img = Image.new("RGB", (COLS * w, rows * (h + 22)), "white")
    d = ImageDraw.Draw(img)
    for k, f in enumerate(chunk):
        t = (sheet_i * PER + k) * step
        x, y = (k % COLS) * w, (k // COLS) * (h + 22)
        img.paste(Image.open(f), (x, y + 22))
        d.text((x + 4, y + 4), f"{t:.1f}s", fill="black")
    img.save(OUT / f"contact-{sheet_i + 1}.jpg", quality=82)
R["contact_sheets"] = sorted(str(p) for p in OUT.glob("contact-*.jpg"))

# ---- cover ------------------------------------------------------------------------------------------------------------
if KIND == "reel" and args.no_cover:
    check("cover", False, "made without the 0.5 s cover frame (--no-cover): the grid shows whatever frame comes first", warn=True)
if KIND == "reel" and not args.no_cover:
    def grab(t):
        p = tmp / f"c{t:.2f}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(V), "-frames:v", "1", "-vf", "scale=270:-2", str(p)])
        return Image.open(p).convert("L") if p.exists() else None

    def diff(a, b):
        if a is None or b is None:
            return 999
        pa, pb = list(a.tobytes()), list(b.tobytes())
        return sum(abs(x - y) for x, y in zip(pa, pb)) / len(pa)

    a, b, c = grab(0.03), grab(HOLD - 0.06), grab(HOLD + 0.05)
    still, cut = diff(a, b), diff(b, c)
    check("cover", still < 2.0 and cut > 6.0, f"first {HOLD} s still (change {still:.1f}), cut into the reel at {HOLD} s (change {cut:.1f})")
    if cover_info:
        wy = cover_info.get("words_y") or [0, 0]
        grid = cover_info.get("grid") or [420, 1500]
        inside = grid[0] <= wy[0] and wy[1] <= grid[1]
        face = cover_info.get("face")
        on_face = bool(face) and not (wy[0] >= face[3] or wy[1] <= face[1])
        check("cover words", inside and not on_face,
              f"{cover_info.get('style')} cover, '{cover_info.get('line')}', words y {wy[0]}-{wy[1]} (grid {grid[0]}-{grid[1]})"
              + (", ON THE FACE" if on_face else ""))

# ---- cuts -------------------------------------------------------------------------------------------------------------
sc = run(["ffmpeg", "-i", str(V), "-vf", "scale=270:-2,select='gt(scene,0.10)',showinfo", "-an", "-f", "null", "-"]).stderr
cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", sc)]
merged = []
for t in cuts:
    if not merged or t - merged[-1] > 0.15:
        merged.append(t)
bounds = [0.0] + merged + [DUR]
shots = [(round(bounds[i], 2), round(bounds[i + 1] - bounds[i], 2)) for i in range(len(bounds) - 1)]
flash = [s for s in shots if s[1] < 0.7 and not (KIND == "reel" and s[0] < HOLD + 0.05) and s[0] + s[1] < DUR - 0.05]
R["scene_cuts"] = merged
# a box wiping in or a caption chip can read as a "cut" here; the engine's shot list below is the camera's truth
check("flash cuts (file)", not flash, f"{len(merged)} scene changes; under 0.7 s: " + (", ".join(f"{t}s ({d}s)" for t, d in flash) or "none"), warn=True)
if plan_out.get("shots"):
    cam = sorted(plan_out["shots"], key=lambda s: s["at"])
    vid = DUR - HOLD - END_CARD
    lens = [(s["at"], (cam[i + 1]["at"] if i + 1 < len(cam) else vid) - s["at"], s["shot"]) for i, s in enumerate(cam)]
    short = [(round(a + HOLD, 2), round(d, 2), n) for a, d, n in lens if d < 0.7]
    longest = max(lens, key=lambda x: x[1]) if lens else (0, 0, "")
    check("flash cuts (camera)", not short, f"{len(cam)} camera shots; under 0.7 s: " + (", ".join(f"{t}s {n} ({d}s)" for t, d, n in short) or "none")
          + f"; longest {longest[1]:.1f} s at {longest[0] + HOLD:.1f}s")

# ---- rhythm: the longest stretch with nothing new on screen ----------------------------------------------------------------
if plan_out.get("shots") is not None:
    ev = [HOLD] + [s["at"] + HOLD for s in plan_out.get("shots") or []] + merged
    for gid, kind, a, b in (plan_out.get("effects") or {}).get("placed") or []:
        ev += [a + HOLD, b + HOLD]
    for a, b, *_ in (plan_out.get("effects") or {}).get("broll") or []:
        ev += [a + HOLD, b + HOLD]
    body_end = DUR - END_CARD
    ev = sorted(t for t in ev if t <= body_end) + [body_end]
    gaps = sorted(((round(ev[i + 1] - ev[i], 1), round(ev[i], 1)) for i in range(len(ev) - 1)), reverse=True)
    long_ = [(d, t) for d, t in gaps if d > 6.0]
    check("rhythm", len(long_) <= 1, "longest stretches with nothing new: " + ", ".join(f"{d}s from {t}s" for d, t in gaps[:3])
          + " (one rest beat over 6 s is allowed)", warn=True)

# ---- captions ---------------------------------------------------------------------------------------------------------
if eng("index.html"):
    html = eng("index.html").read_text()
    groups = re.findall(r'id="cg(\d+)" data-start="([0-9.]+)" data-duration="([0-9.]+)"[^>]*>(.*?)</div></div>', html)
    groups = sorted(((float(st), float(du), re.sub(r"<[^>]+>", " ", inner).split()) for _, st, du, inner in groups), key=lambda g: g[0])
    flashes, snaps = [], []
    for i, (st, du, words) in enumerate(groups):
        nxt = groups[i + 1][0] if i + 1 < len(groups) else None
        end_of_point = nxt is None or nxt - (st + du) > 0.25        # nothing follows straight away: a point just ended
        if du < 0.3:
            flashes.append(f"{st + HOLD:.2f}s '{' '.join(words)}' {du:.2f}s")
        elif end_of_point and du < (0.6 if nxt is None else max(0.8, 0.25 * len(words))):   # the last line meets the end card
            snaps.append(f"{st + HOLD:.2f}s '{' '.join(words)}' {du:.2f}s")
    check("caption read time", not flashes and not snaps,
          f"{len(groups)} caption groups; flashes under 0.3 s: " + ("; ".join(flashes) or "none")
          + "; end of a point under 0.8 s: " + ("; ".join(snaps) or "none"))

# ---- caption layout: words never touch, never leave the line, never change size ----------------------------------------
# Found on a real episode: a highlight word covering its neighbours, captions bouncing, the last word running off the
# frame. The engine lays each group out once at its final size and
# writes the boxes to plan_out.json; a word's entry may fade and rise inside its own box, never scale.
if eng("index.html") and plan_out.get("captions") is not None:
    W_ = 1080
    lo_x, hi_x = 0.08 * W_, 0.92 * W_
    bad = []
    for c in plan_out["captions"]:
        ws, gap_min = c["words"], 0.2 * c["size"]
        label = f"{c['t0'] + HOLD:.2f}s '{' '.join(w['text'] for w in ws)}'"
        for a, b in zip(ws, ws[1:]):
            if b["x0"] - a["x1"] < gap_min:
                bad.append(f"{label}: '{a['text']}' and '{b['text']}' {b['x0'] - a['x1']:.0f}px apart")
        if ws and (ws[0]["x0"] < lo_x - 0.5 or ws[-1]["x1"] > hi_x + 0.5):
            bad.append(f"{label}: x {ws[0]['x0']:.0f}-{ws[-1]['x1']:.0f} outside {lo_x:.0f}-{hi_x:.0f}")
        if (c.get("enter") or {}).get("scale", 1.0) != 1.0:
            bad.append(f"{label}: words scale on entry")
    caps = sorted(plan_out["captions"], key=lambda c: c["t0"])
    for a, b in zip(caps, caps[1:]):
        if b["t0"] < a["t1"] - 0.01:
            bad.append(f"{a['t0'] + HOLD:.2f}s: two caption groups on screen together")
    html_ = eng("index.html").read_text()
    scaled = [m for m in re.findall(r'#w\d+_\d+["\'][^;\n]*', html_) if "scale" in m]
    if scaled:
        bad.append(f"{len(scaled)} word tween(s) change scale")
    check("caption layout", not bad, f"{len(plan_out['captions'])} groups, {sum(len(c['words']) for c in plan_out['captions'])} words; "
          + ("; ".join(bad[:8]) + (f" (+{len(bad) - 8} more)" if len(bad) > 8 else "") if bad else
             "no word box closer than 0.2 em to another, all inside the 8 % margins, entries fade and rise without scaling"))
if plan_out.get("captions"):
    # one caption line for the whole reel: one top y and one centre x for every group, zero variance
    tops = sorted({c["top"] for c in plan_out["captions"]})
    mids = sorted({round((c["words"][0]["x0"] + c["words"][-1]["x1"]) / 2) for c in plan_out["captions"] if c["words"]})
    ok_line = len(tops) == 1 and len(mids) == 1 and abs(mids[0] - 540) <= 1
    check("caption line", ok_line, f"top y {', '.join(map(str, tops))}; centre x {', '.join(map(str, mids))}"
          + ("" if ok_line else " (every group must sit on one y and one axis, x 540)")
          + (f"; block ends at y {tops[-1] + 88} (bottom UI starts at 1574)" if tops else ""))
    if tops and tops[-1] + 88 > 1574:
        check("caption line in the safe area", False, f"block ends at y {tops[-1] + 88}, inside the platforms' bottom UI (over 1574)")
elif eng("index.html"):
    check("caption layout", False, "plan_out.json has no caption layout (an older engine): check the band by eye", warn=True)

# ---- audio ------------------------------------------------------------------------------------------------------------
has_audio = bool(probe("stream=index", "a").get("streams"))
if has_audio:
    eb = run(["ffmpeg", "-nostats", "-i", str(V), "-af", "ebur128=peak=true:metadata=1", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", eb)
    TP = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", eb)
    integ = float(I[-1]) if I else None
    peak = float(TP[-1]) if TP else None
    target = -14.0 if KIND == "reel" else -16.0
    check("loudness", integ is not None and abs(integ - target) <= 1.5 and (peak is None or peak <= -0.9),
          f"{integ} LUFS integrated (target {target}), true peak {peak} dBFS (max -1)")
    # short-term loudness every 0.1 s, for dead air and the speaker levels
    st = run(["ffmpeg", "-nostats", "-i", str(V), "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M", "-f", "null", "-"]).stderr
    pts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", st)]
    def num(x):
        try:
            v = float(x)
            return v if math.isfinite(v) else -120.0
        except ValueError:
            return -120.0
    mom = [num(x) for x in re.findall(r"lavfi\.r128\.M=(\S+)", st)]
    M = list(zip(pts, mom))
    sil = run(["ffmpeg", "-i", str(V), "-af", "silencedetect=n=-42dB:d=0.6", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", sil)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", sil)]
    tail = END_CARD if KIND == "reel" else 0
    gaps = [(round(a, 2), round(b - a, 2)) for a, b in zip(starts, ends) if a > HOLD + 0.2 and b < DUR - tail - 0.2]
    check("dead air", not gaps, "silences over 0.6 s inside the speech: " + (", ".join(f"{a}s ({d}s)" for a, d in gaps) or "none"), warn=True)
    said = plan_out.get("said") or []
    if said and M:
        lv = {}
        for i, s in enumerate(said):
            a = s["at"] + HOLD
            b = (said[i + 1]["at"] + HOLD) if i + 1 < len(said) else DUR - END_CARD
            vals = [v for t, v in M if a <= t < b and v > -40]
            if vals:
                lv.setdefault(s.get("who") or "?", []).extend(vals)
        means = {k: round(10 * math.log10(sum(10 ** (v / 10) for v in vals) / len(vals)), 1) for k, vals in lv.items()}
        spread = (max(means.values()) - min(means.values())) if len(means) > 1 else 0
        check("voices level", spread <= 3.0, "speech loudness by speaker: " + ", ".join(f"{k} {v} LUFS" for k, v in means.items()) + f" (spread {spread:.1f} LU, max 3)")
    # coughs and throat clears: whisper writes them as non-speech tokens when they are not suppressed
    if WHISPER and WHISPER_MODEL:
        wav = tmp / "a.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(V), "-ar", "16000", "-ac", "1", str(wav)])
        wr = run([WHISPER, "-m", str(WHISPER_MODEL), "-f", str(wav), "-np"]).stdout
        hits = []
        for line in wr.splitlines():
            mm = re.match(r"\[(\d+):(\d+):([0-9.]+) --> [^\]]+\]\s*(.*)", line)
            if mm and re.search(r"cough|throat|sneez|\(clears|\[clears", mm.group(4), re.I):
                hits.append(f"{int(mm.group(1)) * 3600 + int(mm.group(2)) * 60 + float(mm.group(3)):.1f}s {mm.group(4).strip()[:40]}")
        (OUT / "heard.txt").write_text(wr)
        check("coughs", not hits, "non-speech found: " + ("; ".join(hits) or "none") + " (whisper-cli; listen to any hit)")
    else:
        check("coughs", False, "whisper.cpp or a model missing: not checked (node doctor.mjs shows how to add them)", warn=True)

# ---- B-roll -----------------------------------------------------------------------------------------------------------
br = (plan_out.get("effects") or {}).get("broll")
if br is not None:
    probs = []
    vid = DUR - HOLD - END_CARD
    for i, (a, b, srcname, why) in enumerate(br):
        d = b - a
        if d < 2.5 - 0.02:
            probs.append(f"{srcname} {d:.2f}s long (a picture holds at least 2.5 s)")
        elif d > 3.0 + 0.05:
            probs.append(f"{srcname} {d:.2f}s long (3.0 s at most)")
        if a < 3.0 or b > vid - 3.5:
            probs.append(f"{srcname} on the hook or payoff ({a:.1f}s)")
        if i and a - br[i - 1][1] < 6.0:
            probs.append(f"{srcname} under 6 s after the last")
        if not why.strip():
            probs.append(f"{srcname} has no reason")
    if len(br) > 3:
        probs.append(f"{len(br)} blips (max 3)")
    check("B-roll", not probs, f"{len(br)} blip(s): " + ("; ".join(f"{a + HOLD:.1f}-{b + HOLD:.1f}s {s} ({w})" for a, b, s, w in br) or "none")
          + (" | " + "; ".join(probs) if probs else ""))
    for s in (plan_out.get("effects") or {}).get("skipped") or []:
        if s.startswith("broll"):
            R["checks"].append({"check": "B-roll left out", "result": "WARN", "detail": s})

# ---- report -------------------------------------------------------------------------------------------------------------
fails = [c for c in R["checks"] if c["result"] == "FAIL"]
(OUT / "qc.json").write_text(json.dumps(R, indent=1))
md = [f"# QC: {V.name}", "", f"{KIND}, {DUR:.1f} s. Contact sheets: " + ", ".join(Path(p).name for p in R["contact_sheets"]), "",
      "| Check | Result | Detail |", "|---|---|---|"]
md += [f"| {c['check']} | {c['result']} | {c['detail'].replace('|', '/')} |" for c in R["checks"]]
md += ["", "Look at every contact sheet frame too: words on faces, cut-out edges, boxes that clip, a blip that isn't the thing said."]
(OUT / "qc.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if fails else 0)
