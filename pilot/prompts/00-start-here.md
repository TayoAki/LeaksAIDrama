# Frame Prompts — Start Here

Every frame in the pilot gets three prompts:

1. **First shot**: an image prompt for the clip's start keyframe.
2. **Last shot**: an image prompt for its end keyframe.
3. **Motion**: a video prompt for a first/last-frame model. It describes the move between the two images.

| File | Contents |
|---|---|
| `00-start-here.md` | This page: the workflow, reference tags, reference-sheet prompts, grades, rules |
| [`ep1-prompts.md`](ep1-prompts.md) | Episode 1: 16 frames |
| [`ep2-prompts.md`](ep2-prompts.md) | Episode 2: 14 frames |
| [`ep3-prompts.md`](ep3-prompts.md) | Episode 3: 17 frames (Frame 5.3 reuses Episode 1, Frame 7.1) |
| [`magi-2/`](magi-2/README.md) | **MAGI-2 versions of every motion prompt**, with per-clip settings, seven split frames and their middle keyframes. Use these, not the generic motion prompts, when animating in MAGI-2. |

## Workflow

1. **Build the reference images first** (prompts below). Nothing else stays consistent without them.
2. **Generate each frame's first and last shots** from the image prompts, attaching the reference images their `@TAGS` name. Make both images in the same session with the same references, so the face, wardrobe and light match.
3. **Run the motion prompt** in a first/last-frame video model, with the first shot as the start frame and the last shot as the end frame, at the frame's length.
4. **Add the VO, the three knocks and the music in the edit.** The motion prompts keep characters silent unless the frame has an on-camera line, so nobody's mouth moves under the narration. The narration text is in [`../vo-script.md`](../vo-script.md).

If a model can't bridge a pair, generate a middle image (the halfway point of the move described under "Action"), run first → middle and middle → last as two clips, and cut at the middle.

## How the prompts are written

- **Tags.** `@NENE_A` and the like stand for a reference image. In tools that support @-references, keep the tag. In others, attach the image and leave the tag in place as a label.
- **Real people.** The prompts never use NeNe Leakes's name. Her likeness comes only from the reference images you build from material you have rights to. THE MAN and HIS MAMA have invented looks, not based on the real people.
- **Image prompts** run shot size and angle → subject (tag, age, wardrobe, action, expression) → setting → light → grade, and end with *"Photorealistic cinematic film still, vertical 9:16, no text."*
- **Motion prompts** follow a fixed field order: Subject, Scene, Action (timed), Dialogue, Camera, Light, Ambient. Each one ends with the same line: *"Follow the storyboard exactly and match the reference images for characters, locations and props. No subtitles or on-screen text."*
- **Two styles.** Frames marked **high-impact** (hooks, the knock, the peephole, the earring, the walk-out) use hard contrast, fast moves and Dutch angles. Frames marked **slow cinematic** (the VO-heavy, emotional ones) use slow pushes, long lenses, backlight and grain, and avoid fast camera moves. Everything else is marked **general**.
- **Supertitles and the series title** go on in the edit. Prompts never ask for text, except the dashboard clock in Ep 3, Frame 4.1; if its digits come out garbled, add them in post.

## Reference tags

| Tag | What it is | Used in |
|---|---|---|
| `@NENE_A` | NeNe at 20, 1988 (face, hair, makeup era) | Ep 1 Scenes 3–6; Ep 2 Frames 1.1–7.1 |
| `@NENE_B` | NeNe at 27, Freaknik, April 1995 (one outfit) | Ep 1 Scenes 1, 2, 7 and Frame 6.4; Ep 2 Frame 7.2; Ep 3 Scenes 1–6 |
| `@NENE_C` | NeNe at 27, two weeks later, at home | Ep 3 Scenes 7 and 9 |
| `@MAN_88` | THE MAN, 1988 | Ep 1 Scenes 3–6; Ep 2 |
| `@MAN_95` | THE MAN, 1995 | Ep 1 Frames 2.3, 6.4, 7.1; Ep 3 |
| `@MAMA` | HIS MAMA (1988 and 1995 wardrobe) | Ep 1 Frame 5.1; Ep 3 Frame 8.1 |
| `@DEE` | Dee, NeNe's best girlfriend, 1995 | Ep 1 Scene 2; Ep 3 Frames 2.2, 3.2, 7.2 |
| `@KICKBACK` | The Freaknik kickback apartment | Ep 1 Scene 2; Ep 2 Frame 7.2; Ep 3 Scenes 1 and 3 |
| `@MAN_HOUSE` | His living room, 1995 | Ep 1 Frames 6.4, 7.1; Ep 3 Scene 5 |
| `@GUN` | The pistol (one prop, every gun frame) | All gun frames |
| `@HOOP` | The gold hoop earring | Ep 1 Scene 3; Ep 2 Frames 1.1, 2.1, 4.2 |
| `@COUPE` | His late-80s coupe | Ep 1 Scene 4; Ep 2 Frame 5.1 |

## Reference-sheet prompts

Generate each one as a single image, then crop the views you need. The three NENE sheets have to match the likeness reference you have rights to; the prompts set only age, hair, makeup and wardrobe.

**`@NENE_A` (20, 1988)**
```
Character reference sheet, four views side by side on a plain light-gray studio background: front, three-quarter, profile, full body. A 20-year-old Black woman, tall and slim with long legs, warm brown skin, glossy asymmetrical bob with a sharp side part, bold red lipstick, large gold hoop earrings. Full-body outfit: fitted emerald-green knee-length dress with structured 1988 shoulders, black pumps. Confident, playful expression. Even soft studio light, photorealistic, sharp detail, no text.
```

