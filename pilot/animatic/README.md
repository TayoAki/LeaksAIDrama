# Episode 1 Animatic

**Watch:** [`ep1-animatic.mp4`](ep1-animatic.mp4) (2:26, 59 shots, 9:16; after the Dec 19 cohesion pass). **Timing sheet:** [`ep1-timing.md`](ep1-timing.md). **Shot list:** [`ep1-shots.json`](ep1-shots.json).

A storyboard animatic of Episode 1 in format v2 ([`../format-v2.md`](../format-v2.md)): pencil sketches cut to the VO, with captions, the knocks, and simple camera moves. It's for judging **story, rhythm and coverage** before any money goes into video. It's not a look test.

- **Every shot is timed to its line**, so the cut runs at the speed of the narration. The average is 2.5 s per shot, against 8–20 s glides in format v1.
- **Labels:** the top-left shows the shot, its size and mode. Blue **NOW** marks the present-day confessional; gold **BREAK** marks young NeNe turning to camera. Narration captions are in italics; dialogue is labeled with the speaker.
- **The voice is a temporary computer voice** (the open-source Piper engine, stock voices, nobody imitated). It's there for timing only. The experts' first rule is a real human voice, so replace it (below).
- **Sketches are stand-ins:** generic drawn characters, not anyone's likeness. The 54 drawings, including redraws, cost $2.21.
- **Temporary score:** four original instrumentals made with Google's Lyria model through OpenRouter, described by mood and era only, with no artist names and no existing songs ([`music/`](music)). They're placeholders; the real episode needs a composer or licensed music.

## Notes pass (Dec 19)

Changes from the first cut, all from [`../ep1-process-check.md`](../ep1-process-check.md):
- **Cold open:** 1.6 s of him at the peephole with the gun, with the knocks, so the episode hooks at 0:00.
- **Opening card** in NeNe's voice (draft wording for her to rewrite), right after the cold open.
- **A 1.5 s silent hold** after "It was pointed at me."
- **The birthday scene plays between them:** he glances back, unbothered, with the gun lying on the nightstand (10.2b), and her smile (10.3) answers his.
- **No medium shot over 4 s:** 3.2, 8.1 and 10.4 are split at a natural pause in the line, with a new angle: the static-filled TV (3.2b), the gear shift (8.1b), her eyes over the covers (10.4b). Your words are unchanged.
- **Medium close-up is the default face shot.** Full close-ups are kept for the five peaks: 4.4, 5.5, 7.6, 10.5, 11.1.

## Cohesion pass (Dec 19)

The first two cuts felt like a slideshow. These were the causes and the fixes:

| Problem | Fix |
|---|---|
| **Nearly half the runtime was dead silence** (73.5 s in 48 gaps): every line was its own clip, padded with silence at every cut, and nothing played underneath | One continuous soundtrack: the narration flows across cuts, the score plays underneath and ducks under every voice, and a faint room tone runs the whole way. What's left is **10.9 s in 8 deliberate silences** (after the knocks, after the lamp click, the hold after the gun line, the end). Loudness is −16 LUFS. |
| **Characters changed face from shot to shot**, and the drawing style kept shifting | A pencil model sheet per character ([`ep1/sheets/`](ep1/sheets)), attached to every frame that character appears in; 41 frames redrawn from the sheets. Every frame is graded to one grayscale paper look with light grain. |
| **No sense of when we are** across 1995 → today → 1995 → 1988 → 1995 | Year cards: TODAY, ATLANTA · FREAKNIK, 1995, ATLANTA, 1988, and FREAKNIK NIGHT, 1995 on the flash-forward, so the ending ties back to the kickback. |
| **The narrator appeared once, then vanished** | Present-day NeNe returns to bridge the jump to 1988 ("I was twenty years old…", 6.0) and for the aside "Now, meeting his mama?" (9.0). Same words, now said on camera. |
| **No glue between scenes** | Score cues carry each era: dread for the threat, a mid-90s groove that cuts dead at the knock, a late-80s slow jam for falling in love, a fragile piano for the birthday that stops at the lamp click. |

Shot 10.11 (the gun aimed at her) keeps its earlier drawing: the image model refused to redraw it from the sheets.

## What to watch for

1. Does it play like a film? Where does your attention drift?
2. Which lines land better **seen** (NOW or BREAK) and which **heard**?
3. Where do you want a reaction shot, an insert, or a longer hold?
4. Which beats feel like pictures illustrating the VO instead of a scene? Those need on-camera action.

