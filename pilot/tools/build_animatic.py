#!/usr/bin/env python3
"""Build a storyboard animatic for one episode: stills cut to the VO, with captions and sound.

Reads pilot/animatic/ep<N>-shots.json and works in pilot/animatic/ep<N>/:
  audio/   scratch VO and dialogue (made by --step audio with the Piper voice engine)
  vo/      YOUR recordings, if any: name a file like the scratch one (e.g. 4.4-1.wav) and it wins
  frames/  storyboard sketches, one per shot (made by --step frames through OpenRouter)
  sheets/  one model sheet per character, attached to every frame that character appears in
and writes pilot/animatic/ep<N>-animatic.mp4 plus ep<N>-timing.md (when every shot starts and ends).
The soundtrack is one continuous mix: every line at its time, the score cues listed under "music"
in the shot list (ducked under voices), and a faint room tone, so there is never digital silence.

Every shot lasts as long as its lines need (VO first, as editors cut it), or its listed
"dur" for silent shots, so re-recording the VO re-times the whole cut automatically.

  python3 pilot/tools/build_animatic.py 1 --step audio    # needs Piper (see PIPER_* below)
  python3 pilot/tools/build_animatic.py 1 --step sheets   # one pencil model sheet per character (~$0.04 each)
  python3 pilot/tools/build_animatic.py 1 --step frames   # needs OPENROUTER_API_KEY; ~$0.04 a frame, drawn from the sheets
  python3 pilot/tools/build_animatic.py 1 --step cut      # needs ffmpeg
  python3 pilot/tools/build_animatic.py 1                 # all three; existing files are kept

Environment:
  PIPER_PY      python that has piper-tts installed (default: this python)
  PIPER_VOICES  folder with the .onnx voice files named below
  OPENROUTER_API_KEY, ANIMATIC_IMAGE_MODEL (default google/gemini-2.5-flash-image)
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import textwrap
import urllib.error
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
ANIM = PILOT / "animatic"
FPS = 25
W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FONT_ITALIC = "/usr/share/fonts/opentype/inter/Inter-MediumItalic.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
VOICES = {  # stock Piper voices; nobody real is imitated
    "NARRATOR": ("en_US-hfc_female-medium", 1.0),
    "NENE": ("en_US-hfc_female-medium", 0.95),
    "THE MAN": ("en_US-ryan-medium", 1.0),
    "HIS MAMA": ("en_US-lessac-medium", 1.12),
}
STYLE = ("Rough film storyboard sketch: black pencil and gray marker on white paper, loose expressive lines, simple "
         "shading, cinematic composition, vertical 9:16 frame filling the whole image. No text, no captions, no "
         "panel borders, no color.")
SIZE_NAMES = {  # explicit framing, because image models drift toward medium shots
    "ECU": "Extreme close-up: the subject alone fills the entire frame (only the eyes, a hand or a single object)",
    "CU": "Close-up: only the head and the top of the shoulders fill the frame",
    "MCU": "Medium close-up: head and chest fill the frame",
    "MS": "Medium shot: framed from the waist up",
    "MW": "Medium-wide shot: whole bodies in the room",
    "WIDE": "Wide shot: the whole place, people small in frame",
    "OTS": "Over-the-shoulder shot: a dark, blurred shoulder in the near foreground",
    "POV": "Point-of-view shot",
}
LEAD, GAP = 0.08, 0.2           # picture leads the voice slightly; gap between lines in one shot
END_SENTENCE = re.compile(r'([.!?]|\.\.\.|…)["”’]?\s*$')
BEAT_BREATH = 0.25               # extra air at the end of each beat


def tail_for(item):
    """Pause after a line: a breath after a full sentence, almost none mid-sentence, so VO carries over the cut."""
    if item["type"] in ("sync", "os", "break"):
        return 0.3
    return 0.35 if END_SENTENCE.search(item["text"]) else 0.04


def load(ep):
    spec = json.loads((ANIM / f"ep{ep}-shots.json").read_text(encoding="utf-8"))
    shots = [s for b in spec["beats"] for s in b["shots"]]
    return spec, shots


def tts_text(text):
    """Spelling tweaks so the scratch voice reads naturally. The script itself never changes."""
    t = text.replace("…", "...").replace("’", "'")
    t = re.sub(r"\bOo\b", "Ooh,", t)
    return t.replace("gon'", "gonna").replace("lookin'", "lookin")


def speaker(item):
    if item["type"] in ("vo", "break"):
        return "NARRATOR" if item["type"] == "vo" else "NENE"
    return item.get("who", "NARRATOR")


def line_files(ep, shot):
    out = []
    for i, item in enumerate(a for a in shot.get("audio", []) if a["type"] != "sfx"):
        name = f"{shot['id']}-{i + 1}.wav"
        mine = ANIM / f"ep{ep}" / "vo" / name
        out.append((item, mine if mine.exists() else ANIM / f"ep{ep}" / "audio" / name))
    return out


def wav_seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


# ------------------------------------------------------------------ audio

def make_sfx(folder):
    sfx = {
        "knock3": "aevalsrc='(0.9*sin(2*PI*70*mod(t,0.42))+0.6*(random(0)-0.5))*exp(-18*mod(t,0.42))*lt(t,1.26)':s=48000:d=1.5",
        "slam": "aevalsrc='(1.0*sin(2*PI*55*t)+0.8*(random(0)-0.5))*exp(-9*t)':s=48000:d=0.9",
        "click": "aevalsrc='(0.7*(random(0)-0.5))*exp(-140*t)+0.3*sin(2*PI*2400*t)*exp(-200*t)':s=48000:d=0.25",
    }
    for name, src in sfx.items():
        out = folder / f"sfx-{name}.wav"
        if not out.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-ac", "1", str(out)], check=True)


def step_audio(ep, shots):
    py = os.environ.get("PIPER_PY", sys.executable)
    voices = Path(os.environ.get("PIPER_VOICES", ANIM / "voices"))
    folder = ANIM / f"ep{ep}" / "audio"
    folder.mkdir(parents=True, exist_ok=True)
    make_sfx(folder)
    made = 0
    for shot in shots:
        for i, item in enumerate(a for a in shot.get("audio", []) if a["type"] != "sfx"):
            out = folder / f"{shot['id']}-{i + 1}.wav"
            said = out.with_suffix(".txt")
            if out.exists() and said.exists() and said.read_text(encoding="utf-8") == item["text"]:
                continue  # already recorded with this exact text
            model, length = VOICES[speaker(item)]
            subprocess.run([py, "-m", "piper", "-m", str(voices / f"{model}.onnx"), "--length-scale", str(length),
                            "-f", str(out)], input=tts_text(item["text"]).encode(), check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            said.write_text(item["text"], encoding="utf-8")
            made += 1
    print(f"audio: {made} line(s) made in {folder}")


# ------------------------------------------------------------------ frames

def sketch_prompt(spec, shot):
    text = shot["sketch"]
    for tag, desc in sorted(spec["characters"].items(), key=lambda kv: -len(kv[0])):
        text = text.replace(f"{tag}'s", f"{desc}'s").replace(tag, desc)
    return f"{SIZE_NAMES.get(shot.get('size'), 'Shot')}: {text}. {STYLE}"


def sheet_path(ep, tag):
    return ANIM / f"ep{ep}" / "sheets" / f"{tag}.jpg"


def data_url(path):
    return "data:image/jpeg;base64," + base64.b64encode(Path(path).read_bytes()).decode("ascii")


def tags_in(spec, text):
    return [t for t in sorted(spec["characters"], key=len, reverse=True) if re.search(rf"\b{t}\b", text)]


def generate_frame(spec, shot, dest, model, key, ep=None, aspect="9:16", prompt=None):
    content = []
    sheets = [t for t in tags_in(spec, shot.get("sketch", "")) if ep and sheet_path(ep, t).exists()]
    for t in sheets:
        content.append({"type": "text", "text": f"Character sheet for {spec['characters'][t]}:"})
        content.append({"type": "image_url", "image_url": {"url": data_url(sheet_path(ep, t))}})
    text = prompt or sketch_prompt(spec, shot)
    if sheets:
        text = ("Draw the scene below. Every person in it must match their attached character sheet exactly: same "
                "face, hair, build and clothes, drawn in the same pencil storyboard style. " + text)
    content.append({"type": "text", "text": text})
    body = {"model": model, "modalities": ["image", "text"], "image_config": {"aspect_ratio": aspect},
            "messages": [{"role": "user", "content": content}], "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                                 method="POST", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        return f"{shot['id']}: FAILED HTTP {e.code} {e.read()[:200]!r}", 0
    except (urllib.error.URLError, OSError) as e:
        return f"{shot['id']}: FAILED {e}", 0
    msg = (d.get("choices") or [{}])[0].get("message", {})
    imgs = msg.get("images") or []
    cost = (d.get("usage") or {}).get("cost") or 0
    if not imgs:
        return f"{shot['id']}: no image ({(msg.get('content') or '')[:150]})", cost
    raw = base64.b64decode(imgs[0]["image_url"]["url"].split(",", 1)[1])
    tmp = dest.with_suffix(".raw")
    tmp.write_bytes(raw)
    size = f"{W}:{H}" if aspect == "9:16" else "1920:1080"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf",
                    f"scale={size}:force_original_aspect_ratio=increase,crop={size}", "-q:v", "3", str(dest)], check=True)
    tmp.unlink()
    return f"{shot['id']}: made (${cost:.3f})", cost


def step_frames(ep, spec, shots, only=None):
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("frames: set OPENROUTER_API_KEY")
    model = os.environ.get("ANIMATIC_IMAGE_MODEL", "google/gemini-2.5-flash-image")
    folder = ANIM / f"ep{ep}" / "frames"
    folder.mkdir(parents=True, exist_ok=True)
    todo = [s for s in shots if s["mode"] != "CARD" and "frame" not in s and (only is None or s["id"] in only)
            and (only is not None or not (folder / f"{s['id']}.jpg").exists())]
    total = 0
    with ThreadPoolExecutor(5) as pool:
        for line, cost in pool.map(lambda s: generate_frame(spec, s, folder / f"{s['id']}.jpg", model, key, ep), todo):
            print("  " + line)
            total += cost
    print(f"frames: {len(todo)} requested, ${total:.2f}")


def step_sheets(ep, spec, only=None):
    """One pencil model sheet per character, used as the reference for every frame they appear in."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("sheets: set OPENROUTER_API_KEY")
    model = os.environ.get("ANIMATIC_IMAGE_MODEL", "google/gemini-2.5-flash-image")
    folder = ANIM / f"ep{ep}" / "sheets"
    folder.mkdir(parents=True, exist_ok=True)
    todo = [t for t in spec["characters"] if (only and t in only) or (not only and not sheet_path(ep, t).exists())]

    def one(tag):
        prompt = (f"Storyboard character model sheet in rough pencil and gray marker on white paper: "
                  f"{spec['characters'][tag]}. Show the same person twice side by side, a front view and a "
                  f"three-quarter view, head to waist, neutral expression, consistent proportions. No text, no labels.")
        return generate_frame(spec, {"id": tag}, sheet_path(ep, tag), model, key, None, "16:9", prompt)
    total = 0
    with ThreadPoolExecutor(4) as pool:
        for line, cost in pool.map(one, todo):
            print("  " + line)
            total += cost
    print(f"sheets: {len(todo)} requested, ${total:.2f}")


