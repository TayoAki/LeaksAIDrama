# Pilot — 3-Episode Vertical AI Drama (NeNe Leakes, the early years)

*Working title: open. One idea from your VO: **"First Audition."***

**Logline:** Before she was THE Original Housewife, NeNe gave the first great performance of her life. She convinced the man holding a gun on her that she still loved him.

| File | What's in it |
|---|---|
| [`ep1-open-this-door.md`](ep1-open-this-door.md) | Episode 1, frame by frame |
| [`ep2-one-dance.md`](ep2-one-dance.md) | Episode 2, frame by frame |
| [`ep3-the-performance.md`](ep3-the-performance.md) | Episode 3, frame by frame |
| [`vo-script.md`](vo-script.md) | Clean VO and dialogue read for recording, timed to each frame |
| [`prompts/`](prompts/00-start-here.md) | Image prompts for every first and last shot, a motion prompt for every frame, and the reference-sheet prompts. Start with `prompts/00-start-here.md`. MAGI-2 versions of the motion prompts, with settings and costs, are in `prompts/magi-2/`. |
| [`tools/magi2_render.py`](tools/magi2_render.py) | Sends the clips to MAGI-2 through Sand AI's own API (default) or Sandbase's, with a spending cap and safe reruns. How to run it: `prompts/magi-2/README.md`. |
| [`keyframes/`](keyframes/README.md) | Where the keyframe images go, and the 96 filenames the script expects. |
| [`ep1-process-check.md`](ep1-process-check.md) | Episode 1 checked against the experts' process and the craft rules: what's done, what's missing, what to do next. |
| [`ai-filmmaking-lessons.md`](ai-filmmaking-lessons.md) | What AI filmmaking experts (directors, festival judges, micro-drama producers) say to do, and what it means for this pilot. |
| [`format-v2.md`](format-v2.md) | **Proposal:** a new format based on studying *I, Tonya*: cuts inside every beat, a present-day confessional, young NeNe turning to camera on the hardest moments, and tone and sound rules. Not adopted yet. |
| [`test-run.md`](test-run.md) | **Start here for the first MAGI-2 render:** a $2 test of the five riskiest clips, with the 6 references and 9 keyframes it needs, the run steps, and what counts as a pass. |

## The pilot at a glance

| Ep | Title | Runtime | Frames | Hook (first 3 s) | Cliffhanger |
|---|---|---|---|---|---|
| 1 | Open This Door | ~2:57 | 16 | NeNe lowers her sunglasses: "Everybody knows my name." | Flash-forward to his house that night, ending on the locked deadbolt: "I just needed him to open that door." |
| 2 | One Dance | ~2:26 | 14 | A gold earring hits the concrete: a crack, then ringing. | A faceless hand unchains the kickback door. |
| 3 | The Performance | ~2:55 | 17 | The door swings open, and he's in it. | "Then his mama got him out." Three knocks on her door. |
| | **Total** | **~8:17** | **47** | | |

Every word of your VO is in the pilot (651 words), in your order, with nothing cut or reworded. The script check confirms it.

## How a frame works

- **Each frame is one continuous clip, 8–20 s long.** It has a **first shot** and a **last shot**: you generate those two keyframe images (9:16, 1080×1920), and the video model fills the motion between them.
- **One location per frame.** The two shots share a location, lighting and wardrobe, plus a camera move that can get from one to the other. Hard cuts only happen *between* frames, so the last shot of one frame and the first shot of the next are where the match cuts live.
- **Two frames are deliberate morphs:** E1 Frame 6.4 (the nightstand gun becomes the gun aimed at her years later) and E2 Frame 5.3 (the roses time-lapse). Everything else is a real camera move.
- **If a model can't bridge a pair,** generate first shot → midpoint and midpoint → last shot as two clips, and cut at the midpoint. The two shots still cut together.
- **What to generate:** 47 frames, but 46 unique clips (E3 Frame 5.3 is the same clip as E1 Frame 7.1). There are 89 unique keyframe images, because four images repeat: E1 6.3's last shot = E1 6.4's first shot; E2 1.1's first shot = E2 4.2's first shot; E1 2.2's first shot = E2 7.2's first shot; and the E1 7.1 / E3 5.3 pair.
- **Lip-sync frames (5):** E1 2.4, E1 3.3, E1 5.1, E3 5.4, E3 6.1. Every other line is VO or off-screen.
- **Captions go on in the edit.** Don't ask the video model to draw text.

**Runtime note:** the 8-second floor makes each episode longer than the earlier shot list did (2:26–2:57, against 1:37–2:20), because quick beats like the knock, the peephole and the earring now have to fill a whole clip. That sits at the top of the usual 1–3 minute range. If an episode needs to come down, trim first: Ep 1, Scene 4 (the love montage, 18 s); Ep 2, Frame 4.1 (8 s, no VO); and Ep 3, Frame 7.1 (the jail cell, 8 s).

