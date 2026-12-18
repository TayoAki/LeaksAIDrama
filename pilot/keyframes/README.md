# Keyframes

Put the keyframe images here, named exactly as below, so `pilot/tools/magi2_render.py` can find them. Use PNG, JPEG or WebP at 1080×1920 (9:16), each under 30 MB. JPEG keeps each request smaller, since the script sends the images inline.

Each image comes from the matching prompt in `pilot/prompts/ep*-prompts.md` (first shot, last shot) or `pilot/prompts/magi-2/ep*-magi2.md` (the seven middle keyframes). One image can start one clip and end another; the "Used by" column shows where.

This folder is git-ignored apart from this file and `refs/`, because 96 full-size images would bloat the repo. Keep the originals somewhere backed up.

**`refs/`** holds the six reference images for the MAGI-2 test run (`DEE`, `KICKBACK`, `MAN_95`, `GUN`, `NENE_B`, `MAN_HOUSE`), made with OpenAI's image model through OpenRouter. The people are stand-ins, not real likenesses; NeNe's stand-in is only for testing camera moves. `pilot/tools/make_test_images.py` makes the test's nine keyframes from them and skips anything already here.


## ep1/

| File | Used by |
|---|---|
| `ep1/1.1-first.png` | E1-1.1 start |
| `ep1/1.1-last.png` | E1-1.1 end |
| `ep1/2.1-first.png` | E1-2.1 start |
| `ep1/2.1-last.png` | E1-2.1 end |
| `ep1/2.2-first.png` | E1-2.2 start, E2-7.2 start |
| `ep1/2.2-last.png` | E1-2.2 end |
| `ep1/2.3-first.png` | E1-2.3 start |
| `ep1/2.3-last.png` | E1-2.3 end |
| `ep1/2.4-first.png` | E1-2.4 start |
| `ep1/2.4-last.png` | E1-2.4 end |
| `ep1/3.1-first.png` | E1-3.1 start |
| `ep1/3.1-last.png` | E1-3.1 end |
| `ep1/3.2-first.png` | E1-3.2 start |
| `ep1/3.2-last.png` | E1-3.2 end |
| `ep1/3.3-first.png` | E1-3.3 start |
| `ep1/3.3-last.png` | E1-3.3 end |
| `ep1/4.1-first.png` | E1-4.1 start |
| `ep1/4.1-last.png` | E1-4.1 end |
| `ep1/4.2-first.png` | E1-4.2 start |
| `ep1/4.2-last.png` | E1-4.2 end |
| `ep1/5.1-first.png` | E1-5.1a start |
| `ep1/5.1-middle.png` | E1-5.1a end, E1-5.1b start |
| `ep1/5.1-last.png` | E1-5.1b end |
| `ep1/6.1-first.png` | E1-6.1 start |
| `ep1/6.1-last.png` | E1-6.1 end |
| `ep1/6.2-first.png` | E1-6.2 start |
| `ep1/6.2-last.png` | E1-6.2 end |
| `ep1/6.3-first.png` | E1-6.3a start |
| `ep1/6.3-middle.png` | E1-6.3a end, E1-6.3b start |
| `ep1/6.3-last.png` | E1-6.3b end, E1-6.4 start |
| `ep1/6.4-last.png` | E1-6.4 end |
| `ep1/7.1-first.png` | E1-7.1 start |
| `ep1/7.1-last.png` | E1-7.1 end |

## ep2/

| File | Used by |
|---|---|
| `ep2/1.1-first.png` | E2-1.1 start, E2-4.2a start |
| `ep2/1.1-last.png` | E2-1.1 end |
| `ep2/2.1-first.png` | E2-2.1 start |
| `ep2/2.1-last.png` | E2-2.1 end |
| `ep2/3.1-first.png` | E2-3.1 start |
| `ep2/3.1-last.png` | E2-3.1 end |
| `ep2/3.2-first.png` | E2-3.2 start |
| `ep2/3.2-last.png` | E2-3.2 end |
| `ep2/4.1-first.png` | E2-4.1 start |
| `ep2/4.1-last.png` | E2-4.1 end |
| `ep2/4.2-middle.png` | E2-4.2a end, E2-4.2b start |
| `ep2/4.2-last.png` | E2-4.2b end |
| `ep2/5.1-first.png` | E2-5.1 start |
| `ep2/5.1-last.png` | E2-5.1 end |
| `ep2/5.2-first.png` | E2-5.2 start |
| `ep2/5.2-last.png` | E2-5.2 end |
| `ep2/5.3-first.png` | E2-5.3 start |
| `ep2/5.3-last.png` | E2-5.3 end |
| `ep2/6.1-first.png` | E2-6.1 start |
| `ep2/6.1-last.png` | E2-6.1 end |
| `ep2/6.2-first.png` | E2-6.2 start |
| `ep2/6.2-last.png` | E2-6.2 end |
| `ep2/6.3-first.png` | E2-6.3 start |
| `ep2/6.3-last.png` | E2-6.3 end |
| `ep2/7.1-first.png` | E2-7.1 start |
| `ep2/7.1-last.png` | E2-7.1 end |
| `ep2/7.2-last.png` | E2-7.2 end |

## ep3/

| File | Used by |
|---|---|
| `ep3/1.1-first.png` | E3-1.1 start |
| `ep3/1.1-last.png` | E3-1.1 end |
| `ep3/2.1-first.png` | E3-2.1 start |
| `ep3/2.1-last.png` | E3-2.1 end |
| `ep3/2.2-first.png` | E3-2.2 start |
| `ep3/2.2-last.png` | E3-2.2 end |
| `ep3/3.1-first.png` | E3-3.1 start |
| `ep3/3.1-last.png` | E3-3.1 end |
| `ep3/3.2-first.png` | E3-3.2a start |
| `ep3/3.2-middle.png` | E3-3.2a end, E3-3.2b start |
| `ep3/3.2-last.png` | E3-3.2b end |
| `ep3/4.1-first.png` | E3-4.1a start |
| `ep3/4.1-middle.png` | E3-4.1a end, E3-4.1b start |
| `ep3/4.1-last.png` | E3-4.1b end |
| `ep3/5.1-first.png` | E3-5.1a start |
| `ep3/5.1-middle.png` | E3-5.1a end, E3-5.1b start |
| `ep3/5.1-last.png` | E3-5.1b end |
| `ep3/5.2-first.png` | E3-5.2 start |
| `ep3/5.2-last.png` | E3-5.2 end |
| `ep3/5.4-first.png` | E3-5.4 start |
| `ep3/5.4-last.png` | E3-5.4 end |
| `ep3/5.5-first.png` | E3-5.5 start |
| `ep3/5.5-last.png` | E3-5.5 end |
| `ep3/6.1-first.png` | E3-6.1 start |
| `ep3/6.1-last.png` | E3-6.1 end |
| `ep3/6.2-first.png` | E3-6.2 start |
| `ep3/6.2-last.png` | E3-6.2 end |
| `ep3/7.1-first.png` | E3-7.1 start |
| `ep3/7.1-last.png` | E3-7.1 end |
| `ep3/7.2-first.png` | E3-7.2 start |
| `ep3/7.2-last.png` | E3-7.2 end |
| `ep3/8.1-first.png` | E3-8.1a start |
| `ep3/8.1-middle.png` | E3-8.1a end, E3-8.1b start |
| `ep3/8.1-last.png` | E3-8.1b end |
| `ep3/9.1-first.png` | E3-9.1 start |
| `ep3/9.1-last.png` | E3-9.1 end |

**96 images in total.** Episode 3, Frame 5.3 needs none: it reuses Episode 1, Clip 7.1.