# ------------------------------------------------------------------ cut

def esc(text):
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\u2019").replace("%", "\\%")


# Reframing per shot size: image models tend to draw medium shots, so the cut zooms in the
# way an editor would reframe: (base zoom, vertical focus as a fraction of the frame height).
REFRAME = {"ECU": (1.7, 0.42), "CU": (1.55, 0.30), "MCU": (1.25, 0.33), "OTS": (1.1, 0.45)}


def move_expr(move, n, size=None):
    p = f"(on/{max(n - 1, 1)})"
    base, fy = REFRAME.get(size, (1.0, 0.5))
    rel = {"static": f"(1+0.02*{p})", "push": f"(1+0.10*{p})", "pull": f"(1.10-0.10*{p})",
           "pan_r": "1.10", "tilt_u": "1.10", "tilt_d": "1.10", "shake": "1.06"}.get(move or "static", "1")
    z = f"{base}*{rel}"
    clamp_x = lambda e: f"max(0,min(iw-iw/zoom,{e}))"
    clamp_y = lambda e: f"max(0,min(ih-ih/zoom,{e}))"
    cx, cy = clamp_x("iw/2-iw/zoom/2"), clamp_y(f"ih*{fy}-ih/zoom/2")
    if move == "pan_r":
        cx = f"(iw-iw/zoom)*{p}"
    elif move == "tilt_u":
        cy = f"(ih-ih/zoom)*(1-{p})"
    elif move == "tilt_d":
        cy = f"(ih-ih/zoom)*{p}"
    elif move == "shake":
        cx, cy = clamp_x(f"iw/2-iw/zoom/2+14*sin(on*1.7)"), clamp_y(f"ih*{fy}-ih/zoom/2+10*sin(on*2.3)")
    return z, cx, cy


