#!/usr/bin/env python3
"""Make the MAGI-2 test run's images with an image model on OpenRouter.

Builds the 6 reference images (pilot/keyframes/refs/) and the 9 keyframes the
five test clips need (pilot/keyframes/ep*/), using the prompts in pilot/prompts/
exactly as written there. Anything that already exists is skipped, so it's safe
to rerun after a failure. Keyframes come out as 1080x1920 JPEGs, the size
magi2_render.py expects.

  python3 pilot/tools/make_test_images.py --dry-run      # show what would be made
  python3 pilot/tools/make_test_images.py                # make whatever is missing
  python3 pilot/tools/make_test_images.py --redo ep1/6.4-last --fallback-6-4

Needs OPENROUTER_API_KEY. Each image costs about $0.13 with the default model,
and OpenRouter refuses image requests when the balance is under $1.00.
NeNe here is a stand-in face for testing camera moves, not her likeness.
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
PROMPTS = PILOT / "prompts"
KEYFRAMES = PILOT / "keyframes"
REFS = KEYFRAMES / "refs"
LOG = KEYFRAMES / "image-usage.jsonl"
URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-5.4-image-2"

REF_JOBS = {"MAN_HOUSE": "9:16", "KICKBACK": "9:16", "DEE": "16:9", "MAN_95": "16:9", "NENE_B": "16:9", "GUN": "1:1"}
STAND_IN = "Original fictional character for a drama (a stand-in, not any real person). "
SUFFIX = ("\n\nUse the reference images for each tagged subject: match each person's face, hair and wardrobe, "
          "and the set and props. Output one single photographic film frame: not a reference sheet, no collage, "
          "no split screen, no text or captions.")
GUN_MATCH = "Put the pistol in the same place and at the same size in the frame as in reference image ep1/6.3-last."

# name: (episode, frame, which prompt, reference tags, (earlier keyframe to build from, instruction))
KEYFRAME_JOBS = {
    "ep1/2.3-first": ("1", "2.3", "**First shot**", ["DEE", "KICKBACK"], None),
    "ep1/2.3-last": ("1", "2.3", "**Last shot**", ["MAN_95", "GUN"], None),
    "ep1/6.3-last": ("1", "6.3", "**Last shot**", ["GUN"], None),
    "ep2/5.3-first": ("2", "5.3", "**First shot**", [], None),
    "ep3/4.1-first": ("3", "4.1", "**First shot**", [], None),
    "ep1/6.4-last": ("1", "6.4", "**Last shot**", ["GUN", "MAN_95", "MAN_HOUSE", "NENE_B"], ("ep1/6.3-last", GUN_MATCH)),
    "ep2/5.3-last": ("2", "5.3", "**Last shot**", [], ("ep2/5.3-first",
        "Make this by editing reference image ep2/5.3-first: keep the exact same top-down camera position, framing, "
        "table, towel position and lens; change only what this description changes.")),
    "ep3/4.1-middle": ("3", "4.1", "MIDDLE", ["NENE_B", "MAN_95", "GUN"], ("ep3/4.1-first",
        "Same car as reference image ep3/4.1-first: match its dashboard, upholstery, colors and night lighting.")),
    "ep3/4.1-last": ("3", "4.1", "**Last shot**", [], ("ep3/4.1-first",
        "Make this by editing reference image ep3/4.1-first: keep the exact same framing, dashboard and lighting; "
        "change only the clock to read 11:58 and show the car stopped.")),
}
PHASES = [["ep1/2.3-first", "ep1/2.3-last", "ep1/6.3-last", "ep2/5.3-first", "ep3/4.1-first"],
          ["ep1/6.4-last", "ep2/5.3-last", "ep3/4.1-middle", "ep3/4.1-last"]]


def block_after(text, marker):
    i = text.index(marker)
    return text[i:].split("```")[1].strip()


def ref_prompt(tag):
    p = block_after((PROMPTS / "00-start-here.md").read_text(encoding="utf-8"), f"**`@{tag}`")
    return (STAND_IN + p) if tag in ("DEE", "MAN_95", "NENE_B") else p


def keyframe_prompt(name, fallback_6_4=False):
    ep, frame, which, tags, prev = KEYFRAME_JOBS[name]
    if which == "MIDDLE":
        text = block_after((PROMPTS / f"magi-2/ep{ep}-magi2.md").read_text(encoding="utf-8"),
                           f"### Middle keyframe for {frame}")
    else:
        src = (PROMPTS / f"ep{ep}-prompts.md").read_text(encoding="utf-8")
        start = src.index(f"### Frame {frame} ·")
        end = src.find("\n### ", start + 5)
        section = src[start:end if end > 0 else None]
        if name == "ep1/6.4-last" and fallback_6_4:
            which = "**Fallback last shot**"
        text = block_after(section, which)
    refs = [(f"@{t}", REFS / f"{t}.png") for t in tags]
    if prev:
        refs.append((prev[0], KEYFRAMES / f"{prev[0]}.jpg"))
        text = prev[1] + "\n\n" + text
    text += SUFFIX if refs else "\n\nNo text or captions other than what is described."
    return text, refs


def data_url(path):
    mime = "image/png" if path.suffix == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def generate(label, prompt, refs, aspect, args):
    content = []
    for ref_label, path in refs:
        content.append({"type": "text", "text": f"Reference image {ref_label}:"})
        content.append({"type": "image_url", "image_url": {"url": data_url(path)}})
    content.append({"type": "text", "text": prompt})
    body = {"model": args.model, "modalities": ["image", "text"], "image_config": {"aspect_ratio": aspect},
            "messages": [{"role": "user", "content": content}], "usage": {"include": True}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"), method="POST", headers={
        "Authorization": f"Bearer {args.key}", "Content-Type": "application/json"})
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            payload = json.load(resp)
    except urllib.error.HTTPError as err:
        payload = {"error": err.read().decode("utf-8", "replace")[:600], "status": err.code}
    except (urllib.error.URLError, OSError) as exc:
        payload = {"error": f"network error: {exc}"}
    choice = (payload.get("choices") or [{}])[0]
    images = choice.get("message", {}).get("images") or []
    record = {"name": label, "model": args.model, "secs": round(time.time() - started, 1),
              "cost": (payload.get("usage") or {}).get("cost"), "error": payload.get("error")}
    if not images and not record["error"]:
        record["error"] = f"no image returned (finish: {choice.get('finish_reason')}): " \
                          f"{(choice.get('message', {}).get('content') or '')[:300]}"
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    if record["error"]:
        return None, record
    return base64.b64decode(images[0]["image_url"]["url"].split(",", 1)[1]), record


def save_keyframe(raw, dest):
    from PIL import Image  # pip install pillow
    import io
    dest.parent.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(raw)).convert("RGB").resize((1080, 1920), Image.LANCZOS).save(dest, quality=90)


def make_ref(tag, args):
    dest = REFS / f"{tag}.png"
    if dest.exists() and tag not in args.redo:
        return f"refs/{tag}.png: already there"
    if args.dry_run:
        return f"refs/{tag}.png: would make ({REF_JOBS[tag]})\n    {ref_prompt(tag)[:160]}…"
    raw, rec = generate(f"refs/{tag}", ref_prompt(tag), [], REF_JOBS[tag], args)
    if raw is None:
        return f"refs/{tag}.png: FAILED, {str(rec['error'])[:300]}"
    REFS.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return f"refs/{tag}.png: made (${rec['cost']})"


def make_keyframe(name, args):
    dest = KEYFRAMES / f"{name}.jpg"
    if dest.exists() and name not in args.redo:
        return f"{name}.jpg: already there"
    prompt, refs = keyframe_prompt(name, args.fallback_6_4)
    missing = [str(p) for _, p in refs if not p.exists()]
    if args.dry_run:
        return f"{name}.jpg: would make with {[r for r, _ in refs] or 'no references'}\n    {prompt[:160]}…"
    if missing:
        return f"{name}.jpg: SKIPPED, missing {missing}"
    raw, rec = generate(name, prompt, refs, "9:16", args)
    if raw is None:
        return f"{name}.jpg: FAILED, {str(rec['error'])[:300]}"
    save_keyframe(raw, dest)
    return f"{name}.jpg: made (${rec['cost']})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="show what would be made; send nothing")
    ap.add_argument("--redo", default="", help="comma-separated names to remake, e.g. ep1/6.4-last,DEE")
    ap.add_argument("--fallback-6-4", action="store_true", help="use the fallback prompt for ep1/6.4-last")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--parallel", type=int, default=5)
    args = ap.parse_args()
    args.redo = {x.strip() for x in args.redo.split(",") if x.strip()}
    args.key = os.environ.get("OPENROUTER_API_KEY", "")
    if not args.dry_run and not args.key:
        sys.exit("Set OPENROUTER_API_KEY first (or use --dry-run).")

    with ThreadPoolExecutor(args.parallel) as pool:
        print("Reference images:")
        for line in pool.map(lambda t: make_ref(t, args), REF_JOBS):
            print("  " + line)
        for i, phase in enumerate(PHASES, 1):
            print(f"Keyframes, phase {i}:")
            for line in pool.map(lambda n: make_keyframe(n, args), phase):
                print("  " + line)
    print("\nNext: python3 pilot/tools/magi2_render.py plan --test")


if __name__ == "__main__":
    main()
