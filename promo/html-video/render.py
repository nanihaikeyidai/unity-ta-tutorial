"""Render a UTF-8 HTML lesson and a front-facing cartoon into a narrated MP4."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

from bs4 import BeautifulSoup, NavigableString
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from presenter import Presenter

HERE = Path(__file__).resolve().parent
STOCK = HERE / "presenter.png"
FPS, RATE = 30, 24000
W, H = 1280, 720


def sections(path):
    doc = BeautifulSoup(path.read_text(encoding="utf-8-sig"), "html.parser")
    title = (doc.title or doc.find("h1"))
    title = title.get_text(" ", strip=True) if title else path.stem
    authored = doc.select("[data-speech]")
    if authored:
        for tag in authored:
            text = tag["data-speech"].strip()
            heading = tag.find_previous(["h1", "h2", "h3", "h4"])
            if text:
                yield title, heading.get_text(" ", strip=True) if heading else title, text
        return
    for tag in doc.select("script, style, template, nav, aside, footer, button, noscript, head, [hidden], [aria-hidden=true]"):
        tag.decompose()
    root = doc.find("main") or doc.body or doc
    heading = title
    parts = []
    for node in root.descendants:
        if getattr(node, "name", None) in ("h1", "h2", "h3", "h4", "h5", "h6"):
            if parts:
                yield title, heading, " ".join(parts)
                parts.clear()
            heading = node.get_text(" ", strip=True)
        elif type(node) is NavigableString and not node.find_parent(re.compile("^h[1-6]$")):
            value = " ".join(str(node).split())
            if value:
                parts.append(value)
    if parts:
        yield title, heading, " ".join(parts)


def lines(text, font, width):
    result, line = [], ""
    for word in re.findall(r"[A-Za-z0-9_]+|[^A-Za-z0-9_]", text):
        for token in ([word] if font.getlength(word) <= width else list(word)):
            if line and font.getlength(line+token) > width:
                result.append(line.rstrip())
                line = ""
            line = (line + token) if line else token.lstrip()
    if line:
        result.append(line.rstrip())
    return result


def pages(path, font):
    for title, heading, text in sections(path):
        pending = ""
        for sentence in re.findall(r"[^。！？!?；;]+[。！？!?；;]*|[。！？!?；;]+", text):
            if pending and len(lines(pending+sentence, font, 780)) > 4:
                yield title, heading, pending
                pending = ""
            wrapped = lines(sentence, font, 780)
            while len(wrapped) > 4:
                cut = sum(len(s) for s in wrapped[:4])
                yield title, heading, sentence[:cut].strip()
                sentence = sentence[cut:].lstrip()
                wrapped = lines(sentence, font, 780)
            pending += sentence
        if pending.strip():
            yield title, heading, pending.strip()


def card(title, heading, text, index, total, fontpath, body):
    canvas = Image.new("RGB", (W, H), "#F6F3EA")
    draw = ImageDraw.Draw(canvas)
    def label(pos, value, size, color):
        font = ImageFont.truetype(fontpath, size)
        draw.text(pos, value, font=font, fill=color)
    name = lines(title, ImageFont.truetype(fontpath, 22), 1000)[0]
    label((68, 42), name, 22, "#356A60")
    label((1125, 42), f"{index:02} / {total:02}", 21, "#356A60")
    draw.line((68, 93, 1212, 93), fill="#BABFB3", width=2)
    size = 56
    while size > 26 and len(lines(heading, ImageFont.truetype(fontpath, size), 800)) > 2:
        size -= 2
    headers = lines(heading, ImageFont.truetype(fontpath, size), 800)
    for i, line in enumerate(headers[:2]):
        label((68, 146+i*(size+10)), line if i == 0 or len(headers)<=2 else line[:-1]+"…", size, "#18342D")
    draw.rounded_rectangle((68, 326, 75, 567), radius=3, fill="#D36A41")
    for i, line in enumerate(lines(text, body, 780)):
        draw.text((101, 331+i*56), line, font=body, fill="#293C35")
    draw.line((68, 647, 1212, 647), fill="#CCCFC3", width=2)
    return canvas


def narrate(deck, work, voice):
    jobs = [{"text": p[2], "path": str(work/f"{i}.wav")} for i,p in enumerate(deck)]
    manifest = work/"pages.json"
    manifest.write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(HERE/"speak.ps1"), str(manifest), voice], check=True)
    chunks, starts = [], []
    cursor = 0
    for job in jobs:
        with wave.open(job["path"], "rb") as stream:
            if (stream.getframerate(), stream.getnchannels(), stream.getsampwidth()) != (RATE, 1, 2):
                raise ValueError("Unexpected synthesizer audio format")
            audio = np.frombuffer(stream.readframes(stream.getnframes()), dtype="<i2")
        starts.append(cursor)
        chunks.extend((audio, np.zeros(RATE//4, dtype="<i2")))
        cursor += len(audio)+RATE//4
    samples = np.concatenate(chunks)
    step = RATE//FPS
    samples = np.pad(samples, (0, (-len(samples)) % step))
    with wave.open(str(work/"voice.wav"), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", ""))
        out.writeframes(samples.tobytes())
    rms = np.sqrt(np.mean((samples.reshape(-1, step).astype(float)/32768)**2, axis=1))
    loud = np.clip((rms-0.005)/max(0.035, np.percentile(rms, 90)), 0, 1)
    return np.asarray(starts), loud


def render(args):
    body = ImageFont.truetype(str(args.font), 34)
    deck = list(pages(args.html, body))
    if not deck:
        raise ValueError("HTML contains no narration or readable body text")
    stock = args.avatar.resolve() == STOCK.resolve()
    mouth = args.mouth or ((0.562, 0.249, 0.048) if stock else (0.50, 0.30, 0.065))
    if not all(0 < v < 1 for v in mouth):
        raise ValueError("--mouth values must be fractions between zero and one")
    rig = Presenter(args.avatar, mouth, stock)
    dest = args.output.resolve()
    if dest.suffix.lower() != ".mp4" or dest in (args.html.resolve(), args.avatar.resolve()):
        raise ValueError("Supply a separate .mp4 output path")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as directory:
        work = Path(directory)
        starts, loud = narrate(deck, work, args.voice)
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "rawvideo",
                   "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                   "-i", str(work/"voice.wav"), "-c:v", "libx264", "-preset", "veryfast",
                   "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags",
                   "+faststart", str(work/"result.mp4")]
        page = -1
        jaw = emphasis = 0.
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            try:
                for frame, level in enumerate(loud):
                    t = frame/FPS
                    idx = starts.searchsorted(frame*(RATE//FPS), side="right")-1
                    if idx != page:
                        page = idx
                        backdrop = card(*deck[page], page+1, len(deck), str(args.font), body)
                    jaw += (level-jaw)*(0.65 if level > jaw else 0.39)
                    # Slow attack/release and overlapping phrases carry gestures across cuts.
                    beat = (0.5+0.5*math.sin(1.62*t + 0.55*math.sin(0.74*t)))**2
                    emphasis += (beat*min(1, 3*level)-emphasis)*0.083
                    actor = rig.frame(t, jaw, emphasis)
                    image = backdrop.copy()
                    image.paste(actor, (W-58-actor.width, 649-actor.height+rig.pad), actor)
                    ImageDraw.Draw(image).line((68,647,68+1144*(frame+1)/len(loud),647),
                                               fill="#348374", width=3)
                    encoder.stdin.write(image.tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("FFmpeg failed to encode the video")
        os.replace(work/"result.mp4", dest)
    print(f"{dest} | {len(deck)} pages | {len(loud)/FPS:.2f} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("avatar", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mouth", nargs=3, type=float, metavar=("X", "Y", "WIDTH"))
    parser.add_argument("--voice", default="Microsoft Huihui Desktop")
    parser.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/msyh.ttc"))
    render(parser.parse_args())