def caption(item):
    who = {"vo": "", "break": "NENE, to camera: ", "sync": f"{item.get('who', '')}: ", "os": f"{item.get('who', '')} (O.S.): "}
    return who[item["type"]] + item["text"]


def render_shot(ep, shot, plan, work):
    """Picture only; the soundtrack is built once for the whole episode in mix_audio()."""
    sid, dur = shot["id"], plan["dur"]
    n = max(int(round(dur * FPS)), 1)
    seg = work / f"{sid}.mp4"
    if shot["mode"] == "CARD":
        vin = ["-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={dur}"]
        lines = [l for para in shot["card"].split("\n") for l in (textwrap.wrap(para, 24) or [""])]
        tf = work / f"{sid}-card.txt"
        tf.write_text("\n".join(lines), encoding="utf-8")
        size = 72 if len(shot["card"]) < 20 else 52
        vf = (f"drawtext=fontfile={FONT_BOLD}:textfile='{tf}':fontcolor=white:fontsize={size}:line_spacing=18:"
              f"x=(w-text_w)/2:y=(h-text_h)/2")
    else:
        z, x, y = move_expr(shot.get("move"), n, shot.get("size"))
        vin = ["-i", str(ANIM / f"ep{ep}" / "frames" / f"{shot.get('frame', sid)}.jpg")]
        vf = f"scale={W * 2}:{H * 2},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS}"
        # one look for every frame: grayscale paper, same contrast, a little grain
        vf += ",format=gray,eq=contrast=1.12:brightness=0.03,format=yuv420p,noise=alls=5:allf=t"
        if shot.get("title"):
            vf += (f",drawtext=fontfile={FONT_BOLD}:text='{esc(shot['title'])}':fontcolor=white:fontsize=46:"
                   f"x=(w-text_w)/2:y=h*0.16:box=1:boxcolor=black@0.7:boxborderw=20:enable='between(t,0.2,2.8)'")
        badge = {"NOW": "0x2b6cb0", "BREAK": "0xd69e2e"}.get(shot["mode"])
        label = f"{sid}  {shot.get('size', '')}  {shot['mode']}"
        vf += (f",drawtext=fontfile={FONT}:text='{esc(label)}':fontcolor=white:fontsize=34:x=36:y=40:"
               f"box=1:boxcolor=black@0.55:boxborderw=12")
        if badge:
            tag = "NOW - confessional" if shot["mode"] == "NOW" else "BREAK - to camera"
            vf += (f",drawtext=fontfile={FONT_BOLD}:text='{tag}':fontcolor=white:fontsize=34:x=36:y=104:"
                   f"box=1:boxcolor={badge}@0.9:boxborderw=12")
        vf += (f",drawtext=fontfile={FONT}:text='SCRATCH VO  STORYBOARD':fontcolor=white@0.6:fontsize=26:"
               f"x=w-text_w-36:y=46")
        for k, (item, start, end) in enumerate(plan["lines"]):
            tf = work / f"{sid}-{k}.txt"
            tf.write_text("\n".join(textwrap.wrap(caption(item), 30)), encoding="utf-8")
            font = FONT_ITALIC if item["type"] == "vo" else FONT
            vf += (f",drawtext=fontfile={font}:textfile='{tf}':fontcolor=white:fontsize=50:line_spacing=10:"
                   f"x=(w-text_w)/2:y=h-text_h-260:box=1:boxcolor=black@0.6:boxborderw=18:"
                   f"enable='between(t,{start:.2f},{end + 0.2:.2f})'")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + vin + ["-vf", vf, "-frames:v", str(n), "-an", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), str(seg)], check=True)
    return seg


