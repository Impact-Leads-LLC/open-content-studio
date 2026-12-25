# Video: the house style every reel, short and episode holds

One show, one look. This is the bar the `producer` skill holds every video piece to: the brief before the edit, the
QC after it. The values in angle brackets come from your brand files, so the rules fit your look without editing
this file:

| Value | Where it comes from |
|---|---|
| `<heading font>` | `brand/palette.json` → `fonts.head` (covers, hooks, titles) |
| `<caption font>` | `brand/palette.json` → `fonts.caption` (a single heavy weight; captions, the hook, the photo cover) |
| `<body font>` | `brand/palette.json` → `fonts.body` (small rows and labels only) |
| `<board colour>` | `brand/palette.json` → `colors.board` (dark grounds, cards' backdrop, the wipe, the end card) |
| `<accent>` | `brand/palette.json` → `colors.accent` (the one accent: the key-word chip, the end card's button) |
| `<ink>` | `brand/palette.json` → `colors.ink` (type on the accent chip, the type cover's ground) |
| the call to action | `brand/settings.json` → `next_step` |

Change a rule in "Your changes" at the end. Rules written there beat everything above them.

## Every reel and short

| | Rule |
|---|---|
| Type | `<caption font>` for captions, the hook and the photo cover; `<heading font>` for titles and type covers; `<body font>` only for small rows and labels. No other faces in a video. |
| Colour | `<board colour>` for boards and dark grounds, white cards, `<accent>` as the one accent (the key-word chip, the end card's button). The room stays natural: no dark grade, no colour wash. |
| Cover | Every reel opens on its cover for 0.5 s, then cuts hard into the hook. Photo cover by default: the speaker's best frame (eyes open, a real expression), the cover line (2 to 8 words, the speaker's idea, a guest credited by name) under the chin in `<caption font>`, 1 to 3 key words on the `<accent>` chip in `<ink>`. A type cover (`<ink>` ground, the line in big caps) when no frame has a clean face. Every word inside y 420 to 1500 of 1920, the centre a 4:5 or 1:1 grid crop keeps, and never on a face. |
| Hook | The first spoken words are the hook, within 0.6 s of the cover. No warm-up, no interviewer question, no "so". The hook line stays up as big words for the first 2 to 3 s, in the cover's type, and leaves on or before the first cut. |
| Captions | Always on, `<caption font>`, white with a soft shadow, the key word in `<accent>` (on a flat `<accent>` chip, in `<ink>`, where the editor draws one). One caption line for the whole reel: every group on the same height, centred, through every shot, picture and the hook. Laid out once at final size: each word in its own box with a fixed gap, inside an 8 % margin each side, so nothing jumps, covers a neighbour or runs off the frame. A word fades in; it never scales. The line sits below every speaker's chin and ends above the bottom 18 % of the frame (the platforms' buttons and caption). Something busy behind it gets a stronger shadow or a soft dark band, never a new height. A group stays at least 0.3 s; the last group of a point stays at least 0.8 s after its last word. |
| Rhythm | A visual change every 2 to 4 s (a cut to the other framing, a box, a big word, a picture, a speaker change). No framing held over 6 s, except one planned rest after the densest moment. |
| Shots | No shot under 0.7 s, ever. Never a flip to a both-people shot while nobody speaks; that shot only for a reaction that matters, held at least 1.5 s. A cut lands on a word, never in silence. |
| Transitions | Three, each with one job. **Hard cut on the word** (0 frames): every speaker change and jump cut, the default. **`<board colour>` panel wipe** (6 frames in, 6 out, left to right): only into and out of B-roll and into the end card. **Push-in punch** (5 frames, the outgoing shot 100 to 110 % with a motion blur, then the cut): once per reel, at the turn. Nothing else: no `<accent>` in a transition (it belongs to the captions), no whip pans, no dissolves. |
| B-roll | Only the literal thing being said, on the word that names it: the guest on a stage when they say "presentation", the page itself when a site is named. Real photos and screens first, a real screenshot second, a generated still only when nothing real exists, never a real person's likeness. At most three a reel, 6 s apart, each held 2.5 to 3.0 s (a flash under 2.5 s reads as a mistake), in and out on the wipe, the voice and captions running on. Every picture moves and the move lands on the subject: a push of about 10 % toward the person, or a pull back from a face to reveal the whole picture, eased out. No wandering pan. A landscape picture sits whole in a white card on `<board colour>`; a picture that survives a 9:16 crop fills the frame. Never a small strip on black, never a blurred fill, never over the hook or the payoff line, never a slow zoom across a random part of a website. Zero is a fine answer; filler is not. |
| Big words | One or two a reel, on the hook or the turn. |
| Layout | When a box or card is up, it owns the top half and the speaker sits in a window in the bottom half that shows the whole head and shoulders with room above. The window never moves to make room and never sits under a box: nothing overlaps the speaker. |
| Motion | One loud thing at a time: a box, an effect, a picture and a name card never overlap. |
| Sound | Both voices level (within 3 LU of each other), each levelled on its own before the mix. The reel at about -14 LUFS integrated, true peak at or under -1 dB. No cough, throat clear or dead air over 0.6 s inside a line. Sound effects rare (about 3 to 6 a reel), soft swells only: nothing with a hard start or low end, which reads as a cough. |
| Words on screen | Cards and captions: the speaker's own words or the plain name of what's shown. The cover line and the opening big words are written as a hook (`hooks.md`, Cover lines), never a phrase lifted from the clip. No invented quotes, numbers or clients. Every on-screen word passes the `humanizer` check and `brand/banned.md`. |
| End | The end card on `<board colour>`, in on the wipe, with one door: the call to action from `brand/settings.json`, or the guest's episode for a guest clip. |

## Full episodes

**Shots**
- No shot under 2.0 s anywhere: the body, a teaser bite, between two graphics.
- The camera moves only for sustained speech: a new speaker holds the floor 1.2 s first. Silence, breaths,
  "mm-hmm", laughs and crosstalk belong to whoever had the floor. A mic 10 dB under the other is bleed, not speech.
- The wide (both people) only for 3 s or more of talking over each other, or a planned 4 s cutaway at a real pause in a
  long answer (about every 28 s, never within 5 s of a graphic or a photo).
- Cut a speaker change inside the pause, up to 0.3 s before the first word.
- No cut within 2 s of a graphic going in or out, or in the first or last 2 s of a teaser bite.

**Transitions**: a speaker change is a 4-frame soft cut; to or from the wide, an 8-frame dissolve; never a long
(24-frame or more) dissolve inside the conversation. Graphics move in 0.7 s, eased; photos fade in 0.35 s.

**Sound**
- Never cut a word. A noise on the listener's mic while the other talks is muted on that mic only, with 20 ms ramps.
- A cough inside a speaker's own turn, in a pause of 0.4 s or more, is cut out with a 30 ms fade and hidden by the next
  camera change. Laughs and "mm-hmm" stay. Keep the list in the episode's `coughs.json`, so one can be added by time.
- A mute covers the whole noise, start to tail. The episode sits at about -16 LUFS.

**Captions** (the reel rule, laid out per page)
- Every word placed once per page, where it stays. Nothing scales inside a line; a word fades in. The code picks the
  line breaks: two balanced lines at most per page.
- A highlight box's real width (text, padding, shadow) is reserved, with a gap each side; any pop is 110 % at most,
  around the word's own centre.
- Every page inside an 8 % margin each side; a page that won't fit two lines becomes two pages. Two pages never show at
  once.
- Every line on screen at least 1.2 s and readable at 3 words a second; it holds 0.6 s after its last word. Short
  tails join their neighbour; one- or two-word crosstalk from the listener is left out.

**B-roll**
- Only the literal thing being said, on the word that names it. No scrolling through websites: a site appears only
  when that page is the subject, as a held, framed still.
- The guest's real photos with a slow 3 % push toward the subject. Nothing that repeats what's already on screen.

## Your changes
<!-- Rules here beat everything above. For example: "captions in capitals", "no B-roll on my reels", "my reels end on
     the newsletter, not the call". -->