**`@NENE_B` (27, Freaknik, April 1995)**
```
Character reference sheet, four views side by side on a plain light-gray studio background: front, three-quarter, profile, full body. A 27-year-old Black woman, tall and slim, warm brown skin, short tapered pixie cut with sculpted finger waves, brown-lined matte lips, small gold hoop earrings, thin gold chain necklace. Outfit: white cropped tank top, high-waisted light-wash denim shorts, a red-and-white nylon windbreaker tied around the waist, white strappy heeled sandals; small oval tinted sunglasses pushed up on her head. Mid-1990s Atlanta style. Even soft studio light, photorealistic, sharp detail, no text.
```

**`@NENE_C` (27, two weeks later)**
```
Character reference sheet, three views on a plain light-gray studio background: front, three-quarter, full body. The same 27-year-old Black woman with a short tapered pixie cut, no makeup, relaxed and rested. Outfit: oversized heather-gray sweatshirt, black leggings, bare feet. Soft, easy expression. Even soft studio light, photorealistic, no text.
```

**`@MAN_88` (THE MAN, 1988)**
```
Character reference sheet, four views on a plain light-gray studio background: front, three-quarter, profile, full body. An original character: a 26-year-old Black man, 6'3", broad shoulders, dark brown skin, high-top fade, thin mustache, wide charming smile, a light sheen of sweat on his forehead. Outfit: short-sleeve patterned silk shirt open at the collar, thick gold rope chain, pleated black trousers, gold watch. Even soft studio light, photorealistic, no text.
```

**`@MAN_95` (THE MAN, 1995)**
```
Character reference sheet, four views on a plain light-gray studio background: front, three-quarter, profile, full body. The same original character seven years later: a 33-year-old Black man, 6'3", heavier through the chest, dark brown skin, low Caesar haircut, short goatee, hard tired eyes, sweat on his temples. Outfit: untucked black button-up shirt, dark jeans, thick gold rope chain. Even soft studio light, photorealistic, no text.
```

**`@MAMA` (HIS MAMA)**
```
Character reference sheet, two outfits side by side on a plain light-gray studio background. An original character: a 55-year-old Black woman, upright posture, pressed silver-streaked hair set in neat curls, pearl stud earrings, reading glasses on a chain, a measuring look. Left: 1988 Sunday dress, pale floral print with a white collar. Right: 1995 navy skirt suit with a wide-brim navy church hat and a structured black handbag. Even soft studio light, photorealistic, no text.
```

**`@DEE` (1995)**
```
Character reference sheet, three views on a plain light-gray studio background: front, three-quarter, full body. An original character: a 27-year-old Black woman, medium height, shoulder-length box braids with gold cuffs, big gold door-knocker earrings, expressive eyes. Outfit: oversized purple-and-teal color-block windbreaker, black bike shorts, white high-top sneakers. Mid-1990s Atlanta style. Even soft studio light, photorealistic, no text.
```

**`@KICKBACK` (the apartment)**
```
Location reference, vertical 9:16, wide interior. A small second-floor 1990s Atlanta apartment living room at night: beige carpet, brown corduroy couch, string lights along the ceiling, a boxy CRT TV on a black stand, a stereo with a dual cassette deck on a shelf, red plastic cups on every surface. On the left wall, a dark brown wooden front door with a brass chain lock and a peephole. A short hallway leads to a back bedroom door. Warm practical light, photorealistic, no people, no text.
```

**`@MAN_HOUSE` (his living room, 1995)**
```
Location reference, vertical 9:16, wide interior. A 1990s Atlanta house living room at night: black leather couch, glass-top coffee table, a brass floor lamp giving cold low light, vertical blinds, beige walls. A dark wooden front door with a heavy brass deadbolt. Photorealistic, no people, no text.
```

**`@GUN` (prop)**
```
Prop reference: a black semi-automatic pistol lying flat on a plain gray surface, side view, soft even light, photorealistic product photo, no text.
```

**`@HOOP` (prop)**
```
Prop reference: one large polished gold hoop earring, about 3 inches across, lying on a plain gray surface, soft even light, photorealistic product photo, no text.
```

**`@COUPE` (prop)**
```
Vehicle reference, three-quarter front view: a glossy black late-1980s American sports coupe with T-top roof panels and chrome trim, no badges or logos, parked on a night street under sodium light, photorealistic, no text.
```

## Grades (the light/grade phrase each prompt uses)

| Grade | Phrase used in the prompts | Where |
|---|---|---|
| **Warm 1988** | warm amber film look, soft 35mm grain, gentle halation | Romance, Mama, the early party |
| **Warm 1995 day** | bright warm sun, saturated mid-90s film color, 35mm grain | Freaknik street, aunt's porch, getting ready |
| **Cold** | cold grade, sodium-orange practicals against deep blue shadows, hard contrast, fine grain | The knock onward, abuse scenes, his house, jail |
| **Police** | flashing red and blue police light, deep night shadows, fine grain | Ep 3 Scene 6 |

## Negative prompt (for tools that take one)

```
text, captions, subtitles, watermark, logo, brand names, smartphone, flat-screen TV, LED strip lights, modern car, modern clothing, wireless earbuds, extra fingers, distorted hands, blood, gore
```

**Period check:** 1988 and 1995 mean no cell phones (a pager and a cordless phone at most), CRT TVs, cassette stereos, and 80s/90s cars. Check every keyframe for anachronisms before animating it.
