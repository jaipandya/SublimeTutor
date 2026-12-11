"""Spaced review with Leitner boxes, as in Rex Tutor. Pure Python.

Every question format of every skill is an item, such as 'join_lines.keys'.
An item sits in box 1 to 5. A right answer moves it up a box, a wrong one
sends it back to box 1. The higher the box, the longer until it's due again,
counted both in chapters finished and in days, whichever comes first. A
wrong answer you were sure of comes back before anything else.

progress["leitner"][item] = {"box": 1..5, "chapter": chapters done when last
seen, "day": day number when last seen, "missed": True if the last answer was
wrong, "priority": True if it was wrong but you were sure}
"""

# Chapters, and days, to wait before an item in box N is due. Box 5 is learnt.
CHAPTERS = {1: 1, 2: 2, 3: 4, 4: 8}
DAYS = {1: 1, 2: 3, 3: 7, 4: 14}
LEARNT = 5


def record(progress, item, correct, chapters_done, day, confident=False):
    entries = progress.setdefault("leitner", {})
    entry = entries.get(item) or {"box": 1}
    if correct:
        entry["box"] = min(entry.get("box", 1) + 1, LEARNT)
        entry.pop("priority", None)
        entry.pop("missed", None)
    else:
        entry["box"] = 1
        entry["missed"] = True
        if confident:
            entry["priority"] = True
        else:
            entry.pop("priority", None)
    entry["chapter"] = chapters_done
    entry["day"] = day
    entries[item] = entry
    return entry


def introduce(progress, item, chapters_done, day):
    """Start tracking an item the learner has just met, in box 1."""
    entries = progress.setdefault("leitner", {})
    if item not in entries:
        entries[item] = {"box": 1, "chapter": chapters_done, "day": day}


def is_due(entry, chapters_done, day):
    box = entry.get("box", 1)
    if box >= LEARNT:
        return False
    chapters_waited = chapters_done - entry.get("chapter", 0)
    days_waited = day - entry.get("day", day)
    return chapters_waited >= CHAPTERS[box] or days_waited >= DAYS[box]


def due(progress, chapters_done, day):
    """Items due for review: sure-but-wrong first, then missed, then the lowest boxes."""
    entries = progress.get("leitner", {})
    out = [item for item, e in entries.items() if is_due(e, chapters_done, day)]
    out.sort(key=lambda item: (not entries[item].get("priority"), not entries[item].get("missed"),
                               entries[item].get("box", 1), item))
    return out


def warmup(progress, chapters_done, day, current_skills, n=3):
    """Up to n due items for a chapter's warm-up, none about its own skills.

    At most one item per skill, so the warm-up covers several topics.
    """
    out, seen = [], set()
    for item in due(progress, chapters_done, day):
        skill = item.rsplit(".", 1)[0]
        if skill in current_skills or skill in seen:
            continue
        out.append(item)
        seen.add(skill)
        if len(out) == n:
            break
    return out


def strength(progress, skill_id, formats):
    """How well a skill is known, 0.0 to 1.0, from its items' boxes."""
    entries = progress.get("leitner", {})
    boxes = [entries.get("%s.%s" % (skill_id, f), {}).get("box", 0) for f in formats]
    return sum(boxes) / float(LEARNT * len(formats))
