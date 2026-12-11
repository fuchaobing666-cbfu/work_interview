#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Finish reveal + dist beat alignment (hook/tension already applied)."""
import os

COMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compositions")


def load(name):
    return open(os.path.join(COMP, name + ".html"), encoding="utf-8").read()


def save(name, s):
    open(os.path.join(COMP, name + ".html"), "w", encoding="utf-8").write(s)


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, f"expected {count}x {old!r}, found {n}"
    return s.replace(old, new)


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
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 2.3);')
    s = rep(s, '{ scale: 1, duration: 0.4, ease: "power4.out" }, 0);',
            '{ scale: 1, duration: 0.4, ease: "power4.out" }, 2.3);')
    s = rep(s, '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 0.4);',
            '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 2.7);')
    s = rep(s, '{ opacity: 1, duration: 0.1 }, 0.65);', '{ opacity: 1, duration: 0.1 }, 2.95);')
    s = rep(s, '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 0.8);',
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 2.9);')
    s = rep(s, '{ scale: 1, duration: 0.4, ease: "power4.out" }, 0.8);',
            '{ scale: 1, duration: 0.4, ease: "power4.out" }, 2.9);')
    s = rep(s, '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 1.2);',
            '{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }, 3.25);')
    s = rep(s, '{ opacity: 1, duration: 0.1 }, 1.45);', '{ opacity: 1, duration: 0.1 }, 3.5);')
    s = rep(s, '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 1.5);',
            '{ opacity: 1, duration: 0.4, ease: "power4.out" }, 3.35);')
    s = rep(s, '{ scale: 1, duration: 0.4, ease: "power4.out" }, 1.5);',
            '{ scale: 1, duration: 0.4, ease: "power4.out" }, 3.35);')
    s = rep(s, 'duration: 0.14, ease: "power3.out", stagger: 0.08 },\n      1.9,\n    );',
            'duration: 0.14, ease: "power3.out", stagger: 0.06 },\n      4.0,\n    );')
    save("reveal", s)
    print("reveal aligned")


def dist():
    s = load("dist")
    s = rep(s, 'data-start="0" data-duration="8"', 'data-start="0" data-duration="7.26"', count=3)
    s = rep(s, 'data-start="3.3" data-duration="4.7"', 'data-start="3.3" data-duration="3.96"')
    s = rep(s, 'data-start="4.5" data-duration="3.5"', 'data-start="4.5" data-duration="2.76"')
    s = rep(s, 'ease: "power3.in" }, 7.3);', 'ease: "power3.in" }, 6.7);', count=2)
    s = rep(s, 'ease: "power2.inOut" }, 7.3);', 'ease: "power2.inOut" }, 6.7);')
    save("dist", s)
    print("dist aligned")


reveal()
dist()
