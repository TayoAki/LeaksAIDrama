# Episode 1 — Are We Following the Process?

Checked on Dec 19, 2026 against the advice we gathered: the AI filmmaking experts' working order ([`ai-filmmaking-lessons.md`](ai-filmmaking-lessons.md)), the *I, Tonya* lessons and format v2's rules ([`format-v2.md`](format-v2.md)), and the vertical-drama rules ([`README.md`](README.md)). The evidence is the Episode 1 animatic's shot list and timing sheet ([`animatic/`](animatic/README.md)) and the Episode 1 files.

## Short answer

**Partly.** We've done step 3 of the experts' six-step order, the animatic, and done it well. But steps 1 and 2 aren't finished: there's no human voice yet and no locked cast. We also jumped ahead to step 5 (test renders) before any of that. The test renders were cheap and useful as a check of what the tools can do, but they were made in the old format. Episode 1 now exists in two versions that disagree.

## The experts' order, step by step

| # | What the experts say to do | Where Episode 1 is | Status |
|---|---|---|---|
| 1 | Lock the script and record a scratch VO **with a human voice** | Your VO is locked word for word, and the added on-camera lines are drafted. But the scratch VO is a **computer voice**, and one Episode 1 story question is still open: where they really met (the club scenes, beats 6–7, rest on my guess). | **Partly done** |
| 2 | **Lock the cast:** approved reference images for every character, including the licensed NeNe reference, before rendering | The only references are **stand-ins for the 1995 looks** (NeNe, THE MAN, Dee, the apartment, his house, the gun). Episode 1 also needs **NeNe at 20, THE MAN at 26, his mama, and present-day NeNe**, and none of those exist. No licensed NeNe reference. | **Not done** |
| 3 | Build an **animatic** from stills timed to the VO, with sound, and fix the story there | Built, given a notes pass and a cohesion pass on Dec 19 (continuous sound, temp score, consistent characters, year cards, the narrator returning): now 2:26, 59 shots. Still to come: your notes, and a re-cut once a human VO is recorded. | **Done (2 passes)** |
| 4 | Decide what to **film or record for real** and what to generate | Not decided. Episode 1 opens on the present-day confessional, which only works with NeNe's own face and voice, or a performer, and her consent. | **Not done** |
| 5 | **Render** with 3–5 takes per shot, a quality check on emotional beats, and more than one model for faces | Five test clips rendered ($2.72), but in the **old v1 format** (one long camera move between two images). The render script can't yet make v2's clips (reference images plus cuts inside a clip), and Sand AI's reference-mode request format isn't verified. No second model tested. | **Too early (done out of order)** |
| 6 | Edit, mix and grade, then show to real viewers | Not started | Not yet |

**Out of order:** making keyframes and test renders before the animatic and the cast lock is the opposite of the experts' sequence. It was a small, deliberate capability test ($4.95 in images and renders) and it taught us real things (the prompts and images must agree; MAGI-2 handles moves and cuts). But nothing more should be rendered until steps 1, 2 and 4 are done.

## The animatic against the craft rules

