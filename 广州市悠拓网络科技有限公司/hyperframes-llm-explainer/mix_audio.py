#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Mix narration + SFX into the rendered video.

- narration (assets/voice/*.wav, 24k mono) placed at each scene's narr_start
- SFX (media-use bundle) placed so each peak lands one frame (1/30s) after its
  on-screen cause; only visible actions get sound
- loudnorm to -16 LUFS / -1.5 dBTP, then mux with -c:v copy
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = r"C:\Users\EDY\.workbuddy\skills\media-use\audio\assets\sfx"
TMP = os.path.join(HERE, ".workbuddy", "tmp")
SR = 48000
FPS = 30

# sfx gain relative to narration
GAIN = {"key-press": 0.30, "pop": 0.30, "click-soft": 0.28, "click": 0.30,
        "whoosh": 0.38, "whoosh-short": 0.38, "whoosh-cinematic": 0.30,
        "impact-bass-2": 0.42}


def ffmpeg_decode(src, dst):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                    "-ac", "1", "-ar", str(SR), dst], check=True)


def load_sfx(name):
    wav = os.path.join(TMP, f"sfx-{name}.wav")
    if not os.path.exists(wav):
        ffmpeg_decode(os.path.join(SFX_DIR, name + ".mp3"), wav)
    a, sr = sf.read(wav, dtype="float32")
    assert sr == SR
    return a


def peak_offset(a):
    """Index of the absolute peak (where the hit lands)."""
    return int(np.argmax(np.abs(a)))


def main():
    os.makedirs(TMP, exist_ok=True)
    with open(os.path.join(HERE, "assets", "voice", "timeline.json"), encoding="utf-8") as fp:
        tl = json.load(fp)
    total = tl["_total"]

    mix = np.zeros(int(total * SR) + SR, dtype=np.float32)

    def place(a, t, gain):
        i = int(round(t * SR))
        end = min(len(mix), i + len(a))
        if end > i:
            mix[i:end] += a[: end - i] * gain

    def place_peak(name, target_t, gain=None):
        """Place so the file's peak lands one frame after target_t."""
        a = load_sfx(name)
        g = gain if gain is not None else GAIN.get(name, 0.32)
        place(a, target_t + 1.0 / FPS - peak_offset(a) / SR, g)

    # ---- narration (always re-decode: narration text changes between runs) ----
    for name in ["hook", "tension", "reveal", "token", "embed", "attention", "dist", "loop", "claim"]:
        wav48 = os.path.join(TMP, f"narr-{name}.wav")
        ffmpeg_decode(os.path.join(HERE, "assets", "voice", f"{name}.wav"), wav48)
        a, sr = sf.read(wav48, dtype="float32")
        assert sr == SR
        place(a, tl[name]["narr_start"], 1.0)

    # ---- SFX on visible actions (timeline-relative so they follow re-timing) ----
    scene_order = ["hook", "tension", "reveal", "token", "embed",
                   "attention", "dist", "loop", "claim"]
    # scene cuts: whoosh at the start of every non-first scene (peak at the cut)
    whoosh_takes = ["whoosh", "whoosh-short", "whoosh-cinematic", "whoosh",
                    "whoosh-short", "whoosh", "whoosh-short", "whoosh"]
    for i, name in enumerate(scene_order[1:]):
        place_peak(whoosh_takes[i], tl[name]["start"])
    # hook: 北/京 arrive letter by letter (internal offsets within hook scene)
    place_peak("key-press", tl["hook"]["start"] + 3.55)
    place_peak("key-press", tl["hook"]["start"] + 3.85)
    # token: 5 chips land (internal offset 2.2 + i*0.12)
    for i in range(5):
        place_peak("key-press", tl["token"]["start"] + 2.2 + i * 0.12)
    # embed: 5 points land (internal offset 1.4 + i*0.12) - alternate pop / click-soft
    for i in range(5):
        place_peak("pop" if i % 2 == 0 else "click-soft", tl["embed"]["start"] + 1.4 + i * 0.12)
    # dist: the one riser-into-impact, peak on 北 bar highlight (internal offset 3.90)
    place_peak("impact-bass-2", tl["dist"]["start"] + 3.90)
    # loop: 再猜一次 (internal offset 2.20)
    place_peak("click-soft", tl["loop"]["start"] + 2.20)

    # gentle head/tail fades
    f = int(0.05 * SR)
    mix[:f] *= np.linspace(0, 1, f)
    f = int(0.4 * SR)
    mix[-f:] *= np.linspace(1, 0, f)

    raw = os.path.join(TMP, "mix_raw.wav")
    sf.write(raw, np.stack([mix, mix], axis=1), SR)
    print("raw mix written:", raw, f"{total:.2f}s")

    # ---- loudnorm 2-pass -> -16 LUFS, TP -1.5 ----
    def loudnorm(inp, outp, measured=None):
        cmd = ["ffmpeg", "-y", "-v", "info", "-i", inp, "-af"]
        if measured:
            cmd.append(f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={measured['input_i']}:"
                       f"measured_TP={measured['input_tp']}:measured_LRA={measured['input_lra']}:"
                       f"measured_thresh={measured['input_thresh']}:offset={measured['target_offset']}:"
                       "linear=true:print_format=json")
        else:
            cmd.append("loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json")
        cmd += ["-ar", str(SR), outp]
        p = subprocess.run(cmd, capture_output=True, text=True)
        return p.stderr

    err = loudnorm(raw, os.path.join(TMP, "mix_pass1.wav"))
    j = err[err.rfind("{"):err.rfind("}") + 1]
    measured = json.loads(j)
    err2 = loudnorm(raw, os.path.join(TMP, "mix_final.wav"), measured)
    print("loudness:", {k: measured[k] for k in ("input_i", "input_tp", "input_lra")})

    # ---- mux ----
    videos = [v for v in glob.glob(os.path.join(HERE, "renders", "*.mp4"))
              if "with-audio" not in os.path.basename(v)]
    videos.sort(key=os.path.getmtime)
    video = videos[-1]
    out = os.path.join(HERE, "renders", "hyperframes-llm-explainer_with-audio.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", os.path.join(TMP, "mix_final.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print("FINAL:", out)


if __name__ == "__main__":
    main()
