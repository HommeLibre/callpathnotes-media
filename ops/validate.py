#!/usr/bin/env python3
"""Checks a video script before it is rendered, so a bad file fails in seconds
and not after a five-minute render.

  validate.py scripts/007-example.json [more.json ...]

Standard library only.
"""
import json
import re
import sys
from pathlib import Path

ID = re.compile(r"^\d{3}-[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_WORDS = 240         # about 100 seconds of voice-over (series format)
MIN_SCENES, MAX_SCENES = 5, 16


def check(path):
    errors = []
    try:
        s = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"unreadable: {e}"]
    if not ID.match(str(s.get("id", ""))):
        errors.append("id must look like 007-short-name")
    elif Path(path).stem != s["id"]:
        errors.append(f"file name must be {s['id']}.json")
    if not str(s.get("title", "")).strip():
        errors.append("title is missing")
    scenes = s.get("scenes")
    if not isinstance(scenes, list) or not MIN_SCENES <= len(scenes) <= MAX_SCENES:
        errors.append(f"scenes: {MIN_SCENES} to {MAX_SCENES} expected")
        scenes = []
    words = 0
    for i, sc in enumerate(scenes):
        say = str(sc.get("say", "")).strip() if isinstance(sc, dict) else ""
        if not say:
            errors.append(f"scene {i}: say is missing")
            continue
        words += len(say.split())
        show = sc.get("show") or {}
        nodes = show.get("nodes") or []
        kinds = [k for k in ("nodes", "big", "list", "bars", "before", "arch") if show.get(k)]
        if len(kinds) != 1 and not s.get("template"):  # a custom template draws its own scenes
            errors.append(f"scene {i}: show needs exactly one of nodes, big, list, bars, before+after, arch")
        if show.get("before") and not show.get("after"):
            errors.append(f"scene {i}: before needs after")
        for item in show.get("list") or []:
            if len(str(item)) > 60:
                errors.append(f"scene {i}: list item longer than 60 characters")
        if len(show.get("list") or []) > 5:
            errors.append(f"scene {i}: at most 5 list items fit")
        bars = show.get("bars") or []
        if bars and (len(bars) > 7 or not all(isinstance(b, list) and len(b) == 2 and isinstance(b[1], (int, float)) for b in bars)):
            errors.append(f"scene {i}: bars must be up to 7 [label, number] pairs")
        for side in ("before", "after"):
            c = show.get(side)
            if c and (len(c.get("lines", [])) > 5 or any(len(str(l)) > 48 for l in c.get("lines", []))):
                errors.append(f"scene {i}: {side} has more than 5 lines or a line over 48 characters")
        ar = show.get("arch")
        if ar:
            diagram = s.get("diagram") or {}
            vis = ar.get("nodes") or list(diagram)
            for n in vis:
                d = diagram.get(n)
                if not d:
                    errors.append(f"scene {i}: arch node {n} is not in diagram")
                elif not (0 <= d.get("c", -1) <= 3 and 0 <= d.get("r", -1) <= 5) or len(str(d.get("label", ""))) > 28 or len(str(d.get("abbr", ""))) > 3:
                    errors.append(f"scene {i}: diagram node {n} needs c 0-3, r 0-5, a label up to 28 and abbr up to 3 characters")
            links = {(a, b) for a, b, *_ in s.get("links") or []}
            for f in ar.get("flows") or []:
                path = f.get("path") or []
                for a, b in zip(path, path[1:]):
                    if a not in vis or b not in vis or ((a, b) not in links and (b, a) not in links):
                        errors.append(f"scene {i}: flow step {a} -> {b} has no visible link")
            for key in ("focus", "fail"):
                if ar.get(key) and ar[key] not in vis:
                    errors.append(f"scene {i}: arch.{key} is not a visible node")
        if len(nodes) > 5:
            errors.append(f"scene {i}: at most 5 nodes fit the screen")
        for key in ("active", "fail", "loopTo", "fixFrom"):
            if key in show and not (isinstance(show[key], int) and 0 <= show[key] < max(len(nodes), 1)):
                errors.append(f"scene {i}: show.{key} is not a node index")
        if len(str(sc.get("caption", say))) > 95:
            errors.append(f"scene {i}: caption longer than 95 characters does not fit")
    if words > MAX_WORDS:
        errors.append(f"{words} spoken words, the limit is {MAX_WORDS}")
    post = s.get("post") or {}
    yt = post.get("youtube") or {}
    if not str(post.get("linkedin", "")).strip():
        errors.append("post.linkedin is missing")
    if not str(yt.get("title", "")).strip() or len(yt.get("title", "")) > 100:
        errors.append("post.youtube.title is missing or longer than 100 characters")
    if not str(yt.get("description", "")).strip():
        errors.append("post.youtube.description is missing")
    tags = yt.get("tags", [])
    if not isinstance(tags, list) or sum(len(str(t)) + 1 for t in tags) > 500:
        errors.append("post.youtube.tags must be a list of keywords, under 500 characters in total")
    return errors


def main():
    bad = 0
    for path in sys.argv[1:]:
        errors = check(path)
        if errors:
            bad += 1
            print(f"{path}: INVALID")
            for e in errors:
                print(f"  - {e}")
        else:
            print(f"{path}: ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