| Rule (source) | Episode 1 animatic | Verdict |
|---|---|---|
| Episodes 1–3 min (vertical research) | 2:21 | ✓ |
| Shots 1.5–4 s; hold longer only on a face under VO (format v2) | Median 2.5 s, average 2.8 s. 9 shots run over 4 s: six are face close-ups under VO (allowed); **3.2, 8.1 and 10.4 are medium shots over 4 s** | ✓, with 3 to tighten |
| Hook in the first 3 s; open close to conflict (vertical research) | Opens on the present-day confessional (a face and the "Everybody knows my name" line), but **the first conflict, the knock, comes at 0:21, and the gun at 0:34** | ⚠ Test a version that flashes the door or gun in the first 2 seconds |
| One turn, then end on a new, worse fact (vertical research) | The knock is the turn; it ends on the locked deadbolt, "to open that door" | ✓ |
| Seen vs. heard, decided line by line (*I, Tonya*) | 1 NOW and 2 BREAK lines are on screen, plus 4 lines of dialogue, as format v2 proposed | ✓ |
| Don't let narration stitch together vignettes (critics, experts) | **31 of 50 shots are pictures under narration.** The knock and peephole (beats 4–5), the first meeting (7) and Mama (9) play as real scenes. **Falling (8) and the birthday (10) are narrated montage**, and the birthday is the episode's key scene: 11 shots, 31 s, with no exchange between them on camera. | ⚠ Give the birthday scene one on-camera moment (a look, his noticing her eyes on the gun) with no new words |
| Silence after violence, then release (*I, Tonya*) | **0.0 s** between "It was pointed at me." and the flash-forward | ⚠ Add a 1–2 s silent hold |
| Save the tightest shots for the peak (*I, Tonya*) | 17 face close-ups out of 50 shots. Close-up is the default face size, so the peaks (4.4, 10.5, 11.1) aren't tighter than the rest | ⚠ Make medium close-up the default; keep close-up for peaks |
| At most 2–3 faces per shot; no cross-cut crowds (Accetturo) | Crowds only in 2.1 (the street, one establishing shot), 4.2 (three guests) and 7.2 (a blurred dance floor) | ✓ |
| Beats of 8–20 s, 2–5 shots each, one location (format v2 and your frame rule) | **The animatic's beats don't map onto renders yet.** Beat 1 is 6.4 s with 1 shot, beat 2 is 4.7 s, beat 7 is 7 shots and 20.3 s, and **beat 10 is 11 shots and 31 s** | ⚠ Group the shots into renders before rendering (beat 10 splits into 2–3) |
| Opening card in her voice (format v2) | Missing | ⚠ Add it, and decide whether it goes first or last |
| Cut it dry first, then add music (*I, Tonya*) | No music; the signature knock is in | ✓ |
| One source of truth | **Episode 1 exists twice:** the v1 script and prompts (16 long frames) and the v2 animatic (50 shots). v2 was never formally adopted. | ⚠ Decide, and retire the other |

## Notes pass 1, done (Dec 19)

| Gap | Fix | Result |
|---|---|---|
| Conflict arrives late | 1.6 s cold open on the gun at the peephole, with the knocks | Gun on screen at 0:00. The confessional starts at 0:04.6; the full knock sequence comes at 0:27 |
| No silence after violence | 1.5 s silent hold after "It was pointed at me." | Measured silent (−91 dB) |
| The birthday scene is narrated montage | An on-camera exchange: he catches her looking, smiles, and she smiles back (10.2b → 10.3) | The scene is still the longest beat (35 s) and mostly narrated; it's better, but watch it closely |
| Medium shots over 4 s | 3.2, 8.1 and 10.4 split at a natural pause, with new angles | None left |
| Close-up as the default face shot | Medium close-up is now the default; close-ups only at the 5 peaks | ✓ |
| No opening card | Added after the cold open (draft wording) | Decide whether it stays there or moves to the end |
| Beats don't map onto 8–20 s renders | Not part of this pass (that's step 6) | Still open |

Runtime grew from 2:21 to 2:32, still inside the 1–3 minute range.

## What to do next, in order

1. **Decide on NeNe's participation**, and get her consent if she's in. Episode 1's first shot (the confessional), the whole likeness and the voice all depend on it. If she isn't in, cast a performer for the voice and the confessional, or make the opening voice-over only.
2. **Record a human scratch VO** of the 37 lines. A phone is fine; the file names are in [`animatic/README.md`](animatic/README.md). The cut re-times itself.
3. ~~Give the animatic a notes pass~~ **Done Dec 19** (above). Next: **watch it and give your own notes**, then re-cut once the human VO is in.
4. **Adopt v2 for Episode 1**, rewrite `ep1-open-this-door.md` from the shot list, and retire the v1 Episode 1 prompts.
5. **Lock the cast:** reference images for every Episode 1 look: NeNe now, at 20 and at 27; THE MAN at 26 and 33; his mama; Dee. Use the licensed NeNe reference, and check that THE MAN's invented face doesn't resemble a real person.
6. **Map the 50 shots onto 8–20 s renders** of 2–5 shots each, one location per render. Then update the render script for reference mode and in-clip cuts, verify Sand AI's request format, and test one face shot on a second model.
7. **Only then render Episode 1:** 3–5 takes per shot, a strict quality check on every emotional beat. Budget about $40–70 for Episode 1 alone.

## Spent so far

| Item | Cost |
|---|---|
| Test reference images and keyframes (v1 format) | $2.23 |
| MAGI-2 test renders (v1 format) | $2.72 |
| Animatic storyboard frames (incl. notes pass) | $2.21 |
| Cohesion pass: 7 character sheets + 3 redos, 42 redrawn frames, 4 temp score cues | $2.48 |
| Scratch voices, editing tools | $0 (local) |
| **Total** | **$9.64** |
