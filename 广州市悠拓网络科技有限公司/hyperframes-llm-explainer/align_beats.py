#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Align scene-internal beats to narration anchors and sync clip durations
to the new scene lengths written by retime.py."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, "compositions")

NEW = {"hook": 5.81, "tension": 5.36, "reveal": 6.02, "token": 6.48,
       "embed": 5.93, "attention": 8.88, "dist": 7.26, "loop": 6.18, "claim": 5.22}
OLD = {"hook": 4, "tension": 4, "reveal": 5.5, "token": 6,
       "embed": 6, "attention": 9, "dist": 8, "loop": 6, "claim": 5.5}


def load(name):
    return open(os.path.join(COMP, name + ".html"), encoding="utf-8").read()


def save(name, s):
    open(os.path.join(COMP, name + ".html"), "w", encoding="utf-8").write(s)


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, f"expected {count}x {old!r}, found {n}"
    return s.replace(old, new)


def extend_full_length_clips(name):
    """Clips that ended exactly at the old scene end now end at the new one."""
    s = load(name)
    old_dur, new_dur = OLD[name], NEW[name]
    out, last, count = [], 0, 0
    for m in re.finditer(r'data-start="([\d.]+)"\s+data-duration="([\d.]+)"', s):
        st, du = float(m.group(1)), float(m.group(2))
        if abs(st + du - old_dur) < 0.02:
            out.append(s[last:m.start()])
            out.append(f'data-start="{m.group(1)}" data-duration="{round(new_dur - st, 2)}"')
            last = m.end()
            count += 1
    out.append(s[last:])
    save(name, "".join(out))
    print(f"{name}: extended {count} full-length clips to {new_dur}s")


def hook():
    s = load("hook")
    s = rep(s, 'id="station" class="clip station" data-start="0" data-duration="4"',
            'id="station" class="clip station" data-start="0" data-duration="5.81"')
    s = rep(s, 'id="board" class="clip plate" data-start="0" data-duration="4"',
            'id="board" class="clip plate" data-start="0" data-duration="5.81"')
    s = rep(s, 'id="w1" class="clip" data-start="2.2" data-duration="1.8"',
            'id="w1" class="clip" data-start="3.55" data-duration="2.26"')
    s = rep(s, 'id="w2" class="clip" data-start="2.5" data-duration="1.5"',
            'id="w2" class="clip" data-start="3.85" data-duration="1.96"')
    s = rep(s, '{ scale: 1.4, duration: 0.8, ease: "power2.inOut" }, 0)',
            '{ scale: 1.4, duration: 1.0, ease: "power2.inOut" }, 0)')
    # cursor blink positions: three pairs (0.05 then 1) - shift each pair +0.2
    s = rep(s, 'opacity: 0.05, duration: 0.1 }, 1.0);', 'opacity: 0.05, duration: 0.1 }, 1.2);')
    s = rep(s, 'opacity: 1, duration: 0.1 }, 1.1);', 'opacity: 1, duration: 0.1 }, 1.3);')
    s = rep(s, 'opacity: 0.05, duration: 0.1 }, 1.4);', 'opacity: 0.05, duration: 0.1 }, 1.6);')
    s = rep(s, 'opacity: 1, duration: 0.1 }, 1.5);', 'opacity: 1, duration: 0.1 }, 1.7);')
    s = rep(s, 'opacity: 0.05, duration: 0.1 }, 1.8);', 'opacity: 0.05, duration: 0.1 }, 2.0);')
    s = rep(s, 'opacity: 1, duration: 0.1 }, 1.9);', 'opacity: 1, duration: 0.1 }, 2.1);')
    s = rep(s, '{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power3.out" },\n      2.2,\n    );',
            '{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power3.out" },\n      3.55,\n    );')
    s = rep(s, '{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power3.out" },\n      2.5,\n    );',
            '{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power3.out" },\n      3.85,\n    );')
    s = rep(s, 'tl.to("#board", { opacity: 0, duration: 0.2, ease: "power2.in" }, 3.8);',
            'tl.to("#board", { opacity: 0, duration: 0.2, ease: "power2.in" }, 5.35);')
    save("hook", s)
    print("hook: answer chars land on 回答 (3.55/3.85), board fades at 5.35")


