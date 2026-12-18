# MAGI-2 Test Run Plan — 5 clips, about $2

**Why:** before spending about $38 on a full pass, check whether MAGI-2 can do the four hardest moves in the pilot. Each test clip runs 5 s instead of its full length. MAGI-2 compresses the timeline to fit, so this tests whether the move works, not its pacing.

**Status:** ready to run. The 6 reference images (`pilot/keyframes/refs/`) and the 9 keyframes are made, with stand-in faces, using OpenAI's image model through OpenRouter ($2.23 for all 15). `plan --test` passes: 10 of 10 keyframe slots found, no warnings, $2.00. One weak spot: in E1-6.4 the gun fills the frame on the nightstand but is small in the living-room shot, so MAGI-2 has to pull back as well as morph. That's the clip most likely to fail. To remake an image: `python3 pilot/tools/make_test_images.py --redo ep1/6.4-last`.

| Test clip | Full → test | What could break | Start keyframe → end keyframe |
|---|---|---|---|
| E1-2.3 | 9 s → 5 s | Pushing *through* a peephole into a fisheye view | `ep1/2.3-first` → `ep1/2.3-last` |
| E1-6.4 | 8 s → 5 s | A morph: the gun holds still while the room becomes another room, years later | `ep1/6.3-last` → `ep1/6.4-last` |
| E2-5.3 | 9 s → 5 s | A locked-off time-lapse: roses wilt and get replaced | `ep2/5.3-first` → `ep2/5.3-last` |
| E3-4.1a | 6 s → 5 s | A slow drift around a car interior, from the clock to her profile | `ep3/4.1-first` → `ep3/4.1-middle` |
| E3-4.1b | 6 s → 5 s | The same drift continued, from his hand on the gun back to the clock | `ep3/4.1-middle` → `ep3/4.1-last` |

**Cost:** 5 clips × 5 s × $0.08 = **$2.00** on MAGI-2. Failed or refused runs aren't billed. A second try of any one clip costs $0.40. Image-generation costs depend on your image tool.

---

## Step 1 — Make 6 reference images

Prompts are at the bottom of this page (copied from `prompts/00-start-here.md`).

| Reference | What | Used by |
|---|---|---|
| `@DEE` | Dee, 1995 | Ep 1 2.3 first |
| `@KICKBACK` | The kickback apartment | Ep 1 2.3 first |
| `@MAN_95` | THE MAN, 1995 | Ep 1 2.3 last, 6.4 last; Ep 3 4.1 middle |
| `@GUN` | The pistol | Ep 1 2.3 last, 6.3 last, 6.4 last; Ep 3 4.1 middle |
| `@NENE_B` | NeNe, 1995 (a stand-in is fine for this test) | Ep 1 6.4 last (soft focus); Ep 3 4.1 middle (profile) |
| `@MAN_HOUSE` | His living room, 1995 | Ep 1 6.4 last |

**NeNe stand-in:** she's only in soft focus (6.4) and in profile (4.1 middle), so a stand-in face is fine for this test. It isn't checking likeness. Use the reference you have rights to for the real renders.

## Step 2 — Make 9 keyframes

Generate them in this order. Several images should be made *from* an earlier one, so they line up. Export each as **1080×1920 JPEG (quality about 90)** and save it under exactly this name in `pilot/keyframes/`. JPEG keeps each request small, since the script sends the images inline.

| # | Save as | Attach these references in your image tool |
|---|---|---|
| 1 | `ep1/2.3-first.jpg` | `@DEE` `@KICKBACK` |
| 2 | `ep1/2.3-last.jpg` | `@MAN_95` `@GUN` |
| 3 | `ep1/6.3-last.jpg` | `@GUN` |
| 4 | `ep1/6.4-last.jpg` | `@GUN` `@MAN_95` `@MAN_HOUSE` `@NENE_B`, plus `ep1/6.3-last` so the gun sits in the same spot |
| 5 | `ep2/5.3-first.jpg` | none |
| 6 | `ep2/5.3-last.jpg` | `ep2/5.3-first`, so the framing matches exactly |
| 7 | `ep3/4.1-first.jpg` | none |
| 8 | `ep3/4.1-middle.jpg` | `@NENE_B` `@MAN_95` `@GUN`, plus `ep3/4.1-first` for the dashboard |
| 9 | `ep3/4.1-last.jpg` | `ep3/4.1-first`, so only the clock digits change |

