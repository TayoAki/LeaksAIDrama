# MAGI-2 Prompts — Settings and What Changed

These files turn every frame into a MAGI-2 request: one prompt per clip, plus its settings. The image prompts for the first and last shots haven't changed: use the ones in `../ep1-prompts.md` and the other episode files, in your image tool, with the reference images. Seven frames also need a **middle keyframe**, and its image prompt is in this folder.

| File | Clips | Seconds | Cost at $0.08/s |
|---|---|---|---|
| [`ep1-magi2.md`](ep1-magi2.md) | 18 | 175 | $14.00 |
| [`ep2-magi2.md`](ep2-magi2.md) | 15 | 144 | $11.52 |
| [`ep3-magi2.md`](ep3-magi2.md) | 20 | 159 | $12.72 |
| **Total** | **53** | **478** | **$38.24 per full pass** |

At about three takes per clip, budget around $115. Audio is included in the price, and failed or refused runs aren't billed.

## Settings for every clip

| Parameter | Value | Why |
|---|---|---|
| `duration` | The clip's seconds (in each episode's table) | MAGI-2 accepts any whole number from 4 to 30, so every frame fits. |
| `aspect_ratio` | `"9:16"` | Set it explicitly. Keyframes with a different shape get center-cropped. |
| `resolution` | `"1080p"` | The only option. Output is 1080×1920 at 25 fps. |
| `image` | The clip's first keyframe | A 1080×1920 PNG or JPEG under 20 MB. |
| `end_image` | The clip's last keyframe | Needs `image`. |
| `generate_audio` | `true` | Ambience, effects and the five lip-synced lines come from the model. |
| `enhance_prompt` | `false` | My recommendation: the prompts are already complete, and the enhancer could add cuts, music or dialogue. Turn it on for a clip that comes back flat. |
| `seed` | Omit at first | Write down the seed of every take you keep, so you can re-render it. |