def plan_shot(ep, shot):
    lines, sounds, t, last = [], [], LEAD, None
    sfx_dir = ANIM / f"ep{ep}" / "audio"
    for item in shot.get("audio", []):
        if item["type"] == "sfx":
            sounds.append((sfx_dir / f"sfx-{item['name']}.wav", 0.05, "sfx"))
    for item, path in line_files(ep, shot):
        secs = wav_seconds(path)
        sounds.append((path, t, item["type"]))
        lines.append((item, t, t + secs))
        last = item
        t += secs + GAP
    need = (t - GAP + tail_for(last)) if lines else 0
    return {"dur": round(max(shot.get("dur", 0), need, 0.8) + shot.get("hold", 0), 2), "lines": lines, "sounds": sounds}


def mix_audio(spec, shots, plans, starts, total, out):
    """One continuous soundtrack: room tone, every line and effect at its time, and score cues ducked under voices."""
    span = {s["id"]: (st, st + p["dur"]) for s, p, st in zip(shots, plans, starts)}
    ins, filt, voice, sfx, music = ["-f", "lavfi", "-t", f"{total:.3f}", "-i",
                                    "anoisesrc=color=pink:amplitude=0.5:sample_rate=48000"], [], [], [], []
    filt.append("[0:a]highpass=f=90,lowpass=f=2500,volume=0.006,aformat=channel_layouts=stereo[room]")
    idx = 1
    for s, p, st in zip(shots, plans, starts):
        for path, rel, kind in p["sounds"]:
            ins += ["-i", str(path)]
            chain = f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono"
            if kind == "os":
                chain += ",lowpass=f=900,volume=0.85"
            chain += f",adelay={int((st + rel) * 1000)},aformat=channel_layouts=stereo[s{idx}]"
            filt.append(chain)
            (sfx if kind == "sfx" else voice).append(f"[s{idx}]")
            idx += 1
    for cue in spec.get("music", []):
        a, b = span[cue["from"]][0], span[cue["to"]][1]
        length = max(b - a, 0.1)
        fin, fout = cue.get("fade_in", 0.3), cue.get("fade_out", 0.05)
        ins += ["-i", str(ANIM / cue["file"])]
        filt.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                    f"atrim=start={cue.get('offset', 0)}:duration={length:.3f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d={fin},afade=t=out:st={max(length - fout, 0):.3f}:d={fout},"
                    f"volume={cue.get('gain_db', -14)}dB,adelay={int(a * 1000)}|{int(a * 1000)}[m{idx}]")
        music.append(f"[m{idx}]")
        idx += 1

    def bus(labels, name):
        if not labels:
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={total:.3f}[{name}]")
        elif len(labels) == 1:
            filt.append(f"{labels[0]}anull[{name}]")
        else:
            filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest[{name}]")
    bus(voice, "voice"); bus(sfx, "fx"); bus(music, "music")
    filt.append("[voice]asplit=2[vmix][vkey]")
    filt.append("[music][vkey]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[mduck]")
    filt.append(f"[vmix][fx][mduck][room]amix=inputs=4:normalize=0:duration=longest,atrim=duration={total:.3f},"
                f"loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(filt), "-map", "[aout]",
                    "-ar", "48000", str(out)], check=True)