Tips for these nine:
- **5.3 first and last** have to be the *same* top-down framing, with only the flowers, light and trash can changing. Make the last one by editing the first, not from scratch.
- **4.1 first, middle and last** should share one car interior. Make the middle and last from the first. The clock digits may come out garbled; that's fine for this test, and the real digits go in later in the edit.
- **6.4 last** should put the gun in the same place and at the same size in the frame as in `6.3-last`. If your image tool refuses a gun aimed at a person, use the fallback prompt instead (the gun held low at his side).
- **Check every image** before you go on: right people, right era (no phones, no modern cars), nothing unwanted in frame, and no visible text except the clock.

## Step 3 — Pre-flight (free)
```bash
python3 pilot/tools/magi2_render.py plan --test
```
You want to see a ✓ next to all 10 keyframe slots (the middle image counts twice), **no warnings**, and `New takes to submit: 5, 25 s, about $2.00`. A warning about an image not being 9:16 means MAGI-2 would crop it, so re-export it at 1080×1920.

## Step 4 — Run it

Set your Sand AI key (create one at platform.sand.ai/app/keys/):
```bash
export SAND_API_KEY=your-key-here
```
(On Sandbase instead: set `SANDBASE_API_KEY` and add `--provider sandbase` to the command below.)
Send the five clips, capped at $3:
```bash
python3 pilot/tools/magi2_render.py run --test --max-spend 3
```
All five go to Sand AI at once (it queues them). If you stop it with Ctrl-C, clips already sent keep rendering on Sandbase, and the next `run --test` collects them without resending. The videos land in `pilot/renders/ep1/2.3/draft5s-01.mp4` and so on. Check progress any time:
```bash
python3 pilot/tools/magi2_render.py status
```

## Step 5 — Review each clip

**Check every clip for these:**
- [ ] The video is vertical, 1080×1920, 25 fps. To check:
  ```bash
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 pilot/renders/ep1/2.3/draft5s-01.mp4
  ```
  Expect `1080,1920,25/1`.
- [ ] It starts on the start keyframe and ends on the end keyframe. To grab the last frame and compare it:
  ```bash
  ffmpeg -v error -sseof -0.2 -i pilot/renders/ep1/2.3/draft5s-01.mp4 -update 1 -frames:v 1 pilot/renders/ep1/2.3/end-frame.png
  ```
- [ ] One continuous take: no cut, no flash to a different shot.
- [ ] No captions, subtitles, logos or watermark.
- [ ] Audio: no music, no voices, and the sounds match the action (creak, clink, ticking).
- [ ] Faces, hands and the gun stay solid: no melting, extra fingers or swapped faces.

**Then the move each clip is testing:**

| Clip | Pass | If it fails, try |
|---|---|---|
| E1-2.3 | Dee leans in, then the camera pushes into the peephole and the picture bends into fisheye, ending on him. He never appears outside the fisheye. | **Mushy blend or a cut:** add a middle keyframe (an extreme close-up of the peephole lens, dark and blurry) and split it into two clips. **Dee turns into him:** same fix. |
| E1-6.4 | The gun stays put in the frame while the bedroom dissolves into the living room; his hand closes on it at the end. | **Gun drifts or changes shape:** re-render with `--seed` fixed and the push removed (change "a very slow push" to "a locked-off camera"). **Refused:** use the fallback last shot. **Still mushy:** replace the morph with a hard cut on the gun. |
| E2-5.3 | The camera never moves; light sweeps across; the roses wilt; a new bouquet appears and the dead ones end up in the trash. | **Camera wanders:** regenerate the last image so it matches the first exactly. **Things pop in randomly:** add a middle keyframe (wilted roses, no peas) and split it into two clips. |
| E3-4.1a/b | A smooth drift around the inside of the car with no warping, landing on her profile (a), then on his hand and back to the clock (b). The cut between a and b is invisible. | **The car interior warps:** shorten the path (drop the lock knob from the drift). **The a/b seam jumps:** regenerate both halves with the same `--seed`. **Garbled digits:** expected; fix them in the edit. |

## Step 6 — Decide what's next

| Result | Next step |
|---|---|
| All four moves pass | Render Ep 3, Scene 5 at full length first (it sets the look, and Ep 1, Clip 7.1 is the same clip), then the rest of the pilot: `run --max-spend 40`. |
| One or two fail | Apply that clip's fix from the table above, rerun only that clip (for example `run --clips E1-6.4 --duration 5 --max-spend 1`), then go to full renders. |
| Most fail, or quality is poor overall | Stop before the full pass. Try `--enhance` on one clip, or test the same five on a second model before committing the budget. |

