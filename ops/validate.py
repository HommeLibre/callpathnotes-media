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


# Visuals of pipeline/templates/tomorrow.html: field -> (type, longest text, most items).
TOMORROW = {
    "hook": {"hook": (str, 40)},
    "voice": {"turns": (list, 130, 6)},
    "tools": {"items": (list, 18, 6)},
    "rag": {"question": (str, 60), "docs": (list, 18, 4), "snippet": (str, 60), "answer": (str, 50)},
    "models": {"items": (list, 24, 8)},
    "score": {"items": (list, 32, 6)},
    "ask": {"prompt": (str, 90)},
    "forecast": {"history": (list, 9, 12)},
    "adherence": {"rows": (list, 0, 3)},
    "versus": {"left": (dict,), "right": (dict,)},
    "flow": {"nodes": (list, 24, 5)},
    "counter": {"to": ((int, float),)},
    "list": {"list": (list, 44, 4)},
    "big": {"big": (str, 28)},
}
ICONS = set("person phone headset db doc ticket crm calendar chart shield chat gear card truck search clock mail key star core".split())
SPEAKERS = {None, "caller", "ai", "agent"}


def check_tomorrow(i, sc):
    """One visual a scene, with texts that fit the frame."""
    errors, show = [], sc.get("show") or {}
    kinds = [k for k in TOMORROW if show.get(k) is not None]
    if len(kinds) != 1:
        return [f"scene {i}: show needs exactly one of {', '.join(TOMORROW)}"]
    k = kinds[0]
    d = show if not isinstance(show[k], dict) else show[k]
    if sc.get("speaker") not in SPEAKERS:
        errors.append(f"scene {i}: speaker must be caller, ai or agent")
    if sc.get("lang") not in (None, "es"):
        errors.append(f"scene {i}: lang can only be es (Spanish); leave it out for English")
    if show.get("bg") not in (None, "ink", "cream", "coral"):
        errors.append(f"scene {i}: bg must be ink, cream or coral")
    for field, rule in TOMORROW[k].items():
        v = d.get(field)
        if not isinstance(v, rule[0]) or isinstance(v, bool):
            errors.append(f"scene {i}: {k}.{field} is missing or has the wrong type")
            continue
        if isinstance(v, str) and len(v) > rule[1]:
            errors.append(f"scene {i}: {k}.{field} is longer than {rule[1]} characters")
        if isinstance(v, list):
            if not 1 <= len(v) <= rule[2]:
                errors.append(f"scene {i}: {k}.{field} takes 1 to {rule[2]} items")
            for it in v:
                label = it[1] if k == "voice" and isinstance(it, list) and len(it) == 2 else it[0] if isinstance(it, list) and it else it
                if isinstance(label, str) and rule[1] and len(label) > rule[1]:
                    errors.append(f"scene {i}: {k}.{field} item longer than {rule[1]} characters: {label}")
    if errors:
        return errors
    n = {"voice": "turns", "score": "items", "list": "list"}.get(k)
    if n and not (isinstance(d.get("upto", 1), int) and 1 <= d.get("upto", 1) <= len(d[n])):
        errors.append(f"scene {i}: upto is not between 1 and {len(d[n])}")
    if len(str(d.get("head", ""))) > 34:
        errors.append(f"scene {i}: head is longer than 34 characters")
    if k == "hook" and d.get("strike") and str(d["strike"]).lower() not in d["hook"].lower():
        errors.append(f"scene {i}: strike must be words of the hook")
    if k == "voice":
        if any(not isinstance(q, list) or len(q) != 2 or q[0] not in ("caller", "ai") for q in d["turns"]):
            errors.append(f"scene {i}: each turn is [\"caller\" or \"ai\", text]")
        elif sc.get("speaker") and sc["say"].split() != d["turns"][d.get("upto", len(d["turns"])) - 1][1].split():
            errors.append(f"scene {i}: a scene with a speaker says exactly the words of its turn")
    pairs = d["items"] if k == "tools" else d["nodes"] if k == "flow" else []
    if k in ("tools", "flow") and any(not isinstance(q, list) or len(q) != 2 or q[1] not in ICONS for q in pairs):
        errors.append(f"scene {i}: each item is [label, icon], icon one of {' '.join(sorted(ICONS))}")
    if k == "hook" and d.get("icon") and d["icon"] not in ICONS | {"keypad", "wave"}:
        errors.append(f"scene {i}: unknown hook icon")
    for f in ("active", "done", "fail"):
        for v in [d[f]] if isinstance(d.get(f), int) else d.get(f) or []:
            if pairs and not 0 <= v < len(pairs):
                errors.append(f"scene {i}: {f} is not an item index")
    if k in ("rag", "models") and d.get("pick") is not None and not 0 <= d["pick"] < len(d["docs" if k == "rag" else "items"]):
        errors.append(f"scene {i}: pick is not an item index")
    if k == "tools" and len(str(d.get("result", ""))) > 34:
        errors.append(f"scene {i}: result is longer than 34 characters")
    if k == "score" and any(not isinstance(q, list) or len(q) != 2 or not isinstance(q[1], bool) for q in d["items"]):
        errors.append(f"scene {i}: each score item is [label, true or false]")
    if k == "ask" and (len(d.get("answers") or []) > 3 or any(len(str(a)) > 36 for a in d.get("answers") or [])):
        errors.append(f"scene {i}: at most 3 answers of 36 characters")
    if k == "ask" and not (20 <= d.get("dots", 160) <= 200 and 0 <= d.get("hit", 0) <= d.get("dots", 160)):
        errors.append(f"scene {i}: dots is 20 to 200 and hit is not more than dots")
    if k == "forecast" and (len(d["history"]) < 3 or any(not isinstance(v, (int, float)) for v in d["history"] + (d.get("predict") or []))):
        errors.append(f"scene {i}: history needs 3 numbers or more")
    if k == "adherence":
        for q in d["rows"]:
            sums = [round(sum(b[1] for b in q.get(s) or []), 3) for s in ("plan", "actual")] if isinstance(q, dict) else [0, 1]
            if sums[0] != sums[1] or not sums[0]:
                errors.append(f"scene {i}: every row needs a name, plan and actual of the same total length")
    if k == "versus":
        for s in ("left", "right"):
            L = d[s].get("lines") or []
            if not 1 <= len(L) <= 4 or any(len(str(q)) > 32 for q in L) or len(str(d[s].get("head", ""))) > 24:
                errors.append(f"scene {i}: versus.{s} needs a head (24) and 1 to 4 lines (32 characters)")
            if d[s].get("mark") not in (None, "good", "bad"):
                errors.append(f"scene {i}: versus.{s}.mark must be good or bad")
    return errors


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
    if len(str(s.get("follow", ""))) > 64:
        errors.append("follow is longer than 64 characters")
    scenes = s.get("scenes")
    if not isinstance(scenes, list) or not (1 if s.get("oneOff") else MIN_SCENES) <= len(scenes) <= (24 if s.get("oneOff") else MAX_SCENES):
        errors.append(f"scenes: {MIN_SCENES} to {MAX_SCENES} expected")
        scenes = []
    words = 0
    for i, sc in enumerate(scenes):
        say = str(sc.get("say", "")).strip() if isinstance(sc, dict) else ""
        if not say:
            errors.append(f"scene {i}: say is missing")
            continue
        words += len(say.split())
        if s.get("template") == "tomorrow.html":
            errors += check_tomorrow(i, sc)
            if len(str(sc.get("caption") or "")) > 200:
                errors.append(f"scene {i}: caption is too long")
            continue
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
    if s.get("template") == "tomorrow.html" and not 70 <= words <= 150:
        errors.append(f"{words} spoken words: this series takes 85 to 130")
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