def step_cut(ep, spec, shots):
    work = ANIM / f"ep{ep}" / "build"
    work.mkdir(parents=True, exist_ok=True)
    missing = [s["id"] for s in shots if s["mode"] != "CARD"
               and not (ANIM / f"ep{ep}" / "frames" / f"{s.get('frame', s['id'])}.jpg").exists()]
    if missing:
        sys.exit(f"cut: missing frames for {', '.join(missing)}")
    plans = [plan_shot(ep, s) for s in shots]
    for b in spec["beats"]:  # a breath at the end of every beat
        last = b["shots"][-1]
        if last["mode"] != "CARD":
            plans[shots.index(last)]["dur"] = round(plans[shots.index(last)]["dur"] + BEAT_BREATH, 2)
    starts, t = [], 0.0
    for p in plans:
        starts.append(t)
        t += p["dur"]
    total = t
    with ThreadPoolExecutor(4) as pool:
        segs = list(pool.map(lambda sp: render_shot(ep, sp[0], sp[1], work), zip(shots, plans)))
    listing = work / "segments.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in segs))
    picture, sound = work / "picture.mp4", work / "sound.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy",
                    str(picture)], check=True)
    mix_audio(spec, shots, plans, starts, total, sound)
    out = ANIM / f"ep{ep}-animatic.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(sound), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)
    rows = []
    for s, p, st in zip(shots, plans, starts):
        said = " / ".join(caption(i) for i, _, _ in p["lines"]) or ("(card)" if s["mode"] == "CARD" else "")
        rows.append(f"| {s['id']} | {int(st // 60)}:{st % 60:05.2f} | {p['dur']:.2f} | {s.get('size', '')} | {s['mode']} | {said} |")
    beats = {b["n"]: (b["title"], sum(p["dur"] for s, p in zip(shots, plans) if s in b["shots"])) for b in spec["beats"]}
    cues = [f"| {c['file'].split('/')[-1]} | {c['from']} → {c['to']} | {c.get('why', '')} |" for c in spec.get("music", [])]
    head = [f"# Episode {ep} animatic: timing", "",
            f"Total **{int(total // 60)}:{total % 60:04.1f}**, {len(shots)} shots, average {total / len(shots):.1f} s per shot. "
            "Timed to the scratch VO; re-recording the VO re-times everything.", "",
            "| Beat | Title | Seconds |", "|---|---|---|"] + \
           [f"| {n} | {title} | {secs:.1f} |" for n, (title, secs) in beats.items()] + \
           (["", "| Score cue | Shots | Why |", "|---|---|---|"] + cues if cues else []) + \
           ["", "| Shot | Starts | Secs | Size | Mode | Lines |", "|---|---|---|---|---|---|"]
    (ANIM / f"ep{ep}-timing.md").write_text("\n".join(head + rows) + "\n", encoding="utf-8")
    print(f"cut: {out} ({total:.1f} s, {len(shots)} shots)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", type=int)
    ap.add_argument("--step", choices=["audio", "sheets", "frames", "cut", "all"], default="all")
    ap.add_argument("--redo", help="comma-separated shot ids to redraw (frames step)")
    args = ap.parse_args()
    spec, shots = load(args.episode)
    if args.step in ("audio", "all"):
        step_audio(args.episode, shots)
    if args.step == "sheets":
        step_sheets(args.episode, spec, set(args.redo.split(",")) if args.redo else None)
    if args.step in ("frames", "all"):
        step_frames(args.episode, spec, shots, set(args.redo.split(",")) if args.redo else None)
    if args.step in ("cut", "all"):
        step_cut(args.episode, spec, shots)


if __name__ == "__main__":
    main()