def tension():
    s = load("tension")
    s = rep(s, 'id="station" class="clip station" data-start="0" data-duration="4"',
            'id="station" class="clip station" data-start="0" data-duration="5.36"')
    s = rep(s, 'id="question" class="clip" data-start="0" data-duration="4"',
            'id="question" class="clip" data-start="0" data-duration="5.36"')
    s = rep(s, 'id="hypA" class="clip plate hyp" data-start="1.0" data-duration="3.0"',
            'id="hypA" class="clip plate hyp" data-start="1.4" data-duration="3.96"')
    s = rep(s, 'id="hypB" class="clip plate hyp" data-start="1.3" data-duration="2.7"',
            'id="hypB" class="clip plate hyp" data-start="2.2" data-duration="3.16"')
    s = rep(s, 'id="strikeA" class="clip strike" data-start="2.2" data-duration="1.8"',
            'id="strikeA" class="clip strike" data-start="2.4" data-duration="2.96"')
    s = rep(s, 'id="strikeB" class="clip strike" data-start="2.8" data-duration="1.2"',
            'id="strikeB" class="clip strike" data-start="3.4" data-duration="1.96"')
    s = rep(s, 'id="xA" class="clip xmark" data-start="2.6" data-duration="1.4"',
            'id="xA" class="clip xmark" data-start="2.7" data-duration="2.66"')
    s = rep(s, 'id="xB" class="clip xmark" data-start="3.2" data-duration="0.8"',
            'id="xB" class="clip xmark" data-start="3.7" data-duration="1.66"')
    s = rep(s, 'ease: "power4.out" }, 1.0);', 'ease: "power4.out" }, 1.4);', count=2)
    s = rep(s, 'ease: "power4.out" }, 1.3);', 'ease: "power4.out" }, 2.2);', count=2)
    s = rep(s, 'ease: "power2.inOut" },\n      2.2,\n    );', 'ease: "power2.inOut" },\n      2.4,\n    );')
    s = rep(s, 'ease: "power2.inOut" },\n      2.8,\n    );', 'ease: "power2.inOut" },\n      3.4,\n    );')
    s = rep(s, 'tl.fromTo("#xA", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power3.out" }, 2.6);',
            'tl.fromTo("#xA", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power3.out" }, 2.7);')
    s = rep(s, 'tl.fromTo("#xB", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power3.out" }, 3.2);',
            'tl.fromTo("#xB", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power3.out" }, 3.7);')
    save("tension", s)
    print("tension: hypotheses land on 是理解/还是 (1.4/2.2), strikes 2.4/3.4")


def reveal():
    s = load("reveal")
    s = rep(s, 'id="station" class="clip station" data-start="0" data-duration="4.5"',
            'id="station" class="clip station" data-start="0" data-duration="6.02"')
    s = rep(s, 'id="box1" class="clip plate dbox" data-start="0" data-duration="4.5"',
            'id="box1" class="clip plate dbox" data-start="2.3" data-duration="3.72"')
    s = rep(s, 'id="arr1" class="clip arrow" data-start="0.4" data-duration="4.1"',
            'id="arr1" class="clip arrow" data-start="2.7" data-duration="3.32"')
    s = rep(s, 'id="box2" class="clip plate dbox" data-start="0.8" data-duration="3.7"',
            'id="box2" class="clip plate dbox" data-start="2.9" data-duration="3.12"')
    s = rep(s, 'id="arr2" class="clip arrow" data-start="1.2" data-duration="3.3"',
            'id="arr2" class="clip arrow" data-start="3.25" data-duration="2.77"')
    s = rep(s, 'id="box3" class="clip plate dbox" data-start="1.5" data-duration="3.0"',
            'id="box3" class="clip plate dbox" data-start="3.35" data-duration="2.67"')
    s = rep(s, 'id="hero" class="clip" data-start="1.9" data-duration="3.6"',
            'id="hero" class="clip" data-start="4.0" data-duration="2.02"')
    s = rep(s, '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 0);',
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 2.3);', count=2)
    s = rep(s, '{ scale: 1, duration: 0.4, ease: "power4.out" }, 0);',
            '{ scale: 1, duration: 0.4, ease: "power4.out" }, 2.3);')
    s = rep(s, '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 0.4);',
            '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 2.7);')
    s = rep(s, '{ opacity: 1, duration: 0.1 }, 0.65);', '{ opacity: 1, duration: 0.1 }, 2.95);')
    s = rep(s, '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 0.8);',
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 2.9);', count=2)
    s = rep(s, '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 1.2);',
            '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 3.25);')
    s = rep(s, '{ opacity: 1, duration: 0.1 }, 1.45);', '{ opacity: 1, duration: 0.1 }, 3.5);')
    s = rep(s, '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 1.5);',
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 3.35);', count=2)
    s = rep(s, 'duration: 0.14, ease: "power3.out", stagger: 0.08 },\n      1.9,\n    );',
            'duration: 0.14, ease: "power3.out", stagger: 0.06 },\n      4.0,\n    );')
    save("reveal", s)
    print("reveal: 上文 box on 吃进上文 (2.3), 下一个词 box on 猜出下一个词 (3.35), hero at 4.0")


def dist():
    s = load("dist")
    s = rep(s, 'data-start="0" data-duration="8"', 'data-start="0" data-duration="7.26"', count=3)
    s = rep(s, 'data-start="3.3" data-duration="4.7"', 'data-start="3.3" data-duration="3.96"')
    s = rep(s, 'data-start="4.5" data-duration="3.5"', 'data-start="4.5" data-duration="2.76"')
    s = rep(s, 'ease: "power3.in" }, 7.3);', 'ease: "power3.in" }, 6.7);', count=2)
    s = rep(s, 'ease: "power2.inOut" }, 7.3);', 'ease: "power2.inOut" }, 6.7);')
    save("dist", s)
    print("dist: exit tweens 7.3 -> 6.7 so nothing is clipped at the 7.26 cut")


for name in ["token", "embed", "attention", "loop", "claim"]:
    extend_full_length_clips(name)
hook()
tension()
reveal()
dist()
print("done")