## What I added to your draft

1. **A face in the first frame.** Vertical apps live or die on the first 3 seconds, so the Freaknik opening starts on NeNe looking straight down the lens, then cranes up to the street.
2. **The match cut into the flashback.** Frame 2.4 ends on her slamming the back-bedroom door in terror; Frame 3.1 opens on her at 20, throwing open the club doors in joy.
3. **Six short on-camera lines (✚),** because a drama that is 100% narration plays like a documentary. His line when they meet gives *"and that voice? Honey"* something to land on. *"You love me?" / "You know I do."* is the one lie your VO talks about. The officer's *"Ma'am… you alright?"* sets up *"When I told somebody I was alright… I wasn't acting."*
4. **Bridges where the VO jumps** (the first hit, the walk out of the kickback, the officer). Each is marked in the episode file and recorded under Decisions below.

## Motifs (they connect the three episodes)

- **Doors.** The kickback door, the club doors, Mama's door, the deadbolt, the jail door, and finally her own door. Nearly every turn in the story happens at a door.
- **Hands.** He takes her hand to dance, lays a napkin in her lap, puts his hands on her throat, rests his hand on the gun; his hands hang empty in the jail cell. His mama's hand straightens his collar.
- **Acting.** "First acting job," "first audition," "performance of my life," "forgot every line." The pictures show her *switching on* a smile (E1 Frame 6.1, E3 Frame 5.2).
- **Sweat.** The first shot of E1 Frame 3.2 is framed exactly like the peephole shot that ends Frame 2.3, so the same detail reads cute at 20 and terrifying at the kickback.
- **Three knocks.** The series' sound signature. Use the same recording every time (E1 2.2, E2 7.2, E3 9.1).
- **One clip, seen twice.** E1 Frame 7.1 returns as E3 Frame 5.3 with different VO, so the second time we hear what she was really thinking.

## Characters & looks (lock these as reference sheets before generating any frame)

| Character | Notes |
|---|---|
| **NENE**, Look A (20, 1988) | Club and romance years. Big gold hoop earrings (they pay off in Ep 2), fitted jewel-tone dress, bold red lip, period hair. |
| **NENE**, Look B (27, Freaknik, April 1995) | **One outfit, used in every Freaknik-night frame:** E1 Scenes 1, 2 and 7 and the last shot of Frame 6.4; E2 Frame 7.2; E3 Scenes 1–6. Sunglasses only in E1 Frame 1.1. |
| **NENE**, Look C (two weeks later) | Relaxed, at home, no makeup, an easy smile. |
| **THE MAN** | 6'3", broad, a charming smile, gold chain; sweats when he's worked up. Late-80s and mid-90s grooming. **Never named on screen.** |
| **HIS MAMA** | 50s, pressed and church-ready, protective of her son. Never named. |
| **DEE** | NeNe's best girlfriend (a composite). Looks through the peephole; looks at the floor in Ep 3. |
| DANCE PARTNER, AUNT, OFFICER, 12 GUESTS | Supporting characters. Bryson appears only as a small hand. |

**Grade:** a warm "love" grade (amber, soft film grain) against a cold "fear" grade (sodium orange sliding to blue, harder contrast). The cut from one to the other tells the story.
**Music:** original score and original period-style tracks. Use no real 80s or 90s songs unless they're licensed.

## Vertical-drama rules this pilot follows

- **Runtime:** most sources put episodes at 1–3 minutes, with 60–120 s the common target. See the runtime note above.
- **One turn per episode.** Open on a hook in the first 3 seconds. End on a new, worse fact, not a decision.
- **Paywall:** in a full series it usually sits around episodes 8–10. A 3-episode pilot is the free proof of concept, so every episode has to end on a cliffhanger.
- **9:16 favors faces.** Close-ups and medium shots carry the story. Wides appear only for the Freaknik street, the dawn walkway and the "twelve" gauntlet.
- **Many people watch muted,** so faces, hands and one focal point per shot have to tell the story without sound. Burn captions in.
- **Storyboard rules applied** (from an open-source short-drama storyboard rule set): every frame adds new information; each blow gets a reaction; key props (gun, deadbolt, earring, clock, pager) get their own close-up as a first or last shot; long VO is spread across frames.

## Sensitive frames & generation notes