The parameter names above are Sandbase's. On **Sand AI's own API** (the script's default), first and last frames only work through its Ark-compatible route: the frames go in a `content` list as `image_url` items with `role: "first_frame"` and `role: "last_frame"`, and the shape is `ratio` instead of `aspect_ratio`. The other settings keep the same names. The script builds the right body for whichever provider you choose.

## What changed from the generic prompts

1. **No `@TAGS` in the video prompts.** MAGI-2 can't combine start and end frames with reference images in one request, so the faces, wardrobe and sets come only from the two keyframes. Make the keyframes with references in your image tool. In the MAGI prompts, each character is named by look, and that name stays the same in every prompt:

   | Character | Name used in every MAGI-2 prompt |
   |---|---|
   | NeNe, 1988 | the young woman with the glossy asymmetrical bob |
   | NeNe, 1995 | the woman with the short finger-waved pixie cut |
   | THE MAN, 1988 | the tall man with the high-top fade |
   | THE MAN, 1995 | the tall man with the goatee |
   | HIS MAMA | the older woman with silver-streaked curls |
   | DEE | her friend with box braids |

2. **Seven frames are split into two clips.** A face that appears mid-clip but isn't in either keyframe gets invented by the model. Each of these frames gets a middle keyframe, and the two halves meet on it, so they cut together seamlessly: **Ep 1: 5.1 and 6.3 · Ep 2: 4.2 · Ep 3: 3.2, 4.1, 5.1 and 8.1.** Each half is at least 4 s, the shortest MAGI-2 allows.
3. **The official prompt structure.** Every prompt has an Overview, then a `Shot 1 | 0–N seconds | …` timeline with `At N seconds, …` cues, then **Visual and sound continuity**. Every timeline ends exactly at the clip's length, because MAGI-2 compresses a timeline that doesn't fit. Each prompt also says *one continuous take, no cuts*, because MAGI-2 can cut inside a clip.
4. **Sound is written into each prompt.** It covers the ambience, effects timed to the action, *no music* (the score goes on in the edit), and *no dialogue* except in the five lip-sync clips. Those name who speaks, how and when, and quote the line exactly.
5. **Exclusions live in the prompt text.** MAGI-2 has no negative-prompt parameter, so "no music, narration, subtitles, on-screen text or watermark" ends every prompt.

## Sound plan

- **Keep:** the room tone, rain, crowds, footsteps and door sounds MAGI-2 generates. They're already in sync with the picture. Mix them under the VO.
- **Replace:** the knocks MAGI-2 generates in E1 2.2, E2 7.2 and E3 9.1. Use them as a sync guide and lay the series' one knock recording on top.
- **Voices:** with start and end frames, MAGI-2 can't take a voice reference, so the same character may sound different in each clip (NeNe speaks in E1 2.4 and E3 5.4). For consistent voices, re-record the six lines with your actors and lay them over MAGI-2's lip movement.
- **If a clip comes back with stray voices or music,** rerun it with `generate_audio: false` and build its sound in the edit.

## Test the risky moves cheaply first

Four frames ask for the hardest moves: **E1 2.3** (pushing through the peephole), **E1 6.4** (the gun morph), **E2 5.3** (the rose time-lapse) and **E3 4.1** (the car drift, which is two clips, 4.1a and 4.1b). Run each once at 4–6 s ($0.32–0.48) before the full length. The step-by-step plan, with every prompt it needs, is [`../../test-run.md`](../../test-run.md). MAGI-2 compresses the timeline to fit, so a short run shows whether the move works, not its pacing.

## Running the script

[`../../tools/magi2_render.py`](../../tools/magi2_render.py) sends the clips to MAGI-2 through **Sand AI's own API** (the default, `--provider sandai`) or through **Sandbase** (`--provider sandbase`). It reads the prompts and settings straight from these episode files, so an edit to a prompt here goes out on the next run. It needs Python 3.8 or later and nothing else.

1. **Put the keyframes in `pilot/keyframes/`** under the names listed in [`../../keyframes/README.md`](../../keyframes/README.md), for example `ep1/2.3-first.png`.
2. **Check before spending anything.** This sends nothing; it shows which keyframes are missing or the wrong shape, and what the run would cost:
   ```bash
   python3 pilot/tools/magi2_render.py plan
   ```
3. **Set your key.** For Sand AI, create one at platform.sand.ai/app/keys/:
   ```bash
   export SAND_API_KEY=your-key-here
   ```
   For Sandbase, use `SANDBASE_API_KEY` (Sandbase console → Developer → API Keys) and add `--provider sandbase` to the commands below.
4. **Test the four risky frames** (5 clips at 5 s each, about $2):
   ```bash
   python3 pilot/tools/magi2_render.py run --test --max-spend 3
   ```
5. **Render an episode, or everything:**
   ```bash
   python3 pilot/tools/magi2_render.py run --episode 3 --max-spend 15
   ```
   ```bash
   python3 pilot/tools/magi2_render.py run --max-spend 40
   ```
6. **See what you have:**
   ```bash
   python3 pilot/tools/magi2_render.py status
   ```

How it behaves:
- **Spending is capped.** `run` refuses to submit if the estimate is over `--max-spend` (default $5).
- **Safe to rerun.** Every take goes into `pilot/renders/manifest.json`. A rerun polls clips that are still rendering instead of resubmitting them, skips clips that already have enough takes, and retries the ones that failed.
- **More takes:** `--takes 3` keeps going until each selected clip has three finished takes. Videos land in `pilot/renders/ep1/2.4/take-01.mp4`, `take-02.mp4` and so on; short test runs are saved as `draft5s-01.mp4`, so they never count as finished takes.
- **Busy errors are retried.** When Sandbase says the account is at its limit (HTTP 429), the request was refused and not charged, so the script waits and tries again. It never resends a request whose outcome is unclear, because that could bill twice. Those takes are marked `unknown`; check the Sandbase console before rerunning them.
- **How many at once:** 5 on Sand AI (extra accepted runs wait in Sand AI's queue) and 2 on Sandbase (its lowest tier refuses more). Sand AI allows only 20 status checks a minute, so the script checks each run every 20 s there, 8 s on Sandbase. Change either with `--concurrency` and `--poll`.
- **Failed runs:** Sandbase says it doesn't bill them. Sand AI doesn't say either way, so the summary lists failed Sand AI runs separately instead of counting them as free.
- **Images go inline** as `data:` URLs, so nothing needs hosting. If your images are already online, pass `--image-base-url https://…/keyframes` and the script sends `…/ep1/2.3-first.png`-style links instead.
- **Other switches:** `--clips E1-2.4,E3-5.4`, `--seed 1234`, `--no-audio`, `--enhance`, `--duration 6`. Run with `--help` for the full list.
- **Tested against mock servers built from each provider's docs, not the real APIs.** The first real run is the real test, so start with `--test`. Neither provider documents every detail of its replies, so the script stores what comes back (status, seed, error) in the manifest.

## Content checks

Every request passes Sand AI's content checks, and a refused request isn't charged. Gun clips are the likeliest to be refused. The fallback keyframes for E1 6.4 and E2 6.2 are in the generic prompt files. Hosts also ask for consent from anyone whose face or voice appears, which the rights checklist in `../../README.md` already covers.

## Sources

- [Sand AI: Ark-compatible generations (first and last frames)](https://platform.sand.ai/docs/ark-generations/)
- [Sand AI: API keys](https://platform.sand.ai/docs/api-keys/) · [limits](https://platform.sand.ai/docs/limits/) · [errors](https://platform.sand.ai/docs/errors/) · [pricing](https://platform.sand.ai/docs/model-pricing/)

- [MAGI-2 prompt guide (Sand AI)](https://sand.ai/resource/magi-2-prompt-guide/)
- [MAGI-2 API (Sandbase)](https://www.sandbase.ai/models/sandai/magi-2)
- [MAGI-2 API listing (Wiro)](https://wiro.ai/models/sandai/magi-2)
