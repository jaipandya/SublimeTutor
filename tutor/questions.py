"""Quiz questions, generated from the shortcut table.

Four formats, each about one skill:

- do:      "Show me": an exercise with the keys hidden.
- keys:    which shortcut does this? Four sets of keys to choose from.
- action:  what does this shortcut do? Four actions to choose from.
- predict: what will the text look like after this shortcut? Four results.

Wrong answers are always other real shortcuts and real results, never
made-up keys, and a test checks that exactly one answer is right on every
platform. Pure Python.
"""
import random

from . import course, drills, edits
from .keys import normalize_keys

FORMATS = ("do", "keys", "action", "predict")
CHOICES = 4


def item_id(skill_id, fmt):
    return "%s.%s" % (skill_id, fmt)


def split_item(item):
    skill_id, fmt = item.rsplit(".", 1)
    return skill_id, fmt


class Question:
    __slots__ = ("item", "skill", "format", "prompt", "choices", "correct", "explain", "drill",
                 "before", "file", "syntax")

    def __init__(self, item, skill, fmt, prompt, choices=None, correct=None, explain="",
                 drill=None, before=None, file=None, syntax=None):
        self.file = file
        self.syntax = syntax
        self.item = item
        self.skill = skill
        self.format = fmt
        self.prompt = prompt
        self.choices = choices or []    # dicts: {"caps": …} or {"text": …} or {"lines": …}
        self.correct = correct          # index into choices
        self.explain = explain
        self.drill = drill              # for "do"
        self.before = before            # for "predict": the buffer before the key press


def _others(skill_id, pool):
    return [s for s in pool if s != skill_id]


def _keys_question(skill_id, shortcuts, pool, rng, track):
    sk, _ = course.skill(skill_id)
    mine = normalize_keys(shortcuts.keys(skill_id))
    candidates = []
    for other in _others(skill_id, pool):
        keys = shortcuts.keys(other)
        if keys and normalize_keys(keys) != mine and other not in candidates:
            candidates.append(other)
    wrong = rng.sample(candidates, CHOICES - 1)
    options = [skill_id] + wrong
    rng.shuffle(options)
    return Question(
        item_id(skill_id, "keys"), skill_id, "keys",
        "Which shortcut would you press to %s?" % _lower_first(sk.title),
        [{"caps": shortcuts.caps(o), "skill": o} for o in options],
        options.index(skill_id),
        sk.action)


def _action_question(skill_id, shortcuts, pool, rng, track):
    sk, _ = course.skill(skill_id)
    mine = normalize_keys(shortcuts.keys(skill_id))
    candidates = [o for o in _others(skill_id, pool)
                  if normalize_keys(shortcuts.keys(o)) != mine]
    wrong = rng.sample(candidates, CHOICES - 1)
    options = [skill_id] + wrong
    rng.shuffle(options)
    return Question(
        item_id(skill_id, "action"), skill_id, "action",
        "What does this shortcut do?",
        [{"text": course.skill(o)[0].title, "skill": o} for o in options],
        options.index(skill_id),
        sk.action)


def _predict_question(skill_id, shortcuts, pool, rng, track):
    sk, _ = course.skill(skill_id)
    for _ in range(50):
        kit, short = drills.short_file(rng, track)
        lines = rng.sample(short, rng.randint(4, 5))
        row = rng.randint(1, len(lines) - 2)
        before = edits.Buffer(lines, row, rng.randint(0, len(lines[row])))
        right = edits.apply(skill_id, before)
        results = {right.normalized(): skill_id}
        # Wrong answers are other text edits: they have a result to show
        others = [o for o in _others(skill_id, pool)
                  if o in edits.OPERATIONS and edits.kind(o) == "edit"]
        rng.shuffle(others)
        for other in others:
            result = edits.apply(other, before).normalized()
            if result != before.normalized() and result not in results:
                results[result] = other
            if len(results) == CHOICES:
                break
        if len(results) == CHOICES:
            break
    options = list(results.items())
    rng.shuffle(options)
    correct = [i for i, (_, s) in enumerate(options) if s == skill_id][0]
    return Question(
        item_id(skill_id, "predict"), skill_id, "predict",
        "Your cursor is on the outlined line. What do you get when you press these keys?",
        [{"lines": list(text), "skill": s} for text, s in options],
        correct,
        sk.action,
        before=before, file=kit.file, syntax=kit.syntax)


def _do_question(skill_id, shortcuts, pool, rng, track):
    sk, _ = course.skill(skill_id)
    drill = drills.generate(skill_id, rng.randrange(1 << 30), level=rng.randint(0, 2),
                            track=track)
    return Question(
        item_id(skill_id, "do"), skill_id, "do",
        drill.task, explain=sk.action, drill=drill)


BUILDERS = {
    "do": _do_question,
    "keys": _keys_question,
    "action": _action_question,
    "predict": _predict_question,
}


def _lower_first(text):
    return text[:1].lower() + text[1:]


def make(item, shortcuts, pool, seed, track="mix"):
    """A fresh question for an item such as 'join_lines.keys'.

    pool: the skills its wrong answers may come from (at least four).
    track: the kind of work the exercises' files come from.
    """
    skill_id, fmt = split_item(item)
    return BUILDERS[fmt](skill_id, shortcuts, pool, random.Random(seed), track)


def chapter_items(chapter, rng):
    """The chapter quiz: every skill twice, a "show me" and one other format.

    Interleaved so that two questions in a row are never about the same skill.
    """
    firsts = [item_id(s.id, "do") for s in chapter.skills]
    others = []
    for i, s in enumerate(chapter.skills):
        choice_formats = [f for f in course.formats(s.id) if f != "do"]
        others.append(item_id(s.id, choice_formats[i % len(choice_formats)]))
    rng.shuffle(firsts)
    rng.shuffle(others)
    items = []
    for a, b in zip(firsts, others):
        items.extend([b, a])
    # Never the same skill twice in a row
    for _ in range(100):
        clash = [i for i in range(1, len(items))
                 if split_item(items[i])[0] == split_item(items[i - 1])[0]]
        if not clash:
            break
        i = clash[0]
        j = rng.randrange(len(items))
        items[i], items[j] = items[j], items[i]
    return items