- **The violence is implied on purpose.** It's better drama, and many video models refuse realistic violence. The slap plays through the earring (E2 Frames 1.1 and 4.2), the choking through shadows on a wall (E2 Frame 6.2), and the injury through frozen peas next to roses (E2 Frame 5.3).
- **Gun frames:** E1 2.3, 6.1, 6.3, 6.4, 7.1; E3 1.1, 3.2, 4.1, 5.1, 5.3, 5.5. Only E1 Frame 6.4 aims the gun at her, and the episode file gives a fallback if the model refuses it.
- **End card:** Ep 3 closes with the National Domestic Violence Hotline (1-800-799-7233, or text START to 88788). Consider the same card on every episode when you post to social.

## Rights & platform checklist (before anything is published)

- **NeNe Leakes:** her name, likeness, life story and catchphrases. Get a written life-rights and likeness agreement, plus separate consent if the narrator is a clone of her voice.
- **THE MAN and HIS MAMA are real private people.** Keep them unnamed (already done), don't model their look on real photos, and keep the abuse scenes tied to NeNe's own public account.
- **Bryson** is a real person and stays off-screen (only his hand appears).
- If any VO lines come from her memoir or from interviews, clear them with whoever holds those rights.
- **AI disclosure:** TikTok, YouTube and Meta all require you to label realistic AI-generated content. Check the rules of each place you post.

## Decisions

| Question | Decision | Where it shows |
|---|---|---|
| Years | **1988** for the meeting and romance, **Freaknik 1995** for the night of the kickback, shown on screen. NeNe is 20 in 1988 and 27 at Freaknik. | Supertitles on the last shot of E1 Frame 1.1 and the first shot of E1 Frame 3.1. Ep 2 shows no year, because the year of the first hit isn't known. |
| How the police got there | **The bridge stays as written:** he unlocks the door, and the police lights are already outside. The pilot never says who called. | E3 Frames 5.5–6.1 |
| The arrest | **That night, at his house.** | E3 Frame 6.2 |
| Final beat | **Keep the three knocks** on her door. Episode 4 has to open there. | E3 Frame 9.1 |
| The gun on the nightstand | **Backed up by NeNe's own account.** In a 2009 Essence interview she said he laid a gun on the nightstand the first night she stayed at his house. Your VO puts it on his birthday; both can be true. | E1 Scene 6 |

**Still open (lower stakes):**
1. **Where they met.** I used a club because of the dancing and the sweat.
2. **The first hit.** I placed it in the side yard of the party.
3. **Series title,** for the overlay on the first shot of E1 Frame 2.1.

## Next steps

1. Build the reference images from the prompts in `prompts/00-start-here.md` (characters, locations, props).
2. Generate each frame's first and last shots, then animate them with the motion prompts. Start with Ep 3, Scene 5, which also sets Ep 1, Frame 7.1.
3. Record the VO from `vo-script.md`. The timestamps place each line on its frame.

## Research sources

- [NeNe and Lisa on surviving abuse (Essence, 2009)](https://www.essence.com/news/atl-housewives-lisa-and-nene-on-survivin)
- [How to write a micro-drama (Bookishelf)](https://www.bookishelf.com/how-to-write-a-micro-drama/)
- [The 9:16 cliffhanger (High On Films)](https://www.highonfilms.com/the-916-cliffhanger-how-vertical-microdramas-rewrote-serialized-melodrama/)
- [Characteristics of vertical micro-dramas (Film Threat)](https://filmthreat.com/features/what-are-the-characteristics-of-vertical-micro-dramas-key-insights-on-length-and-format/)
- [Two-Minute Titans: the business model behind micro-dramas](https://labthoughts.substack.com/p/two-minute-titans-the-business-model)
- [AI micro-drama hooks and cliffhangers (invideo)](https://invideo.io/blog/ai-micro-drama-hooks-cliffhangers/)
- [How to write a vertical drama script (Filmustage)](https://filmustage.com/blog/how-to-write-a-vertical-drama-script/)
- [Micro-drama script (StudioBinder)](https://www.studiobinder.com/blog/micro-drama-script/)
- [How to create a high-quality micro-drama (Kapwing)](https://www.kapwing.com/resources/how-to-create-a-high-quality-micro-drama/)
- [Vertical video composition for drama (DEV)](https://dev.to/cartney/vertical-video-composition-for-drama-the-2026-guide-567l)
- [The two-minute cliffhanger (ETC Journal)](https://etcjournal.com/2026/08/25/the-two-minute-cliffhanger-how-vertical-microdrama-became-entertainments-fastest-growing-story-form/)

Several of these are tool-vendor blogs, so treat their exact numbers as rules of thumb. The PGA and ABFF microdrama guides would be stronger sources, but neither could be fetched from here: one link pointed to a magazine landing page, and the other site blocks automated access. If you have the PDFs, drop them in and I'll fold them in.