## Results log

First real run: Dec 18, 2026, on Sand AI. All five clips rendered, $2.00. Every file is 1080×1920, 25 fps, 5.2 s, with an AAC audio track, and the cut detector found no hard cuts in any of them.

| Clip | Take file | Seed | Pass? | Notes |
|---|---|---|---|---|
| E1-2.3 | `renders/ep1/2.3/draft5s-01.mp4` | 568537900 | **Pass** | Dee creeps in, the camera pushes into the brass fitting and opens into the fisheye, landing on the end keyframe. At 4 s the fitting reads a bit like a doorknob. |
| E1-6.4 | `renders/ep1/6.4/draft5s-01.mp4` | 3368463417 | **Partial** | The gun holds still for 3 s, then MAGI-2 cross-dissolves into the living room instead of keeping the gun locked. It ends cleanly on the end keyframe and plays as a decent dissolve. The cause is the keyframes: the gun fills the frame on the nightstand but is small in the living room. Fix if wanted: remake `ep1/6.4-last` with the gun as big as in `6.3-last`. |
| E2-5.3 | `renders/ep2/5.3/draft5s-01.mp4` | 174174618 | **Fail → fixed, re-rendering** | The roses wilted and the peas vanished, but it never reached the end keyframe. The cause was a mismatch in the prompts: the motion prompt removed the peas, while the end keyframe shows a fresh bag. The prompts now match the keyframe (a new bouquet *and* fresh peas: a new promise, a new injury). Re-rendering at the full 9 s. |
| E3-4.1a | `renders/ep3/4.1a/draft5s-01.mp4` | 4129236009 | **Pass** | A smooth drift from the 11:48 clock across the dashboard to her profile and his hand on the gun, with no warping. |
| E3-4.1b | `renders/ep3/4.1b/draft5s-01.mp4` | 3956096294 | **Pass** | Continues down to his hand, then back to the clock reading 11:58. The seam with 4.1a matches in pose and framing, with a slight brightness step; a 2–3 frame crossfade in the edit hides it. |

**Audio:** every clip has sound at moderate levels (mean −33 to −42 dB). I can measure levels but not judge content, so check by ear for stray voices or music.

(The seed of every take is in `pilot/renders/manifest.json` if Sandbase returns it. Otherwise the field shows the seed you sent, or null.)

---

## Prompts for this test

Copied exactly from the source files; the source files win if they ever disagree.

### Reference images (from `prompts/00-start-here.md`)

**`@DEE`**
```
Character reference sheet, three views on a plain light-gray studio background: front, three-quarter, full body. An original character: a 27-year-old Black woman, medium height, shoulder-length box braids with gold cuffs, big gold door-knocker earrings, expressive eyes. Outfit: oversized purple-and-teal color-block windbreaker, black bike shorts, white high-top sneakers. Mid-1990s Atlanta style. Even soft studio light, photorealistic, no text.
```

**`@KICKBACK`**
```
Location reference, vertical 9:16, wide interior. A small second-floor 1990s Atlanta apartment living room at night: beige carpet, brown corduroy couch, string lights along the ceiling, a boxy CRT TV on a black stand, a stereo with a dual cassette deck on a shelf, red plastic cups on every surface. On the left wall, a dark brown wooden front door with a brass chain lock and a peephole. A short hallway leads to a back bedroom door. Warm practical light, photorealistic, no people, no text.
```

**`@MAN_95`**
```
Character reference sheet, four views on a plain light-gray studio background: front, three-quarter, profile, full body. The same original character seven years later: a 33-year-old Black man, 6'3", heavier through the chest, dark brown skin, low Caesar haircut, short goatee, hard tired eyes, sweat on his temples. Outfit: untucked black button-up shirt, dark jeans, thick gold rope chain. Even soft studio light, photorealistic, no text.
```

**`@GUN`**
```
Prop reference: a black semi-automatic pistol lying flat on a plain gray surface, side view, soft even light, photorealistic product photo, no text.
```

**`@NENE_B`**
```
Character reference sheet, four views side by side on a plain light-gray studio background: front, three-quarter, profile, full body. A 27-year-old Black woman, tall and slim, warm brown skin, short tapered pixie cut with sculpted finger waves, brown-lined matte lips, small gold hoop earrings, thin gold chain necklace. Outfit: white cropped tank top, high-waisted light-wash denim shorts, a red-and-white nylon windbreaker tied around the waist, white strappy heeled sandals; small oval tinted sunglasses pushed up on her head. Mid-1990s Atlanta style. Even soft studio light, photorealistic, sharp detail, no text.
```

