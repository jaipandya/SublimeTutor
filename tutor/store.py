"""Progress: what you've done and what's due, as JSON. Pure Python.

The plugin keeps it in Packages/User/Sublime Tutor/progress.json, so it
travels with the rest of your settings. A missing, empty or damaged file is
never an error: the tutor starts fresh, and keeps a copy of the damaged file.
"""
import json

VERSION = 1


def fresh():
    return {
        "version": VERSION,
        "chapters_done": 0,
        "chapters": {},     # chapter id -> {"done": True, "right": n, "asked": n, "day": d}
        "resume": None,     # {"chapter": id, "phase": …, "step": n, "rep": n}
        "leitner": {},      # see tutor/leitner.py
        "stats": {"keyboard": 0, "other": 0},
        "best": {},         # skill id -> fastest exercise, in seconds
        "track": None,      # the kind of work exercises come from: python, web, ops or mix
    }


def loads(text):
    """Progress from JSON text. Returns (progress, ok)."""
    if not text or not text.strip():
        return fresh(), True
    try:
        data = json.loads(text)
    except ValueError:
        return fresh(), False
    if not isinstance(data, dict):
        return fresh(), False
    progress = fresh()
    if isinstance(data.get("chapters_done"), int) and data["chapters_done"] >= 0:
        progress["chapters_done"] = data["chapters_done"]
    if isinstance(data.get("chapters"), dict):
        progress["chapters"] = {k: v for k, v in data["chapters"].items() if isinstance(v, dict)}
    if isinstance(data.get("resume"), dict):
        progress["resume"] = data["resume"]
    if isinstance(data.get("leitner"), dict):
        progress["leitner"] = {
            k: v for k, v in data["leitner"].items()
            if isinstance(v, dict) and isinstance(v.get("box"), int) and 1 <= v["box"] <= 5}
    if data.get("track") in ("python", "web", "ops", "mix"):
        progress["track"] = data["track"]
    if isinstance(data.get("best"), dict):
        progress["best"] = {k: v for k, v in data["best"].items()
                            if isinstance(v, (int, float)) and v >= 0}
    if isinstance(data.get("stats"), dict):
        for key in ("keyboard", "other"):
            if isinstance(data["stats"].get(key), int):
                progress["stats"][key] = data["stats"][key]
    return progress, True


def dumps(progress):
    return json.dumps(progress, indent=2, sort_keys=True) + "\n"
