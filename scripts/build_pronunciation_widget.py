#!/usr/bin/env python3
"""
Generate macOS TTS pronunciation clips, compress them with 4-bit IMA ADPCM,
and render a self-contained inline HTML pronunciation widget.

Usage:
  python3 build_pronunciation_widget.py --config config.json --scratch-dir /path/to/scratch

Config JSON schema:
{
  "word": "Colab",
  "sampleRate": 14000,
  "clips": [
    {
      "key": "us",
      "label": "美音",
      "badge": "/ˈkoʊ.læb/",
      "ipa": "/ˈkoʊ.læb/",
      "desc": "美式主流读音 · 重音在第一音节（近似“寇-赖布”）",
      "accent": "us",
      "sayText": "Co-lab",
      "rate": null,
      "parts": [
        {"text": "Co", "stress": true},
        {"sep": "·"},
        {"text": "lab", "stress": false}
      ]
    }
  ]
}
"""

import argparse
import base64
import json
import os
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path

STEP_TABLE = [
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31,
    34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143,
    157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658,
    724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024,
    3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899,
    15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767
]
INDEX_TABLE = [-1, -1, -1, -1, 2, 4, 6, 8, -1, -1, -1, -1, 2, 4, 6, 8]


def encode_adpcm(samples):
    pred, idx = 0, 0
    out = bytearray()
    low = None
    for s in samples:
        step = STEP_TABLE[idx]
        diff = s - pred
        sign = 8 if diff < 0 else 0
        if sign:
            diff = -diff
        code = 0
        vpdiff = step >> 3
        if diff >= step:
            code |= 4
            diff -= step
            vpdiff += step
        step >>= 1
        if diff >= step:
            code |= 2
            diff -= step
            vpdiff += step
        step >>= 1
        if diff >= step:
            code |= 1
            vpdiff += step
        code |= sign
        pred = max(-32768, min(32767, pred - vpdiff if sign else pred + vpdiff))
        idx = max(0, min(88, idx + INDEX_TABLE[code]))
        if low is None:
            low = code & 0x0F
        else:
            out.append(low | ((code & 0x0F) << 4))
            low = None
    if low is not None:
        out.append(low)
    return bytes(out)


def list_macos_voices():
    proc = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, check=True)
    voices = []
    for line in proc.stdout.splitlines():
        m = re.match(r"^(.+?)\s+(en_US|en_GB)\s+#", line)
        if m:
            voices.append((m.group(1).strip(), m.group(2)))
    return voices


def pick_voice(voices, accent):
    target_locale = "en_GB" if accent == "uk" else "en_US"
    candidates = [name for name, loc in voices if loc == target_locale]
    if accent == "uk":
        preferred = ["Shelley", "Serena", "Kate", "Daniel", "Reed", "Flo", "Eddy"]
    else:
        preferred = ["Samantha", "Ava", "Allison", "Shelley", "Alex", "Reed", "Flo"]

    for pref in preferred:
        for name in candidates:
            if name == pref or name.startswith(pref + " "):
                return name
    if candidates:
        return candidates[0]
    return "Samantha"


def synth_and_encode(clip, voices, scratch_dir: Path, sample_rate: int):
    key = re.sub(r"[^a-zA-Z0-9_-]", "_", clip["key"])
    voice = clip.get("voice") or pick_voice(voices, clip.get("accent", "us"))
    say_text = clip["sayText"]
    rate = clip.get("rate")

    aiff_path = scratch_dir / f"{key}.aiff"
    wav_path = scratch_dir / f"{key}_{sample_rate}.wav"
    trim_wav_path = scratch_dir / f"trim_{key}.wav"

    cmd = ["say", "-v", voice, "-o", str(aiff_path)]
    if rate:
        cmd.extend(["-r", str(int(rate))])
    cmd.append(say_text)
    subprocess.run(cmd, check=True)

    subprocess.run(
        [
            "afconvert",
            "-f", "WAVE",
            "-d", f"LEI16@{sample_rate}",
            "-c", "1",
            str(aiff_path),
            str(wav_path),
        ],
        check=True,
    )

    with wave.open(str(wav_path), "rb") as w:
        n = w.getnframes()
        sr = w.getframerate()
        samples = struct.unpack(f"<{n}h", w.readframes(n))

    non_silent = [i for i, s in enumerate(samples) if abs(s) > 180]
    if non_silent:
        s0 = max(0, non_silent[0] - int(0.04 * sr))
        s1 = min(len(samples), non_silent[-1] + int(0.08 * sr))
        trimmed = samples[s0:s1]
    else:
        trimmed = samples

    with wave.open(str(trim_wav_path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sr)
        out.writeframes(struct.pack(f"<{len(trimmed)}h", *trimmed))

    adpcm = encode_adpcm(trimmed)
    b64 = base64.b64encode(adpcm).decode("ascii")
    return {
        "key": clip["key"],
        "label": clip["label"],
        "badge": clip.get("badge", ""),
        "ipa": clip.get("ipa", ""),
        "desc": clip.get("desc", ""),
        "parts": clip.get("parts"),
        "b64": b64,
        "_meta": {
            "voice": voice,
            "duration": round(len(trimmed) / sr, 2),
            "b64_len": len(b64),
            "wav_path": str(trim_wav_path),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Build interactive English pronunciation HTML widget.")
    parser.add_argument("--config", required=True, help="Path to JSON config file (or '-' for stdin)")
    parser.add_argument("--scratch-dir", required=True, help="Directory for intermediate audio and rendered HTML")
    parser.add_argument("--output-html", default="", help="Optional path for rendered HTML (defaults to <scratch-dir>/rendered_widget.html)")
    args = parser.parse_args()

    if args.config == "-":
        cfg = json.load(sys.stdin)
    else:
        with open(args.config, "r", encoding="utf-8") as f:
            cfg = json.load(f)

    scratch_dir = Path(args.scratch_dir)
    scratch_dir.mkdir(parents=True, exist_ok=True)
    sample_rate = int(cfg.get("sampleRate", 14000))

    voices = list_macos_voices()
    rendered_clips = []
    report = []

    for clip in cfg["clips"]:
        item = synth_and_encode(clip, voices, scratch_dir, sample_rate)
        meta = item.pop("_meta")
        rendered_clips.append(item)
        report.append({"key": item["key"], **meta})

    payload = {
        "word": cfg["word"],
        "sampleRate": sample_rate,
        "clips": rendered_clips,
    }

    template_path = Path(__file__).resolve().parent.parent / "resources" / "widget_template.html"
    template_html = template_path.read_text(encoding="utf-8")
    payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    final_html = template_html.replace("__PAYLOAD_JSON__", payload_json.replace("<", "\\u003c"))

    out_html = Path(args.output_html) if args.output_html else (scratch_dir / "rendered_widget.html")
    out_html.write_text(final_html, encoding="utf-8")

    summary = {
        "word": cfg["word"],
        "sampleRate": sample_rate,
        "outputHtml": str(out_html),
        "htmlBytes": len(final_html.encode("utf-8")),
        "clips": report,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