## Replace the scratch voice with your own

Record each line as a WAV file, name it as below, put it in `pilot/animatic/ep1/vo/`, and rebuild. Your file wins over the scratch one, and the cut re-times itself to your reading.

```bash
python3 pilot/tools/build_animatic.py 1 --step cut
```

| File | Who | Line |
|---|---|---|
| `1.1-1.wav` | Narrator (on camera, NOW) | Everybody knows my name. I'm THE Original Housewife. I made TV history. |
| `2.2-1.wav` | NeNe, to camera | And yes, I said what I said... |
| `3.2-1.wav` | Narrator | but funny enough, my first acting job |
| `3.2b-1.wav` | Narrator | had nothing to do with television, |
| `3.3-1.wav` | Narrator | it was pretending the man I loved wasn't hurting me… |
| `4.2-1.wav` | The Man (off-screen) | Open this door. |
| `4.4-1.wav` | Narrator | There was a time I couldn't wait for that man to walk through the door. |
| `5.5-1.wav` | Nene | Don't open that door! |
| `6.0-1.wav` | Narrator (on camera, NOW) | I was twenty years old, in Atlanta with my girls. |
| `6.2-1.wav` | Narrator | And baby, I looked so good, I would've asked ME to dance. |
| `7.1-1.wav` | Narrator | My first thought? Hell no. |
| `7.2-1.wav` | Narrator | Why is this man sweating like that? |
| `7.3-1.wav` | Narrator | But he was six foot three, fine… |
| `7.4-1.wav` | The Man | You gon' dance, or you just gon' stand there lookin' like that? |
| `7.5-1.wav` | Narrator | and that voice? Honey. |
| `7.6-1.wav` | Narrator | That smile right there? |
| `7.7-1.wav` | Narrator | I wasn't acting then. |
| `8.1-1.wav` | Narrator | He was my first serious boyfriend. |
| `8.1b-1.wav` | Narrator | A fast car, |
| `8.2-1.wav` | Narrator | some fried chicken, |
| `8.3-1.wav` | Narrator | and a man who made me laugh. |
| `8.4-1.wav` | Narrator | Oo and when he looked at me, I felt like the only woman in Atlanta. |
| `8.5-1.wav` | Narrator | Honey, I was in love. |
| `9.0-1.wav` | Narrator (on camera, NOW) | Now, meeting his mama? |
| `9.3-1.wav` | His Mama | Well. Come on in, then. |
| `9.4-1.wav` | Narrator | THAT'S what made us official. |
| `10.2-1.wav` | Narrator | He put that gun down like it was just another piece of jewelry. |
| `10.3-1.wav` | Narrator | I smiled. |
| `10.4-1.wav` | Narrator | I got into bed. |
| `10.4b-1.wav` | Narrator | I pretended everything was fine. |
| `10.5-1.wav` | NeNe, to camera | Come to think of it… that might've been my first audition. |
| `10.6-1.wav` | Narrator | It was his birthday. |
| `10.8-1.wav` | Narrator | But when those lights went out, I was the one making a wish. |
| `10.9-1.wav` | Narrator | That night, the barrel was pointed at the wall. |
| `10.10-1.wav` | Narrator | Years later… |
| `10.11-1.wav` | Narrator | It was pointed at me. |
| `11.1-1.wav` | Narrator | And there I was… giving the performance of my life. |
| `11.2-1.wav` | Narrator | I would've told that man anything. |
| `11.3-1.wav` | Narrator | I just needed him |
| `11.4-1.wav` | Narrator | to open that door. |

## Rebuilding from scratch

The scratch voices, the drawings and the cut each come from one step of [`../tools/build_animatic.py`](../tools/build_animatic.py):

```bash
python3 pilot/tools/build_animatic.py 1 --step audio
```
```bash
python3 pilot/tools/build_animatic.py 1 --step frames
```
```bash
python3 pilot/tools/build_animatic.py 1 --step cut
```

The audio step needs the Piper voice engine (`pip install piper-tts`, plus the voice files named in the script, with `PIPER_PY` and `PIPER_VOICES` set). The frames step needs `OPENROUTER_API_KEY` and costs about $0.04 a frame. Redraw a single shot with `--step frames --redo 8.2`. Existing files are kept, so each step only makes what's missing.
