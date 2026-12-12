"""The coach: what's on screen, and how it reacts. Pure Python.

The plugin tells the coach what happened (an action such as "next", or "the
practice text changed and these commands ran") and the coach updates its
state. The plugin then draws coach.model() and carries out coach.effects
(load this text into the practice file, run "next" in a moment, save).
Nothing here calls Sublime Text, so a test can play a whole chapter.

A chapter goes: warm-up (reviews from earlier chapters, if any are due) →
steps (one per shortcut, three exercises each, with the keys shown, then
smaller, then hidden) → quiz → challenge → summary.
"""
import random
import time

from . import course, drills, edits, leitner, questions

EXTRA_RECALLS = 2       # recalls a shortcut gets again, at most, after a missed one
RECALL_GAP = 2          # exercises between a missed recall and the next try
NEXT_REP_MS = 900       # pause on the green tick before the next exercise
REVIEW_SIZE = 10
PRACTICE_SIZE = 10

# Short, varied praise for a finished exercise
PRAISE = ["Nice.", "Clean.", "Smooth.", "That's it.", "Spot on.", "Easy.", "Sharp.", "Nailed it."]


class Coach:

    def __init__(self, progress, shortcuts, day, seed=None, observing=True, clock=time.monotonic,
                 forgiving=False):
        self.clock = clock
        self.loaded_at = clock()
        self.progress = progress
        self.shortcuts = shortcuts
        self.day = day
        self.rng = random.Random(seed)
        self.observing = observing  # whether key presses can be told apart from menus
        # Where the coach hasn't been tried with real key presses (Windows): a
        # right result counts, however it was reached, as long as something
        # was done (an exercise can start where it ends, such as Jump back),
        # and the coach never says the keys weren't used
        self.forgiving = forgiving
        self.effects = []
        self.feedback = None        # {"kind": "good"|"wrong"|"hand"|"progress", "text": …}
        self.home()

    # ----- helpers ---------------------------------------------------------

    def _emit(self, **effect):
        self.effects.append(effect)

    def take_effects(self):
        effects, self.effects = self.effects, []
        return effects

    def _seed(self):
        return self.rng.randrange(1 << 30)

    @property
    def chapters_done(self):
        return self.progress["chapters_done"]

    def _pool(self):
        """Skills wrong answers may come from: those of the chapters reached so far.

        A wrong answer from a chapter you haven't seen would be a giveaway.
        """
        reached = self.chapter.number if self.chapter else 0
        for ch in course.CHAPTERS:
            if self.progress["chapters"].get(ch.id, {}).get("done"):
                reached = max(reached, ch.number)
        pool = []
        for ch in course.CHAPTERS:
            if ch.number <= max(reached, 1):
                pool.extend(s.id for s in ch.skills)
        return pool

    def next_chapter(self):
        """The first chapter not done yet, or the first one."""
        for ch in course.CHAPTERS:
            if not self.progress["chapters"].get(ch.id, {}).get("done"):
                return ch
        return course.CHAPTERS[0]

    @property
    def track(self):
        return self.progress.get("track") or "mix"

    def _load(self, buffer, marks=(), note="", editable=True, file=None, syntax=None,
              settings=None):
        self.commands = []
        self.feedback = None
        self.loaded_at = self.clock()
        self._emit(do="load", buffer=buffer, marks=list(marks), note=note, editable=editable,
                   file=file, syntax=syntax, settings=settings or {})

    def _load_drill(self, drill):
        self._load(drill.start, drill.marks, drill.note, file=drill.file, syntax=drill.syntax,
                   settings=drill.settings)
        self.effects[-1]["stage"] = drill.stage

    def _timed(self, skill_id):
        """Seconds this exercise took, and whether it's a new best for the skill."""
        seconds = round(self.clock() - self.loaded_at, 1)
        best = self.progress.setdefault("best", {})
        record = best.get(skill_id)
        is_best = record is None or seconds < record
        if is_best:
            best[skill_id] = seconds
        return seconds, is_best and record is not None

    def _praise(self):
        return self.rng.choice(PRAISE)

    def _keyboard_stat(self, keyed):
        if keyed is True:
            self.progress["stats"]["keyboard"] += 1
        elif keyed is False:
            self.progress["stats"]["other"] += 1

    def _save(self):
        self._emit(do="save")

    # ----- screens ---------------------------------------------------------

    def home(self):
        if not self.progress.get("track"):
            return self.welcome()
        self.screen = "home"
        self.chapter = None
        self.runner = None
        self.drill = None
        self.commands = []
        self._load(edits.Buffer([""]), editable=False)
        self._emit(do="phase", value="next")

    def welcome(self):
        """First start, or "change": what kind of files to practise on."""
        self.screen = "welcome"
        self.chapter = None
        self.runner = None
        self.drill = None
        self._load(edits.Buffer([""]), editable=False)
        self._emit(do="phase", value="answer")

    def open_chapter(self, chapter_id):
        self.chapter = course.chapter(chapter_id)
        self.screen = "intro"
        self._load(edits.Buffer([""]), editable=False)
        self._emit(do="phase", value="next")

    def _begin(self):
        """After the intro: a warm-up if anything is due, else the first step."""
        current = {s.id for s in self.chapter.skills}
        due = leitner.warmup(self.progress, self.chapters_done, self.day, current)
        if due:
            self._start_runner("warmup", due)
        else:
            self._start_steps()

    def _resume_point(self):
        resume = self.progress.get("resume")
        if not resume:
            return None
        try:
            course.chapter(resume.get("chapter"))
        except KeyError:
            return None
        return resume

    def resume(self):
        point = self._resume_point()
        if not point:
            return self.open_chapter(self.next_chapter().id)
        self.chapter = course.chapter(point["chapter"])
        phase = point.get("phase")
        if phase == "quiz":
            self._start_quiz()
        elif phase in ("challenge", "speed"):
            self._start_challenge()
        else:
            self._start_steps(point.get("steps"))

    def _set_resume(self, phase, steps=None):
        self.progress["resume"] = {"chapter": self.chapter.id, "phase": phase}
        if steps:
            self.progress["resume"]["steps"] = steps
        self._save()

    # ----- steps: learn each shortcut once, then recall it from memory ---------
    #
    # Each shortcut is learnt with its keys shown, then recalled from memory
    # after another shortcut has come in between: learn A, learn B, recall A,
    # learn C, recall B ... A recall that needed the keys, or took a wrong
    # turn, comes back a couple of exercises later, until it's recalled
    # unaided. Spaced, mixed recall instead of three presses in a row.

    @staticmethod
    def plan_for(n):
        """The exercises for n shortcuts: [(skill index, "learn" | "recall"), …]."""
        plan = []
        for i in range(n):
            plan.append((i, "learn"))
            if i:
                plan.append((i - 1, "recall"))
        if n:
            plan.append((n - 1, "recall"))
        return plan

    def _start_steps(self, saved=None):
        n = len(self.chapter.skills)
        saved = saved or {}
        plan = [tuple(e) for e in saved.get("plan", [])]
        if not plan or any(not 0 <= i < n or k not in ("learn", "recall") for i, k in plan):
            plan, saved = self.plan_for(n), {}
        self.steps = {"plan": plan, "position": 0, "recalled": [], "extra": {}}
        position = saved.get("position", 0)
        self.steps.update({k: saved[k] for k in ("recalled", "extra") if k in saved})
        self._start_exercise(position if 0 <= position < len(plan) else 0)

    def _start_exercise(self, position):
        self.screen = "step"
        self.steps["position"] = position
        index, self.kind = self.steps["plan"][position]
        self.skill = self.chapter.skills[index]
        self.step_index = index
        self.slipped = False
        self._set_resume("steps", self._steps_saved())
        # Recalls are a little harder than the first, guided exercise
        tries = sum(1 for i, k in self.steps["plan"][:position] if i == index and k == "recall")
        self.level = 0 if self.kind == "learn" else min(1 + tries, 2)
        self._new_rep()

    def _steps_saved(self):
        st = self.steps
        return {"plan": [list(e) for e in st["plan"]], "position": st["position"],
                "recalled": list(st["recalled"]), "extra": dict(st["extra"])}

    def _new_rep(self):
        self.drill = drills.generate(self.skill.id, self._seed(), level=self.level,
                                     track=self.track)
        self.rep_done = False
        self.hinted = False
        self.show_hook = False
        self._load_drill(self.drill)
        self._emit(do="phase", value="doing")

    def keys_visible(self):
        """Keys show when a shortcut is learnt, and in a recall once asked for."""
        if self.screen != "step":
            return self.screen not in ("quiz", "warmup", "review", "practice")
        return self.kind == "learn" or self.hinted or self.rep_done

    def skill_states(self):
        """For the progress bar: each shortcut's "new", "learnt" or "recalled"."""
        plan, position = self.steps["plan"], self.steps["position"]
        learnt = {i for i, k in plan[:position + 1] if k == "learn"}
        recalled = set(self.steps["recalled"])
        out = []
        for i, s in enumerate(self.chapter.skills):
            out.append("recalled" if s.id in recalled else "learnt" if i in learnt else "new")
        return out

    def exercise_count(self):
        """(this exercise, of how many), counted from 1."""
        return self.steps["position"] + 1, len(self.steps["plan"])

    def _step_passed(self, keyed):
        self.rep_done = True
        self._keyboard_stat(keyed)
        self.feedback["seconds"], self.feedback["best"] = self._timed(self.skill.id)
        self.feedback["praise"] = self._praise()
        item = questions.item_id(self.skill.id, "do")
        self._emit(do="mark", rows=self._rows_after(), note=self.skill.done, good=True)
        if self.kind == "learn":
            leitner.introduce(self.progress, item, self.chapters_done, self.day)
            # A moment to read why it's worth it, then on with Return
            self._emit(do="phase", value="next")
            self._save()
            return
        st = self.steps
        if self.hinted or self.slipped:
            # Not from memory yet: once more, a couple of exercises on
            extra = st["extra"].get(self.skill.id, 0)
            if extra < EXTRA_RECALLS and self.skill.id not in st["recalled"]:
                st["extra"][self.skill.id] = extra + 1
                at = min(st["position"] + 1 + RECALL_GAP, len(st["plan"]))
                st["plan"].insert(at, (self.step_index, "recall"))
            self.feedback["missed"] = True
        elif self.skill.id not in st["recalled"]:
            st["recalled"].append(self.skill.id)
            leitner.record(self.progress, item, True, self.chapters_done, self.day)
        self._save()
        self._emit(do="later", ms=NEXT_REP_MS, action="next_rep")

    def _next_exercise(self):
        st = self.steps
        if st["position"] + 1 < len(st["plan"]):
            self._start_exercise(st["position"] + 1)
        else:
            self._start_quiz()

    def _rows_after(self):
        expected = self.drill.expected
        return [min(expected.row, len(expected.lines) - 1)]

    # ----- quiz runner (warm-up, chapter quiz, review, practice) -----------

    def _start_runner(self, kind, items):
        self.screen = kind
        self.runner = {"kind": kind, "items": list(items), "index": 0, "right": 0,
                       "results": [], "streak": 0, "best_streak": 0}
        self._ask()
        self.runner["started"] = self.clock()

    def _start_quiz(self):
        self._set_resume("quiz")
        self._start_runner("quiz", questions.chapter_items(self.chapter, self.rng))

    def _ask(self):
        r = self.runner
        item = r["items"][r["index"]]
        self.question = questions.make(item, self.shortcuts, self._pool(), self._seed(),
                                       self.track)
        self.answered = None
        self.hinted = False
        q = self.question
        if q.format == "do":
            self.drill = q.drill
            self._load_drill(q.drill)
            self._emit(do="phase", value="doing")
        elif q.format == "predict":
            self.drill = None
            self._load(q.before, [q.before.row], "your cursor", editable=False, file=q.file,
                       syntax=q.syntax)
            self._emit(do="phase", value="answer")
        else:
            self.drill = None
            self._load(edits.Buffer([""]), editable=False)
            self._emit(do="phase", value="answer")

    def _answered(self, correct, keyed=None, chosen=None):
        q = self.question
        r = self.runner
        self.answered = {"correct": correct, "chosen": chosen, "keyed": keyed}
        r["results"].append((q.item, correct))
        if correct:
            r["right"] += 1
            r["streak"] += 1
            r["best_streak"] = max(r["best_streak"], r["streak"])
        else:
            r["streak"] = 0
        leitner.record(self.progress, q.item, correct, self.chapters_done, self.day)
        self._emit(do="phase", value="next")
        self._save()

    def answer(self, index):
        if self.screen == "welcome":
            if 0 <= index < len(drills.TRACKS):
                self.progress["track"] = drills.TRACKS[index][0]
                self._save()
                self.home()
            return
        q = self.question
        if self.screen not in ("warmup", "quiz", "review", "practice", "speed") or self.answered:
            return
        if q.format == "do" or not 0 <= index < len(q.choices):
            return
        self._answered(index == q.correct, chosen=index)

    def _runner_next(self):
        r = self.runner
        r["index"] += 1
        if r["index"] < len(r["items"]):
            return self._ask()
        kind = r["kind"]
        if kind == "warmup":
            return self._start_steps()
        if kind == "quiz":
            self.quiz_result = {"right": r["right"], "asked": len(r["results"])}
            return self._start_challenge()
        if kind == "speed":
            r["seconds"] = round(self.clock() - r["started"], 1)
            return self._finish_chapter()
        if kind == "practice":
            # Practice never runs out: another round
            return self._start_runner("practice", self._practice_items())
        self.screen = "review_done"
        self._load(edits.Buffer([""]), editable=False)
        self._emit(do="phase", value="next")

    # ----- review and practice ---------------------------------------------

    def review(self):
        due = leitner.due(self.progress, self.chapters_done, self.day)[:REVIEW_SIZE]
        if not due:
            self.screen = "nothing_due"
            self._load(edits.Buffer([""]), editable=False)
            self._emit(do="phase", value="next")
            return
        self.chapter = None
        self._start_runner("review", due)

    def learnt_skills(self):
        known = set()
        for item in self.progress.get("leitner", {}):
            known.add(questions.split_item(item)[0])
        return [s.id for ch in course.CHAPTERS for s in ch.skills if s.id in known]

    def _practice_items(self):
        skills = self.learnt_skills()
        weights = []
        for s in skills:
            weakness = 1.0 - leitner.strength(self.progress, s, course.formats(s))
            weights.append(0.2 + weakness)
        items, last = [], None
        for _ in range(PRACTICE_SIZE):
            for _ in range(10):
                s = self.rng.choices(skills, weights)[0]
                if s != last:
                    break
            last = s
            items.append(questions.item_id(s, self.rng.choice(course.formats(s))))
        return items

    def practice(self):
        if not self.learnt_skills():
            self.screen = "nothing_learnt"
            self._load(edits.Buffer([""]), editable=False)
            self._emit(do="phase", value="next")
            return
        self.chapter = None
        self._start_runner("practice", self._practice_items())

    # ----- challenge -------------------------------------------------------

    def _start_challenge(self):
        if self.chapter.challenge == "speed":
            return self._start_speed()
        self.screen = "challenge"
        self._set_resume("challenge")
        self.challenge = make_challenge(random.Random(self._seed()), self.track)
        self.challenge_done = False
        self.used = 0
        self._load_challenge()
        self._emit(do="phase", value="doing")

    def _start_speed(self):
        """Every shortcut of the chapter once, keys hidden, against the clock."""
        self._set_resume("speed")
        items = [questions.item_id(s.id, "do") for s in self.chapter.skills]
        self.rng.shuffle(items)
        self._start_runner("speed", items)

    # ----- summary ---------------------------------------------------------

    def _finish_chapter(self):
        record = self.progress["chapters"].setdefault(self.chapter.id, {})
        quiz = getattr(self, "quiz_result", None) or {"right": 0, "asked": 0}
        first_time = not record.get("done")
        record.update({"done": True, "right": quiz["right"], "asked": quiz["asked"],
                       "day": self.day})
        r = self.runner or {}
        if r.get("kind") == "speed" and "seconds" in r:
            self.round_seconds = r["seconds"]
            best = record.get("best_round")
            self.round_best = best is None or r["seconds"] < best
            if self.round_best:
                record["best_round"] = r["seconds"]
        else:
            self.round_seconds = None
        if first_time:
            self.progress["chapters_done"] += 1
        # Every item of the chapter is now on the schedule
        for s in self.chapter.skills:
            for fmt in course.formats(s.id):
                leitner.introduce(self.progress, questions.item_id(s.id, fmt),
                                  self.chapters_done, self.day)
        self.progress["resume"] = None
        self.screen = "summary"
        self._load(edits.Buffer([""]), editable=False)
        self._emit(do="phase", value="next")
        self._save()

    # ----- input -------------------------------------------------------------

    def action(self, name, arg=None):
        """A click in the coach, a command palette entry or a key in the practice file."""
        handler = getattr(self, "_act_" + name, None)
        if handler:
            handler(arg)

    def _load_challenge(self):
        ch = self.challenge
        self._load(ch["start"], ch["marks"], "", file=ch["file"], syntax=ch["syntax"])

    def _act_home(self, _):
        self.home()

    def _act_track(self, _):
        self.welcome()

    def _act_chapter(self, chapter_id):
        self.open_chapter(chapter_id)

    def _act_continue(self, _):
        self.resume()

    def _act_review(self, _):
        self.review()

    def _act_practice(self, _):
        self.practice()

    def _act_answer(self, index):
        self.answer(int(index))

    def _act_next_rep(self, _):
        if self.screen == "step" and self.rep_done and self.kind == "recall":
            self._next_exercise()

    def _act_next(self, _):
        s = self.screen
        if s == "intro":
            self._begin()
        elif s == "step":
            if self.rep_done:
                self._next_exercise()
        elif s in ("warmup", "quiz", "review", "practice", "speed"):
            if self.answered:
                self._runner_next()
        elif s == "challenge":
            if self.challenge_done:
                self._finish_chapter()
        elif s in ("summary", "review_done", "nothing_due", "nothing_learnt"):
            self.home()
        elif s == "home":
            self.resume()

    def _act_hook(self, _):
        """A memory hook for the step's shortcut: help without giving the keys away."""
        self.show_hook = True

    def _act_hint(self, _):
        self.hinted = True
        if self.screen in ("warmup", "quiz", "review", "practice", "speed") and self.question \
                and self.question.format == "do":
            # Seeing the keys means it wasn't from memory
            self.feedback = {"kind": "hint", "text": ""}

    def _act_reset(self, _):
        if self.screen in ("step", "warmup", "quiz", "review", "practice") and self.drill:
            self._load_drill(self.drill)
        elif self.screen == "challenge":
            self._load_challenge()
            self.used = 0

    def _act_report(self, _):
        """Report a problem: what the learner was doing, for the issue."""
        skill = getattr(self, "skill", None) if self.screen == "step" else None
        if self.screen != "step" and getattr(self, "question", None) is not None:
            skill = course.skill(self.question.skill)[0]
        self._emit(do="report", screen=self.screen,
                   chapter=self.chapter.id if getattr(self, "chapter", None) else None,
                   skill=skill.id if skill else None,
                   keys=self.shortcuts.text(skill.id) if skill else None)

    def _act_skip(self, _):
        s = self.screen
        if s == "step":
            if self.kind == "learn":
                # Not learnt: its recalls go too
                index = self.step_index
                st = self.steps
                st["plan"] = st["plan"][:st["position"] + 1] + [
                    e for e in st["plan"][st["position"] + 1:] if e != (index, "recall")]
            self._next_exercise()
        elif s in ("warmup", "quiz", "review", "practice", "speed"):
            if not self.answered:
                self._answered(False)
            self._runner_next()
        elif s == "challenge":
            self._finish_chapter()

    def changed(self, buffer, commands, window=None):
        """The practice text changed. commands: what ran since the text was loaded.

        Each command is {"command": name, "args": {…}, "keyed": True/False/None},
        where keyed says whether the observer saw the shortcut's keys.
        """
        self.commands = commands
        self.window = window
        if self.screen == "step" and self.drill and not self.rep_done:
            self._check_drill(buffer, commands, self._step_passed)
        elif self.screen in ("warmup", "quiz", "review", "practice", "speed") and self.drill \
                and not self.answered:
            self._check_drill(buffer, commands, self._do_passed)
        elif self.screen == "challenge" and not self.challenge_done:
            self._check_challenge(buffer, commands)

    def _used(self, skill_id, commands):
        """The last matching command, or None."""
        found = None
        for c in commands:
            if self.shortcuts.matches(skill_id, c["command"], c.get("args")):
                found = c
        return found

    def _check_drill(self, buffer, commands, passed):
        drill = self.drill
        if drill.solved_by(buffer, getattr(self, "window", None)):
            used = self._used(drill.skill, commands)
            on_the_way = not used and any(step[0] == "skill" and step[1] != drill.skill
                                          for step in (drill.play or ()))
            if on_the_way:
                # Another shortcut of the exercise, such as Next result before
                # Previous result, can pass through the goal
                self.feedback = None
            elif used or (self.forgiving and commands):
                keyed = used.get("keyed") if used and self.observing else None
                if self.forgiving and not keyed:
                    keyed = None
                self.feedback = {"kind": "good", "keyed": keyed}
                passed(keyed)
            else:
                self.feedback = {"kind": "hand"}
            return
        if drill.kind in ("type", "goto", "window"):
            # Mid-way through selecting and typing, or moving around: judge only
            # the end result
            self.feedback = None
            return
        for k in range(1, drill.times):
            if buffer.same_text(edits.apply(drill.skill, drill.start, k)):
                self.feedback = {"kind": "progress", "left": drill.times - k}
                return
        skills = [s.id for s in (self.chapter.skills if self.chapter else [])
                  if s.id in edits.OPERATIONS] or list(edits.OPERATIONS)
        other = drills.wrong_turn(drill, buffer, skills)
        if other:
            self.feedback = {"kind": "wrong", "skill": other}
            self.slipped = True
        elif not buffer.same_text(drill.start):
            self.feedback = {"kind": "off"}
            self.slipped = True
        else:
            self.feedback = None

    def _do_passed(self, keyed):
        self._keyboard_stat(keyed)
        self.feedback["seconds"], self.feedback["best"] = self._timed(self.drill.skill)
        if self.screen == "speed":
            self._emit(do="later", ms=NEXT_REP_MS, action="next")
        self._answered(not self.hinted, keyed=keyed)
        self._emit(do="mark", rows=self._rows_after(), note=course.skill(self.drill.skill)[0].done,
                   good=True)

    def _check_challenge(self, buffer, commands):
        ch = self.challenge
        taught = {s.id for s in self.chapter.skills}
        self.used = sum(1 for c in commands
                        if any(self.shortcuts.matches(s, c["command"], c.get("args"))
                               for s in taught))
        if buffer.same_text(ch["target"]):
            self.challenge_done = True
            self.feedback = {"kind": "good"}
            self._emit(do="mark", rows=[], note="", good=True)
            self._emit(do="phase", value="next")
        elif not buffer.same_text(ch["start"]):
            self.feedback = {"kind": "progress"}

    # ----- what to draw ------------------------------------------------------

    def model(self):
        return {"screen": self.screen, "coach": self}


