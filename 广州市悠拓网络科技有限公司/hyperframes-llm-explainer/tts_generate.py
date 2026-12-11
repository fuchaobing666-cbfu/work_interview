#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Generate Chinese narration with Kokoro v1.1-zh, relaxed-podcast style.

Anti-"robot read" treatment:
- split each line into short sentences on punctuation
- per-sentence speed micro-variation (questions slower, transitions quicker)
- inter-sentence breath pauses + short fades to kill the flat monotone feel

Usage:
  python tts_generate.py --sample            # audition voices
  python tts_generate.py --voice zf_001      # generate all lines from narration.json
"""
import argparse
import json
import os
import re

import numpy as np
import soundfile as sf
from misaki import zh
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(os.environ["USERPROFILE"], ".cache", "hyperframes", "tts", "models")
VOICES_DIR = os.path.join(os.environ["USERPROFILE"], ".cache", "hyperframes", "tts", "voices")
MODEL = os.path.join(MODEL_DIR, "kokoro-v1.1-zh.int8.onnx")
VOICES = os.path.join(VOICES_DIR, "voices-v1.1-zh.bin")
VOCAB = os.path.join(MODEL_DIR, "config.json")
OUT_DIR = os.path.join(HERE, "assets", "voice")
SAMPLE_TEXT = "大模型并不思考，它只是在猜，下一个词最可能是什么。"
SR = 24000


def load_engine():
    g2p = zh.ZHG2P(version="1.1")
    kokoro = Kokoro(MODEL, VOICES, vocab_config=VOCAB)
    return g2p, kokoro


def synth(g2p, kokoro, text, voice, speed):
    phonemes, _ = g2p(text)
    samples, sr = kokoro.create(phonemes, voice=voice, speed=speed, is_phonemes=True)
    return np.asarray(samples, dtype=np.float32), sr


def split_sentences(text):
    # keep the trailing punctuation attached to each clause
    parts = re.findall(r"[^。！？，]*[。！？，]?", text)
    return [p for p in parts if p.strip()]


def sentence_speed(sent):
    if sent.endswith("？"):
        return 0.95          # questions: a touch slower, friendlier
    if sent.endswith("！"):
        return 0.98
    if sent.endswith("，"):
        return 1.06          # mid-clause: brisk transition
    if re.search(r"(说白了|其实|你看|咱们|那|所以)", sent):
        return 1.0
    return 1.02              # plain statement


def pause_after(sent):
    if sent.endswith(("。", "！", "？")):
        return 0.13          # breath at sentence end
    if sent.endswith("，"):
        return 0.05
    return 0.04


def synth_line(g2p, kokoro, text, voice):
    out = []
    for s in split_sentences(text):
        a, _ = synth(g2p, kokoro, s, voice, sentence_speed(s))
        n = len(a)
        fade = int(0.015 * SR)
        if n > 2 * fade:
            a[:fade] *= np.linspace(0, 1, fade)
            a[-fade:] *= np.linspace(1, 0, fade)
        out.append(a)
        out.append(np.zeros(int(pause_after(s) * SR), dtype=np.float32))
    return np.concatenate(out) if out else np.zeros(0, dtype=np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="zf_001")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--list-voices", action="store_true")
    args = ap.parse_args()

    g2p, kokoro = load_engine()

    if args.list_voices:
        for v in sorted(kokoro.voices):
            print(v)
        return

    if args.sample:
        os.makedirs(os.path.join(OUT_DIR, "samples"), exist_ok=True)
        for v in [x for x in sorted(kokoro.voices) if x.startswith("zf_")][:6]:
            a = synth_line(g2p, kokoro, SAMPLE_TEXT, v)
            sf.write(os.path.join(OUT_DIR, "samples", f"sample-{v}.wav"), a, SR)
            print(f"{v}: {len(a)/SR:.2f}s")
        return

    with open(os.path.join(HERE, "narration.json"), encoding="utf-8") as fp:
        script = json.load(fp)
    voice = args.voice or script.get("voice", "zf_001")

    os.makedirs(OUT_DIR, exist_ok=True)
    report, total = {}, 0.0
    for line in script["lines"]:
        a = synth_line(g2p, kokoro, line["text"], voice)
        sf.write(os.path.join(OUT_DIR, f"{line['id']}.wav"), a, SR)
        d = len(a) / SR
        total += d
        report[line["id"]] = round(d, 3)
        print(f"{line['id']:10s} {d:6.2f}s  {line['text']}")
    print(f"TOTAL speech: {total:.2f}s  voice={voice}")
    with open(os.path.join(OUT_DIR, "durations.json"), "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
