#!/usr/bin/env python3
"""Render the pilot's MAGI-2 clips through Sandbase's /v1/run API.

Reads every clip's prompt and settings from pilot/prompts/magi-2/ep*-magi2.md,
sends the clip's first and last keyframes from pilot/keyframes/, waits for the
render, downloads the MP4 into pilot/renders/, and records every take in
pilot/renders/manifest.json.

Commands:
  plan    (default) Check keyframes and print what would be sent and what it
          would cost. Sends nothing.
  run     Submit clips, poll, download. Needs SANDBASE_API_KEY and stays under
          --max-spend. Rerunning resumes: clips still rendering are polled, not
          resubmitted, and clips that already have enough takes are skipped.
  status  Summarize the manifest: takes per clip, failures, money spent.

Examples:
  python3 pilot/tools/magi2_render.py plan
  python3 pilot/tools/magi2_render.py run --test --max-spend 3
  python3 pilot/tools/magi2_render.py run --episode 3 --max-spend 15
  python3 pilot/tools/magi2_render.py run --clips E1-2.4,E3-5.4 --takes 3 --max-spend 5
  python3 pilot/tools/magi2_render.py status

Standard library only; Python 3.8+.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

PRICE_PER_SECOND = 0.08
MODEL = "sandai/magi-2"
DEFAULT_API = "https://api.sandbase.ai"
TEST_CLIPS = ["E1-2.3", "E1-6.4", "E2-5.3", "E3-4.1a", "E3-4.1b"]
TEST_DURATION = 5
TERMINAL = {"completed", "failed", "timeout"}
IN_FLIGHT = {"pending", "running"}
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
MAX_IMAGE_BYTES = 30_000_000
PILOT = Path(__file__).resolve().parent.parent

PRINT_LOCK = threading.Lock()
STOP = threading.Event()


def say(msg):
    with PRINT_LOCK:
        print(msg, flush=True)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- clip list

class Clip:
    def __init__(self, episode, clip_id, duration, first_ref, last_ref, speech, prompt):
        self.episode = episode
        self.clip_id = clip_id
        self.duration = duration
        self.first_ref = first_ref
        self.last_ref = last_ref
        self.speech = speech
        self.prompt = prompt

    @property
    def key(self):
        return f"E{self.episode}-{self.clip_id}"


ROW_RE = re.compile(r"^\| (\d+\.\d+[ab]?) \| (\d+|—) \| (.*?) \| (.*?) \| (.*?) \|\s*$", re.M)
BLOCK_RE = re.compile(r"^### Clip (\d+\.\d+[ab]?) · (\d+) s[^\n]*\n```\n(.*?)\n```", re.M | re.S)
REF_RE = re.compile(r"(?:Ep (\d), )?(\d+\.\d+) (first shot|last shot|middle)")
KIND = {"first shot": "first", "last shot": "last", "middle": "middle"}


def parse_ref(cell, episode):
    m = REF_RE.search(cell.replace("*", ""))
    if not m:
        raise ValueError(f"can't read keyframe reference {cell!r}")
    return (int(m.group(1) or episode), m.group(2), KIND[m.group(3)])


def load_clips(prompts_dir):
    clips = []
    files = sorted(Path(prompts_dir).glob("ep*-magi2.md"))
    if not files:
        sys.exit(f"No ep*-magi2.md files in {prompts_dir}")
    for f in files:
        episode = int(re.match(r"ep(\d+)", f.name).group(1))
        text = f.read_text(encoding="utf-8")
        blocks = {cid: (int(d), body) for cid, d, body in BLOCK_RE.findall(text)}
        for cid, dur, first, last, speech in ROW_RE.findall(text):
            if dur == "—":
                continue  # reused clip, nothing to render
            if cid not in blocks:
                sys.exit(f"{f.name}: clip {cid} is in the table but has no prompt block")
            if blocks[cid][0] != int(dur):
                sys.exit(f"{f.name}: clip {cid} is {dur} s in the table but {blocks[cid][0]} s in its heading")
            clips.append(Clip(episode, cid, int(dur), parse_ref(first, episode),
                              parse_ref(last, episode), speech.strip(), blocks[cid][1]))
    return clips


# ---------------------------------------------------------------- keyframes

def keyframe_path(keyframes_dir, ref):
    ep, frame, kind = ref
    folder = Path(keyframes_dir) / f"ep{ep}"
    for ext in IMAGE_EXTS:  # build the name by hand: "2.3-first" would fool Path.with_suffix
        p = folder / f"{frame}-{kind}{ext}"
        if p.exists():
            return p
    return None


def keyframe_name(ref):
    ep, frame, kind = ref
    return f"ep{ep}/{frame}-{kind}.png"


def image_size(path):
    """Width and height of a PNG or JPEG, or None for other formats."""
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n"):
            return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
        if head[:2] != b"\xff\xd8":
            return None
        fh.seek(2)
        while True:
            marker = fh.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            if marker[1] in (0xD8, 0x01) or 0xD0 <= marker[1] <= 0xD7:
                continue
            length = int.from_bytes(fh.read(2), "big")
            if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                data = fh.read(5)
                return int.from_bytes(data[3:5], "big"), int.from_bytes(data[1:3], "big")
            fh.seek(length - 2, 1)


def check_keyframe(path):
    """Return a list of problems with a keyframe file (empty if it's fine)."""
    problems = []
    size = path.stat().st_size
    if size >= MAX_IMAGE_BYTES:
        problems.append(f"{size:,} bytes (limit {MAX_IMAGE_BYTES:,})")
    dims = image_size(path)
    if dims and abs(dims[0] / dims[1] - 9 / 16) > 0.01:
        problems.append(f"{dims[0]}x{dims[1]} is not 9:16 (MAGI-2 will crop it)")
    return problems


def image_value(path, base_url, keyframes_dir):
    if base_url:
        rel = path.relative_to(keyframes_dir).as_posix()
        return base_url.rstrip("/") + "/" + rel
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{MIME[path.suffix.lower()]};base64,{data}"


# ---------------------------------------------------------------- manifest

class Manifest:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()
        self.data = {"version": 1, "takes": []}
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)

    def takes(self, clip_key=None):
        return [t for t in self.data["takes"] if clip_key is None or t["clip"] == clip_key]

    def add(self, take):
        with self.lock:
            self.data["takes"].append(take)
            self.save()
            return take

    def update(self, take, **fields):
        with self.lock:
            take.update(fields)
            self.save()

    def next_number(self, clip_key, kind):
        with self.lock:
            nums = [t["take"] for t in self.data["takes"] if t["clip"] == clip_key and t["kind"] == kind]
            return max(nums, default=0) + 1