# ----- the chapter 1 challenge ------------------------------------------------

def make_challenge(rng, track="mix"):
    """A messy file to tidy with the chapter's shortcuts, and how to tidy it.

    The target is a real file: a block of lines, an empty line, lines in an
    order that matters, and one long line. The mess repeats a line, drops the
    empty line, swaps two ordered lines and breaks the long line in two. The
    fixes are checked to rebuild the target exactly.
    """
    kits = [k for k in drills.kits(track, "pool") if k.ordered and k.joins] or \
        [k for k in drills.KITS if k.pool and k.ordered and k.joins]
    for _ in range(100):
        kit = rng.choice(kits)
        group_a = drills._sample(rng, kit.pool, 3, 4)
        group_b = drills._run(rng, rng.choice(kit.ordered), 4, 5)
        head, tail = rng.choice(kit.joins)
        joined = head + " " + tail
        everything = group_a + group_b + [joined]
        if len(set(everything)) < len(everything):
            continue
        target = group_a + [""] + group_b + [joined]
        repeat = rng.randrange(len(group_a))
        swap = rng.randrange(len(group_b) - 1)
        mess_a = group_a[:repeat + 1] + [group_a[repeat]] + group_a[repeat + 1:]
        mess_b = list(group_b)
        mess_b[swap], mess_b[swap + 1] = mess_b[swap + 1], mess_b[swap]
        start = mess_a + mess_b + [head, tail]
        buffer = edits.Buffer(start, 0, 0)
        # The fixes, in order: (row of the cursor, shortcut). Applying them
        # must rebuild the target exactly.
        fixes = [(repeat + 1, "delete_line"),
                 (len(group_a) - 1, "add_line_after"),
                 (len(group_a) + 1 + swap + 1, "swap_line_up"),
                 (len(group_a) + 1 + len(group_b), "join_lines")]
        fix = buffer.copy()
        for row, skill_id in fixes:
            fix.row, fix.col = row, 0
            fix = edits.apply(skill_id, fix)
        if not fix.same_text(edits.Buffer(target)):
            continue
        marks = [repeat + 1, len(mess_a) + swap, len(mess_a) + swap + 1,
                 len(start) - 2, len(start) - 1]
        return {"start": buffer, "target": edits.Buffer(target), "marks": marks, "par": 4,
                "fixes": fixes, "file": kit.file, "syntax": kit.syntax,
                "tasks": ["Delete the repeated %s" % drills.code(group_a[repeat]),
                          "Add the empty line that separates the two blocks",
                          "Put the %s back in order" % kit.what,
                          "Join the line that's broken in two"]}
    raise RuntimeError("could not make a challenge")
