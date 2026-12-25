#!/usr/bin/env node
// The member's cover photos (studio/photos) and which piece each one fronted, so no photo opens two pieces inside 90
// days. A reel cover, a carousel's first slide, a thumbnail and a post graphic all count. Photos that don't show the
// member (a place, a desk, the tools of the trade, a sign) count too and keep the grid from repeating one face.
//
//   node photos.mjs pick   <studio-dir> [--n 8] [--days 90]     free photos, never-used first, then the longest ago
//   node photos.mjs check  <studio-dir> <photo> [--days 90]     exit 1 if it fronted something inside the window
//   node photos.mjs use    <studio-dir> <photo> --piece <id> [--channel reel|carousel|thumbnail|post] [--date YYYY-MM-DD]
//   node photos.mjs release <studio-dir> <photo> --piece <id>   a dropped piece gives its photo back
//   node photos.mjs report <studio-dir> [--days 90]             uses in the window, repeats, photos still free
//
// The record is studio/photos/used.json. <photo> is a path or a file name inside studio/photos.
import fs from "node:fs";
import path from "node:path";
import { args, die, findStudio, readJSON, writeJSON } from "./lib.mjs";

const o = args();
const [cmd, where, photoArg] = o._;
const studio = findStudio(where ?? process.cwd(), where);
if (!studio) die("No studio folder found. Run studio-setup first.");
const DIR = path.join(studio, "photos");
const LEDGER = path.join(DIR, "used.json");
const DAYS = Number(o.days ?? 90);
const today = new Date().toISOString().slice(0, 10);

function photos(dir = DIR) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) return photos(p);
    return /\.(jpe?g|png|webp|heic)$/i.test(e.name) ? [path.relative(DIR, p)] : [];
  });
}
const daysBetween = (a, b) => Math.round((new Date(b) - new Date(a)) / 86400000);
const ledger = () => readJSON(LEDGER, { uses: [] });
const save = (l) => { l.uses.sort((a, b) => a.date.localeCompare(b.date)); writeJSON(LEDGER, l); };
const lastUse = (l, key) => l.uses.filter((u) => u.photo === key).sort((a, b) => b.date.localeCompare(a.date))[0];
const recent = (u, ref = today) => u && daysBetween(u.date, ref) < DAYS;
function resolve(p) {
  if (!p) die("Name a photo.");
  const all = photos();
  const rel = fs.existsSync(p) ? path.relative(DIR, path.resolve(p)) : p;
  const hit = all.find((x) => x === rel) ?? all.find((x) => path.basename(x) === path.basename(p));
  if (!hit) die(`${p} is not in ${DIR}. Put cover photos there first.`);
  return hit;
}

const l = ledger();
if (cmd === "pick") {
  const free = photos().map((p) => ({ p, u: lastUse(l, p) })).filter((x) => !recent(x.u))
    .sort((a, b) => (a.u?.date ?? "0000").localeCompare(b.u?.date ?? "0000") || a.p.localeCompare(b.p));
  for (const { p, u } of free.slice(0, Number(o.n ?? 8))) console.log(JSON.stringify({ photo: path.join(DIR, p), last_used: u?.date ?? null }));
  console.error(`# ${free.length} free in the ${DAYS}-day window`);
} else if (cmd === "check") {
  const k = resolve(photoArg), u = lastUse(l, k);
  if (recent(u)) { console.log(`USED ${u.date} on ${u.piece} (${u.channel}): pick another`); process.exit(1); }
  console.log(u ? `free (last ${u.date} on ${u.piece})` : "free (never used)");
} else if (cmd === "use") {
  if (!o.piece) die("use needs --piece");
  const k = resolve(photoArg), date = o.date ?? today;
  l.uses = l.uses.filter((u) => !(u.photo === k && u.piece === o.piece));
  const other = lastUse(l, k);
  if (other && daysBetween(other.date, date) < DAYS) console.error(`WARNING: also on ${other.piece} (${other.date}), inside ${DAYS} days`);
  l.uses.push({ photo: k, piece: o.piece, channel: o.channel ?? "reel", date });
  save(l);
  console.log(`recorded ${k} on ${o.piece} (${date})`);
} else if (cmd === "release") {
  const k = resolve(photoArg), n = l.uses.length;
  l.uses = l.uses.filter((u) => !(u.photo === k && u.piece === o.piece));
  save(l);
  console.log(`released ${n - l.uses.length}`);
} else if (cmd === "report") {
  const r = l.uses.filter((u) => recent(u));
  const keys = new Set(r.map((u) => u.photo));
  console.log(`${r.length} uses in the last ${DAYS} days on ${keys.size} photos; ${photos().filter((p) => !keys.has(p)).length} photos free`);
  for (const k of keys) { const ps = r.filter((u) => u.photo === k); if (ps.length > 1) console.log("REPEAT:", k, ps.map((u) => u.piece).join(", ")); }
  if (photos().length - keys.size < 10) console.log("Fewer than 10 photos free: add more to studio/photos (places, desk, tools and signs count).");
} else {
  die("Usage: node photos.mjs pick|check|use|release|report <studio-dir> ...");
}
