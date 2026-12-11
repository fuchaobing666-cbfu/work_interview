#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Re-time the 9 scenes to the narration clock (voice is the clock).

Reads assets/voice/durations.json, computes scene duration = narration + lead + tail,
rewrites the data-start/data-duration waterfall in index.html, and writes
assets/voice/timeline.json for the audio mix step.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "index.html")

SCENES = ["hook", "tension", "reveal", "token", "embed", "attention", "dist", "loop", "claim"]
LEAD = 0.30   # narration starts this long after the scene cut
TAIL = 0.65   # scene lingers this long after narration ends
# Readability floors: hero line must be complete and held before the cut
# (reveal hero: starts 4.0s in, 14 spans x 0.06 stagger -> complete 4.92s, floor hold 2.85s)
MIN = {"reveal": 7.80}


def main():
    with open(os.path.join(HERE, "assets", "voice", "durations.json"), encoding="utf-8") as fp:
        durs = json.load(fp)

    html = open(INDEX, encoding="utf-8").read()
    timeline = {}
    t = 0.0
    for name in SCENES:
        narr = durs[name]
        dur = round(max(narr + LEAD + TAIL, MIN.get(name, 0)), 2)
        timeline[name] = {"start": round(t, 2), "duration": dur, "narr": narr, "narr_start": round(t + LEAD, 2)}
        # rewrite this scene's data-start / data-duration
        pat = re.compile(
            r'(id="%s"\s+data-composition-id="%s"\s+data-composition-src="compositions/%s\.html"\s+data-start=")[\d.]+("\s+data-duration=")[\d.]+(")' % (name, name, name)
        )
        new_html, n = pat.subn(lambda m: f"{m.group(1)}{t:.2f}{m.group(2)}{dur:.2f}{m.group(3)}", html)
        assert n == 1, f"scene {name}: {n} replacements"
        html = new_html
        t += dur

    total = round(t, 2)
    # root + ground duration
    html, n1 = re.subn(r'(id="root"\s+data-composition-id="main"\s+data-start="0"\s+data-duration=")[\d.]+(")', lambda m: f"{m.group(1)}{total}{m.group(2)}", html)
    html, n2 = re.subn(r'(id="ground" class="clip" data-start="0" data-duration=")[\d.]+(")', lambda m: f"{m.group(1)}{total}{m.group(2)}", html)
    assert n1 == 1 and n2 == 1, (n1, n2)

    open(INDEX, "w", encoding="utf-8").write(html)
    timeline["_total"] = total
    with open(os.path.join(HERE, "assets", "voice", "timeline.json"), "w", encoding="utf-8") as fp:
        json.dump(timeline, fp, ensure_ascii=False, indent=2)

    print(f"total: {total}s (was 54s)")
    for name in SCENES:
        s = timeline[name]
        print(f"  {name:10s} {s['start']:6.2f} -> {s['start']+s['duration']:6.2f}  (narr {s['narr']:.2f}s @ {s['narr_start']:.2f})")


if __name__ == "__main__":
    main()