**`@MAN_HOUSE`**
```
Location reference, vertical 9:16, wide interior. A 1990s Atlanta house living room at night: black leather couch, glass-top coffee table, a brass floor lamp giving cold low light, vertical blinds, beige walls. A dark wooden front door with a heavy brass deadbolt. Photorealistic, no people, no text.
```

### Keyframes (from `prompts/ep*-prompts.md`; the middle image from `prompts/magi-2/ep3-magi2.md`)

**1. `ep1/2.3-first.jpg`**
```
Medium shot, profile. @DEE, a 27-year-old Black woman with box braids and a purple-and-teal windbreaker, tiptoeing toward the dark wooden front door of the @KICKBACK apartment, bending to set her red cup on the carpet, her eye moving toward the brass peephole. Tense, silent room behind her. Cold grade, sodium-orange practicals against deep blue shadows, hard contrast. Photorealistic cinematic film still, vertical 9:16, no text.
```

**2. `ep1/2.3-last.jpg`**
```
Point-of-view through a door peephole, strong fisheye distortion with a dark circular vignette. @MAN_95, a 6'3" Black man in a black button-up shirt and gold rope chain, stands on a dim apartment landing, sweat running down his temple, chest heaving, holding @GUN upright beside his face with the muzzle pointed at the ceiling, eyes locked on the peephole. Harsh overhead bulb. Hard contrast, fine grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**3. `ep1/6.3-last.jpg`**
```
Extreme close-up. @GUN lying on a dark nightstand, caught in a single blade of streetlight through venetian blinds, its barrel pointing at the wall; the rest of the room black. Cold grade, deep blue shadows, fine grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**4. `ep1/6.4-last.jpg`**
```
Low over-the-shoulder shot from behind @MAN_95 in the @MAN_HOUSE living room at night, 1995. @GUN is in his extended right hand, aimed toward @NENE_B, who stands in soft focus beyond it with her palms raised. The gun sits in the same position in frame as in the nightstand shot. Cold grade, sodium-orange practicals against deep blue shadows, hard contrast, fine grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**4b. `ep1/6.4-last.jpg`, fallback** (if the gun aimed at her is refused)
```
Low over-the-shoulder shot from behind @MAN_95 in the @MAN_HOUSE living room at night, 1995. @GUN is in his right hand held low at his side, in the same position in frame as in the nightstand shot; @NENE_B stands in soft focus beyond him, palms raised. Cold grade, sodium-orange practicals against deep blue shadows, hard contrast, fine grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**5. `ep2/5.3-first.jpg`**
```
Top-down extreme close-up, locked-off. A kitchen table in morning light: a fresh bouquet of red roses in cellophane lying beside a bag of frozen peas sweating on a folded dish towel. Warm amber film look, soft 35mm grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**6. `ep2/5.3-last.jpg`**
```
Top-down extreme close-up, locked-off, exactly the same framing. The same kitchen table in late-afternoon light, a different day: a new bouquet of roses in the same spot; at the edge of the frame, a trash can holding the old roses, dried and dead. Cooler light. Soft 35mm grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**7. `ep3/4.1-first.jpg`**
```
Extreme close-up. A 1990s car dashboard with a glowing green digital clock reading 11:48, bands of orange streetlight sliding across it at night. Cold grade, sodium-orange against deep blue shadows, fine grain. Photorealistic cinematic film still, vertical 9:16, no text other than the clock digits.
```

**8. `ep3/4.1-middle.jpg`**
```
Medium close-up across the front seats of a 1990s car at night, from a low angle near the dashboard. @NENE_B in the passenger seat in profile, bands of orange streetlight across her face, her fingers near the door handle, the door's lock knob pushed down; in the foreground, the hand of @MAN_95 rests on @GUN in his lap. Cold grade, sodium orange against deep blue shadows, fine grain. Photorealistic cinematic film still, vertical 9:16, no text.
```

**9. `ep3/4.1-last.jpg`**
```
Extreme close-up. The same 1990s car dashboard clock, now reading 11:58, glowing green, the car stopped, no streetlight movement. Cold grade, deep blue shadows, fine grain. Photorealistic cinematic film still, vertical 9:16, no text other than the clock digits.
```
