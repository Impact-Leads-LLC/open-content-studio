#!/usr/bin/env node
// Puts the reel's cover on screen for its first half second, then cuts hard into the hook (the house style in
// playbooks/video.md): the profile grid and the opening show the same title.
//
//   node coverflash.mjs <piece>/reel.mp4 <piece>/cover.png [--hold 0.5]
//
// Keeps the reel without the cover as reel-body.mp4 and always builds from it, so running it again with a new cover
// is safe. Writes reel.mp4, and records the hold in reel.json ("cover": { "file", "hold" }).
import fs from "node:fs";
import path from "node:path";
import { args, die, ffmpeg, need, run, probe, exists, readJSON, writeJSON } from "./lib.mjs";

const o = args();
const usage = "Usage: node coverflash.mjs <piece>/reel.mp4 <piece>/cover.png [--hold 0.5]";
const reel = o._[0] ? path.resolve(o._[0]) : die(usage);
const cover = o._[1] ? path.resolve(o._[1]) : die(usage);
if (!exists(reel)) die(`No reel at ${reel}`);
if (!exists(cover)) die(`No cover at ${cover}. Make one with the cover skill first.`);
const hold = Number(o.hold ?? 0.5);
if (!(hold > 0 && hold <= 2)) die("--hold is in seconds, between 0.1 and 2.");
const F = need(ffmpeg(), "ffmpeg");
const dir = path.dirname(reel);
const body = path.join(dir, "reel-body.mp4");
if (!exists(body)) fs.copyFileSync(reel, body);
const info = probe(body);
const W = info.width || 1080, H = info.height || 1920;
const tmp = path.join(dir, "reel-cover.tmp.mp4");
run(F, ["-v", "error", "-y",
  "-loop", "1", "-framerate", "30", "-t", String(hold), "-i", cover,
  "-f", "lavfi", "-t", String(hold), "-i", "anullsrc=r=48000:cl=stereo",
  "-i", body,
  "-filter_complex",
  `[0:v]scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},setsar=1,fps=30,format=yuv420p[cv];` +
  `[2:v]setsar=1,fps=30,format=yuv420p[bv];[2:a]aresample=48000,aformat=channel_layouts=stereo[ba];` +
  `[cv][1:a][bv][ba]concat=n=2:v=1:a=1[v][a]`,
  "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
  "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp]);
fs.renameSync(tmp, reel);
const rj = path.join(dir, "reel.json");
if (exists(rj)) { const j = readJSON(rj); j.cover = { file: path.basename(cover), hold }; j.duration = Math.round(probe(reel).duration * 100) / 100; writeJSON(rj, j); }
console.log(`reel: ${reel} (cover for ${hold} s, then the hook; without the cover: ${path.basename(body)})`);