# ---------------------------------------------------------------- HTTP

def api_call(method, url, key, body=None, timeout=180):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", "magi2-render/1.0")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as err:
        raw = err.read()
        try:
            payload = json.loads(raw)
        except ValueError:
            payload = {"error": raw.decode("utf-8", "replace")[:500]}
        return err.code, payload


def error_text(payload):
    err = payload.get("error") if isinstance(payload, dict) else payload
    if err is None:
        err = payload
    return err if isinstance(err, str) else json.dumps(err)[:500]


def download(url, dest, timeout=600):
    """Fetch a finished video. No API key is sent: the file lives on another host."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    req = urllib.request.Request(url, headers={"User-Agent": "magi2-render/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as fh:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            fh.write(chunk)
    os.replace(tmp, dest)


# ---------------------------------------------------------------- one take

def submit(clip, take, args, key, manifest):
    """Create the run. Returns True if it was accepted and should be polled."""
    first = keyframe_path(args.keyframes, clip.first_ref)
    last = keyframe_path(args.keyframes, clip.last_ref)
    body = {
        "model": MODEL,
        "prompt": clip.prompt,
        "image": image_value(first, args.image_base_url, args.keyframes),
        "end_image": image_value(last, args.image_base_url, args.keyframes),
        "duration": take["duration"],
        "aspect_ratio": "9:16",
        "resolution": "1080p",
        "generate_audio": not args.no_audio,
        "enhance_prompt": args.enhance,
    }
    if args.seed is not None:
        body["seed"] = args.seed
    url = f"{args.api_base.rstrip('/')}/v1/run"
    for attempt in range(1, args.busy_retries + 2):
        if STOP.is_set():
            manifest.update(take, status="not_submitted", error="stopped before submitting")
            return False
        try:
            code, payload = api_call("POST", url, key, body)
        except (urllib.error.URLError, OSError) as exc:
            # The request may or may not have reached Sandbase, so don't resend it.
            manifest.update(take, status="unknown", error=f"network error while submitting: {exc}; "
                            "check the Sandbase console before rerunning this clip")
            say(f"  {clip.key}: network error while submitting, not retried ({exc})")
            return False
        if code in (200, 201, 202) and payload.get("id"):
            manifest.update(take, run_id=payload["id"], status=payload.get("status", "pending"),
                            submitted_at=now())
            say(f"  {clip.key}: submitted ({take['duration']} s) as run {payload['id']}")
            return True
        if code == 429:
            # Over the concurrency or rate limit: rejected, not queued, not charged.
            wait = min(args.busy_wait * attempt, 120)
            say(f"  {clip.key}: Sandbase is busy ({error_text(payload)}); retrying in {wait} s")
            time.sleep(wait)
            continue
        msg = f"HTTP {code}: {error_text(payload)}"
        manifest.update(take, status="rejected", error=msg)
        say(f"  {clip.key}: rejected, {msg}")
        if code in (401, 402, 403):
            say("  Stopping: fix the API key or billing, then rerun.")
            STOP.set()
        return False
    manifest.update(take, status="not_submitted", error="still busy after retries")
    return False


def poll(clip, take, args, key, manifest):
    url = f"{args.api_base.rstrip('/')}/v1/run/{take['run_id']}"
    started = time.time()
    last_status = take.get("status")
    while True:
        try:
            code, payload = api_call("GET", url, key, timeout=60)
        except (urllib.error.URLError, OSError) as exc:
            code, payload = None, {"error": str(exc)}
        if code == 200:
            status = payload.get("status", "unknown")
            if status != last_status:
                manifest.update(take, status=status)
                if status not in TERMINAL:
                    say(f"  {clip.key}: {status}")
                last_status = status
            if status in TERMINAL:
                return finish(clip, take, payload, args, manifest)
        elif code in (401, 403, 404):
            manifest.update(take, error=f"HTTP {code} while polling: {error_text(payload)}")
            say(f"  {clip.key}: can't read run {take['run_id']} (HTTP {code}); rerun later to resume")
            return
        if time.time() - started > args.max_wait:
            manifest.update(take, error=f"still {last_status} after {args.max_wait} s; rerun to resume")
            say(f"  {clip.key}: still {last_status} after {args.max_wait} s; rerun later to resume")
            return
        if STOP.is_set() and args.stop_polling:
            return
        time.sleep(args.poll)


def finish(clip, take, payload, args, manifest):
    status = payload["status"]
    fields = {"finished_at": now()}
    if payload.get("seed") is not None:
        fields["seed"] = payload["seed"]
    if status != "completed":
        fields["error"] = error_text(payload) if payload.get("error") else status
        manifest.update(take, **fields)
        say(f"  {clip.key}: {status}, {fields['error']} (not billed)")
        return
    outputs = payload.get("outputs") or []
    url = outputs[0].get("url") if outputs else None
    fields["output_url"] = url
    fields["cost"] = round(take["duration"] * PRICE_PER_SECOND, 2)
    if not url:
        fields["error"] = "completed but no output URL in the response"
        manifest.update(take, **fields)
        say(f"  {clip.key}: completed, but the response had no video URL")
        return
    dest = Path(args.out) / f"ep{clip.episode}" / clip.clip_id / f"{take['kind']}-{take['take']:02d}.mp4"
    try:
        download(url, dest)
        fields["file"] = dest.relative_to(Path(args.out)).as_posix()
        say(f"  {clip.key}: done → {dest}")
    except (urllib.error.URLError, OSError) as exc:
        fields["error"] = f"render finished but download failed: {exc}; the URL is in the manifest"
        say(f"  {clip.key}: finished, but the download failed ({exc}); URL saved in the manifest")
    manifest.update(take, **fields)


def run_take(clip, take, args, key, manifest):
    try:
        if not take.get("run_id"):
            if not submit(clip, take, args, key, manifest):
                return
        poll(clip, take, args, key, manifest)
    except Exception as exc:  # keep one bad clip from killing the batch
        manifest.update(take, error=f"script error: {exc}")
        say(f"  {clip.key}: script error, {exc}")


# ---------------------------------------------------------------- selection

def select(clips, args):
    chosen = clips
    if args.test:
        chosen = [c for c in clips if c.key in TEST_CLIPS]
    if args.episode:
        chosen = [c for c in chosen if c.episode == args.episode]
    if args.clips:
        wanted = {w.strip().upper() for w in args.clips.split(",") if w.strip()}
        wanted = {w if w.startswith("E") else f"E{w}" for w in wanted}
        unknown = wanted - {c.key.upper() for c in clips}
        if unknown:
            sys.exit(f"Unknown clip(s): {', '.join(sorted(unknown))}. Use keys like E1-2.4 or E3-4.1a.")
        chosen = [c for c in chosen if c.key.upper() in wanted]
    return chosen


def take_duration(clip, args):
    if args.duration:
        return args.duration
    if args.test:
        return TEST_DURATION
    return clip.duration


def plan_work(chosen, args, manifest):
    """Which new takes to submit, plus in-flight takes to resume."""
    resume, new = [], []
    for clip in chosen:
        dur = take_duration(clip, args)
        kind = "take" if dur == clip.duration else f"draft{dur}s"
        same = [t for t in manifest.takes(clip.key) if t["kind"] == kind]
        flying = [t for t in same if t.get("run_id") and t.get("status") in IN_FLIGHT]
        done = [t for t in same if t.get("status") == "completed"]
        resume += [(clip, t) for t in flying]
        for _ in range(max(0, args.takes - len(done) - len(flying))):
            new.append((clip, kind, dur))
    return resume, new


# ---------------------------------------------------------------- commands

def cmd_plan(clips, args, manifest, quiet=False):
    chosen = select(clips, args)
    resume, new = plan_work(chosen, args, manifest)
    missing, warnings = set(), []
    lines = []
    for clip in chosen:
        marks = []
        for ref in (clip.first_ref, clip.last_ref):
            p = keyframe_path(args.keyframes, ref)
            if p is None:
                missing.add(keyframe_name(ref))
                marks.append(f"✗ {keyframe_name(ref)}")
            else:
                marks.append(f"✓ ep{ref[0]}/{p.name}")
                warnings += [f"{p}: {w}" for w in check_keyframe(p)]
        queued = sum(1 for c, *_ in new if c is clip)
        lines.append(f"  {clip.key:<9} {take_duration(clip, args):>2} s  {marks[0]:<28} {marks[1]:<28} "
                     f"{'lip-sync' if 'lip' in clip.speech else '':<8} new takes: {queued}")
    cost = sum(d for _, _, d in new) * PRICE_PER_SECOND
    if not quiet:
        print(f"{len(chosen)} clip(s) selected. Keyframes from {args.keyframes}\n")
        print("\n".join(lines))
        print()
        if resume:
            print(f"{len(resume)} take(s) still rendering from an earlier run will be polled, not resubmitted.")
        print(f"New takes to submit: {len(new)}, {sum(d for _, _, d in new)} s, about ${cost:.2f}")
        spent = sum(t.get("cost", 0) for t in manifest.takes())
        print(f"Spent so far (completed takes in the manifest): ${spent:.2f}")
        if args.test or args.duration:
            print(f"Draft length: {take_duration(chosen[0], args) if chosen else '-'} s per clip "
                  "(MAGI-2 compresses the timeline to fit; this tests the move, not the pacing).")
        if missing:
            print(f"\nMissing {len(missing)} keyframe(s). Expected names, e.g. {sorted(missing)[0]} "
                  f"(.png, .jpg or .webp) under {args.keyframes}")
        for w in warnings:
            print(f"Warning: {w}")
    return chosen, resume, new, missing, cost


def cmd_run(clips, args, manifest):
    chosen, resume, new, missing, cost = cmd_plan(clips, args, manifest)
    if not resume and not new:
        print("\nNothing to do: every selected clip already has enough takes.")
        return 0
    if missing and new:
        print("\nNot submitting: add the missing keyframes first (or narrow the selection with --clips).")
        return 1
    if cost > args.max_spend + 1e-9:
        print(f"\nNot submitting: about ${cost:.2f} is over --max-spend ${args.max_spend:.2f}. "
              "Raise --max-spend or select fewer clips.")
        return 1
    key = os.environ.get("SANDBASE_API_KEY")
    if not key:
        print("\nNot submitting: set SANDBASE_API_KEY (Sandbase console → Developer → API Keys).")
        return 1
    print(f"\nRunning {len(resume)} resumed + {len(new)} new take(s), "
          f"{args.concurrency} at a time. Ctrl-C stops new submissions.\n")
    jobs = list(resume)
    for clip, kind, dur in new:
        take = manifest.add({
            "clip": clip.key, "kind": kind, "take": manifest.next_number(clip.key, kind),
            "duration": dur, "status": "queued", "run_id": None,
            "prompt_sha256": hashlib.sha256(clip.prompt.encode("utf-8")).hexdigest()[:16],
            "image": keyframe_name(clip.first_ref), "end_image": keyframe_name(clip.last_ref),
            "generate_audio": not args.no_audio, "enhance_prompt": args.enhance,
            "seed": args.seed, "created_at": now(),
        })
        jobs.append((clip, take))
    try:
        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            futures = [pool.submit(run_take, clip, take, args, key, manifest) for clip, take in jobs]
            for fut in as_completed(futures):
                fut.result()
    except KeyboardInterrupt:
        STOP.set()
        say("\nStopping new submissions. Runs already submitted keep rendering on Sandbase "
            "(and are billed if they finish); rerun `run` to collect them.")
        return 130
    print()
    return cmd_status(clips, args, manifest, only=chosen)


def cmd_status(clips, args, manifest, only=None):
    keys = [c.key for c in (only or clips)]
    print(f"{'clip':<9} {'done':>4} {'drafts':>6} {'failed':>6} {'rendering':>9}  latest")
    for k in keys:
        ts = manifest.takes(k)
        if not ts and only is None:
            continue
        done = [t for t in ts if t.get("status") == "completed" and t["kind"] == "take"]
        drafts = [t for t in ts if t.get("status") == "completed" and t["kind"] != "take"]
        failed = [t for t in ts if t.get("status") in ("failed", "timeout", "rejected", "unknown")]
        flying = [t for t in ts if t.get("status") in IN_FLIGHT]
        latest = ts[-1] if ts else {}
        note = latest.get("file") or latest.get("error") or latest.get("status", "")
        print(f"{k:<9} {len(done):>4} {len(drafts):>6} {len(failed):>6} {len(flying):>9}  {note}")
    spent = sum(t.get("cost", 0) for t in manifest.takes())
    print(f"\nSpent on completed takes: ${spent:.2f} (failed runs aren't billed). Manifest: {manifest.path}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="plan", choices=["plan", "run", "status"])
    sel = ap.add_argument_group("which clips")
    sel.add_argument("--episode", type=int, choices=[1, 2, 3], help="only this episode")
    sel.add_argument("--clips", help="comma-separated clip keys, e.g. E1-2.4,E3-4.1a")
    sel.add_argument("--test", action="store_true",
                     help=f"only the risky moves ({', '.join(TEST_CLIPS)}) at {TEST_DURATION} s each")
    gen = ap.add_argument_group("generation")
    gen.add_argument("--takes", type=int, default=1, help="completed takes wanted per clip (default 1)")
    gen.add_argument("--duration", type=int, choices=range(4, 31), metavar="4-30",
                     help="override every clip's length (cheap drafts)")
    gen.add_argument("--seed", type=int, help="fixed seed (0-4294967295); omit for random")
    gen.add_argument("--no-audio", action="store_true", help="generate_audio false")
    gen.add_argument("--enhance", action="store_true", help="enhance_prompt true (default false)")
    lim = ap.add_argument_group("limits")
    lim.add_argument("--max-spend", type=float, default=5.0, help="refuse to submit more than this, in USD (default 5)")
    lim.add_argument("--concurrency", type=int, default=2,
                     help="runs in flight at once (default 2, the lowest Sandbase tier's limit)")
    lim.add_argument("--poll", type=float, default=8.0, help="seconds between status checks (default 8)")
    lim.add_argument("--max-wait", type=float, default=3600, help="give up polling a run after this many seconds")
    lim.add_argument("--busy-retries", type=int, default=20, help="retries when Sandbase says it's busy (429)")
    lim.add_argument("--busy-wait", type=int, default=15, help="base wait before a busy retry, seconds")
    paths = ap.add_argument_group("paths")
    paths.add_argument("--prompts", default=str(PILOT / "prompts" / "magi-2"))
    paths.add_argument("--keyframes", default=str(PILOT / "keyframes"))
    paths.add_argument("--out", default=str(PILOT / "renders"))
    paths.add_argument("--image-base-url", help="send hosted URLs (BASE/ep1/1.1-first.png) instead of inline images")
    paths.add_argument("--api-base", default=DEFAULT_API, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    args.stop_polling = False
    args.keyframes = Path(args.keyframes)
    if args.seed is not None and not 0 <= args.seed <= 4294967295:
        ap.error("--seed must be between 0 and 4294967295")
    if args.concurrency < 1 or args.takes < 1:
        ap.error("--concurrency and --takes must be at least 1")

    clips = load_clips(args.prompts)
    manifest = Manifest(Path(args.out) / "manifest.json")
    if args.command == "plan":
        cmd_plan(clips, args, manifest)
        return 0
    if args.command == "status":
        return cmd_status(clips, args, manifest)
    return cmd_run(clips, args, manifest)


if __name__ == "__main__":
    sys.exit(main())
