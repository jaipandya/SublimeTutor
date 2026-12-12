"""The coach's core: simulators, exercises, questions, reviews and the flow.

All pure Python, so these run anywhere. tools/live_test.py checks the same
things in the real Sublime Text, with real key presses.
"""
import json
import random
import re
import unittest

from support import repo_path
from tutor import course, drills, edits, flow, keys, leitner, questions, render, store

TABLE = json.load(open(repo_path("source", "shortcuts.json"), encoding="utf-8"))
SKILLS = [s.id for ch in course.CHAPTERS for s in ch.skills]
SEEDS = range(300)


def B(lines, row=0, col=0):
    return edits.Buffer(lines, row, col)


class EditTests(unittest.TestCase):
    """Hand-checked against Sublime Text 4 (build 4215)."""

    def test_add_line_after_keeps_indentation(self):
        self.assertEqual(edits.add_line_after(B(["a", "    b", "c"], 1, 2)),
                         B(["a", "    b", "    ", "c"], 2, 4))

    def test_add_line_before_indents_like_the_line_above(self):
        self.assertEqual(edits.add_line_before(B(["  a", "b"], 1, 1)), B(["  a", "  ", "b"], 1, 2))
        self.assertEqual(edits.add_line_before(B(["a", "b"], 0, 1)), B(["", "a", "b"], 0, 0))

    def test_find_previous_from_inside_a_word_selects_that_word(self):
        # Measured live: Cmd+E with the cursor inside the first "users", then
        # Find previous, selects that "users" rather than wrapping to the last
        b = edits.use_selection_for_find(B(["a users", "users"], 0, 4))
        self.assertEqual(edits.find_prev(b).regions(), [((0, 2), (0, 7))])
        b = edits.use_selection_for_find(edits.find_prev(b))
        self.assertEqual(edits.find_prev(b).regions(), [((1, 0), (1, 5))])

    def test_duplicate_line(self):
        self.assertEqual(edits.duplicate_line(B(["a", "b"], 0, 1)), B(["a", "a", "b"], 1, 1))

    def test_delete_line(self):
        self.assertEqual(edits.delete_line(B(["a", "b", "c"], 1, 1)), B(["a", "c"], 1, 0))
        # The last line: the cursor lands on the empty line after it
        self.assertEqual(edits.delete_line(B(["a", "b"], 1, 1)), B(["a"], 1, 0))

    def test_swap_lines(self):
        self.assertEqual(edits.swap_line_up(B(["a", "b", "c"], 1, 1)), B(["b", "a", "c"], 0, 1))
        self.assertEqual(edits.swap_line_down(B(["a", "b", "c"], 1, 1)), B(["a", "c", "b"], 2, 1))
        self.assertEqual(edits.swap_line_up(B(["a", "b"], 0, 0)), B(["a", "b"], 0, 0))
        # The last line swaps with the empty line at the end of the file
        self.assertEqual(edits.swap_line_down(B(["a", "b"], 1, 0)), B(["a", "", "b"], 2, 0))

    def test_join_lines(self):
        self.assertEqual(edits.join_lines(B(["The quick", "  brown fox"], 0, 2)),
                         B(["The quick brown fox"], 0, 9))
        self.assertEqual(edits.join_lines(B(["a", "b"], 1, 0)), B(["a", "b"], 1, 1))

    def test_buffer_text_round_trip(self):
        b = B(["one", "two"], 1, 2)
        self.assertEqual(b.text(), "one\ntwo\n")
        self.assertTrue(edits.Buffer.from_text(b.text()).same_text(b))

    def test_trailing_spaces_dont_matter(self):
        self.assertTrue(B(["a", "   "]).same_text(B(["a", ""])))


class DrillTests(unittest.TestCase):

    def every_drill(self):
        for track, _, _ in drills.TRACKS:
            for skill_id in drills.GENERATORS:
                for seed in range(120):
                    for level in range(3):
                        yield drills.generate(skill_id, seed, level, track)

    def test_every_drill_is_solved_by_its_shortcut(self):
        for d in self.every_drill():
            if d.skill in edits.OPERATIONS and not d.play and not d.until and \
                    len(d.steps) == 1:
                self.assertTrue(d.solved_by(edits.apply(d.skill, d.start, d.times)), d.start)
            elif not d.target:
                # Scripts: the script's own result passes
                self.assertTrue(d.solved_by(d.expected), (d.skill, d.start))

    def test_no_drill_starts_solved(self):
        for d in self.every_drill():
            if d.skill == "jump_back":
                # It ends where it starts, after going away: the coach passes it
                # only once the jump back itself has run
                continue
            self.assertFalse(d.solved_by(d.start), (d.skill, d.start))

    def test_no_other_shortcut_solves_a_drill(self):
        # Otherwise the coach couldn't tell which shortcut was used
        for d in self.every_drill():
            if d.skill not in edits.OPERATIONS or d.play or len(d.steps) > 1:
                continue
            for other in edits.OPERATIONS:
                if other != d.skill and \
                        edits.OPERATIONS[other] is not edits.OPERATIONS[d.skill]:
                    self.assertFalse(d.solved_by(edits.apply(other, d.start, d.times)),
                                     (d.skill, other, d.start))

    def test_marks_and_cursor_are_on_real_lines(self):
        for d in self.every_drill():
            if d.target or d.play:
                continue
            self.assertTrue(all(0 <= r < len(d.start.lines) for r in d.marks))
            self.assertIn(d.start.selection()[0][0], d.marks)
            self.assertLessEqual(d.start.col, len(d.start.lines[d.start.row]))

    def test_same_seed_same_drill(self):
        a, b = drills.generate("join_lines", 42), drills.generate("join_lines", 42)
        self.assertEqual(a.start, b.start)

    def test_there_is_plenty_of_variety(self):
        for track, _, _ in drills.TRACKS:
            for skill_id in drills.GENERATORS:
                sample = drills.generate(skill_id, 0, 1, track)
                if sample.play or sample.target or len(sample.steps) > 1:
                    continue  # scripted tasks on hand-written snippets
                texts = {drills.generate(skill_id, seed, 1, track).start.text() for seed in SEEDS}
                # Lines in a fixed order, and code blocks, allow fewer variations
                least = 60 if skill_id.startswith("swap") else 120
                if skill_id in ("indent", "unindent", "indent_selection"):
                    least = 12
                if skill_id == "goto_matching_bracket":
                    least = 30
                if skill_id == "wrap_lines":
                    least = 6
                self.assertGreater(len(texts), least, (track, skill_id))

    def test_files_match_the_kind_of_work(self):
        for track in ("python", "web", "ops"):
            files = {drills.generate(s, seed, 0, track).file
                     for s in drills.GENERATORS for seed in range(60)}
            allowed = {k.file for k in drills.KITS + [drills.HTML_KIT] if track in k.tracks}
            allowed |= set(drills.PROJECT) | {"Practice"}
            for group in (drills.RENAMES, drills.SKIPS, drills.ENDINGS, drills.STARTS,
                          drills.BRACKET_BLOCKS):
                allowed |= {item[0] for item in group if track in item[2]}
            allowed |= {item[0] for item in drills.BLOCKS + drills.LONG if track in item[2]}
            self.assertLessEqual(files, allowed, track)
            self.assertGreaterEqual(len(files), 4, track)

    def test_every_kit_line_is_unique_and_tidy(self):
        for kit in drills.KITS:
            parts = [("pool", kit.pool), ("debug", kit.debug)] + \
                [("ordered", seq) for seq in kit.ordered]
            for part, lines in parts:
                self.assertEqual(len(lines), len(set(lines)), (kit.file, part))
                if part == "ordered":
                    self.assertGreaterEqual(len(lines), 4, kit.file)
                for line in lines:
                    self.assertEqual(line, line.strip(), (kit.file, line))
            self.assertIn(kit.syntax, drills.SYNTAX.values())
            if kit.ordered:
                self.assertTrue(kit.what, kit.file)

    def test_tasks_name_the_line(self):
        for skill_id in ("add_line_after", "add_line_before", "duplicate_line"):
            for seed in range(50):
                d = drills.generate(skill_id, seed)
                self.assertIn("`%s`" % d.start.lines[d.start.row], d.task)

    def test_every_chapter_skill_has_a_generator_and_a_simulator(self):
        for skill_id in SKILLS:
            self.assertIn(skill_id, drills.GENERATORS)
            sample = drills.generate(skill_id, 0)
            if not (sample.play or sample.target or len(sample.steps) > 1):
                self.assertIn(skill_id, edits.OPERATIONS)

    def test_wrong_turn_names_the_shortcut_used(self):
        d = drills.generate("duplicate_line", 3)
        wrong = edits.delete_line(d.start)
        self.assertEqual(drills.wrong_turn(d, wrong, SKILLS), "delete_line")

    def test_goto_suggestions_list_only_the_file_or_function_asked_for(self):
        # "app" lists app.py and app.js: a learner typing the suggested letters
        # must land on the right file
        files = sorted(drills.PROJECT)
        symbols = drills._symbols_in(files)
        for track, _, _ in drills.TRACKS:
            for seed in SEEDS:
                for skill_id, names in (("goto_anything", files),
                                        ("goto_symbol_in_project", symbols)):
                    d = drills.generate(skill_id, seed, 0, track)
                    typed = [p[1] for p in d.play if p[0] == "type"][0]
                    listed = [n for n in names if drills._fuzzy(typed, n)]
                    with self.subTest(skill=skill_id, track=track, seed=seed, typed=typed):
                        self.assertTrue(listed == [typed] or len(listed) == 1 or typed in names,
                                        listed)

    def test_changes_are_apart_so_each_is_its_own_change(self):
        # Sublime Text makes one change of lines next to each other: Revert
        # would take both back
        for track, _, _ in drills.TRACKS:
            for seed in SEEDS:
                rows = drills._changed(random.Random(seed), track)[3]
                with self.subTest(track=track, seed=seed):
                    self.assertTrue(all(b - a >= 2 for a, b in zip(rows, rows[1:])), rows)

    def test_an_unchanged_text_is_never_called_a_wrong_turn(self):
        # Opening the Find panel, or moving the cursor, leaves the text as it
        # was: no shortcut can be named from that
        for skill_id in ("find", "use_selection_for_find", "expand_to_line", "goto_line"):
            for seed in SEEDS[:5]:
                d = drills.generate(skill_id, seed)
                moved = d.start.copy()
                moved.sels = [((0, 0), (0, 0))]
                with self.subTest(skill=skill_id, seed=seed):
                    self.assertIsNone(drills.wrong_turn(d, d.start.copy(), SKILLS))
                    self.assertIsNone(drills.wrong_turn(d, moved, SKILLS))

    def test_tracks_are_offered_in_order(self):
        self.assertEqual([t[0] for t in drills.TRACKS], ["python", "web", "ops", "mix"])


class QuestionTests(unittest.TestCase):

    def every_question(self, fmt):
        for platform in keys.PLATFORMS:
            shortcuts = keys.Shortcuts(TABLE, platform)
            for skill_id in SKILLS:
                if fmt not in course.formats(skill_id):
                    continue
                for seed in range(40):
                    track = drills.TRACKS[seed % 4][0]
                    yield platform, questions.make(questions.item_id(skill_id, fmt), shortcuts,
                                                   SKILLS, seed, track)

    def test_keys_questions_have_exactly_one_right_answer(self):
        for platform, q in self.every_question("keys"):
            shortcuts = keys.Shortcuts(TABLE, platform)
            mine = keys.normalize_keys(shortcuts.keys(q.skill))
            right = [i for i, c in enumerate(q.choices)
                     if keys.normalize_keys(shortcuts.keys(c["skill"])) == mine]
            self.assertEqual(right, [q.correct], (platform, q.skill))
            self.assertEqual(len(q.choices), 4)
            shown = [tuple(map(tuple, c["caps"])) for c in q.choices]
            self.assertEqual(len(set(shown)), 4, (platform, q.skill, shown))

    def test_action_questions_have_exactly_one_right_answer(self):
        for platform, q in self.every_question("action"):
            titles = [c["text"] for c in q.choices]
            self.assertEqual(len(set(titles)), 4)
            self.assertEqual(q.choices[q.correct]["skill"], q.skill)

    def test_predict_questions_have_four_different_results(self):
        for platform, q in self.every_question("predict"):
            results = [tuple(c["lines"]) for c in q.choices]
            self.assertEqual(len(set(results)), 4)
            self.assertEqual(results[q.correct], edits.apply(q.skill, q.before).normalized())

    def test_do_questions_are_drills(self):
        for platform, q in self.every_question("do"):
            self.assertEqual(q.drill.skill, q.skill)

    def test_right_answer_moves_around(self):
        positions = {q.correct for _, q in self.every_question("keys")}
        self.assertEqual(positions, {0, 1, 2, 3})

    def test_chapter_quiz_covers_every_skill_twice_and_interleaves(self):
        ch = course.CHAPTERS[0]
        for seed in SEEDS:
            items = questions.chapter_items(ch, random.Random(seed))
            skills = [questions.split_item(i)[0] for i in items]
            for s in ch.skills:
                self.assertEqual(skills.count(s.id), 2)
                self.assertIn(questions.item_id(s.id, "do"), items)
            for a, b in zip(skills, skills[1:]):
                self.assertNotEqual(a, b, items)


class LeitnerTests(unittest.TestCase):

    def test_right_moves_up_wrong_goes_back(self):
        p = store.fresh()
        leitner.record(p, "x.do", True, 0, 100)
        leitner.record(p, "x.do", True, 0, 100)
        self.assertEqual(p["leitner"]["x.do"]["box"], 3)
        leitner.record(p, "x.do", False, 0, 100)
        self.assertEqual(p["leitner"]["x.do"]["box"], 1)

    def test_due_by_days_or_chapters(self):
        p = store.fresh()
        leitner.record(p, "a.do", True, 0, 100)   # box 2: 3 days or 2 chapters
        self.assertEqual(leitner.due(p, 0, 102), [])
        self.assertEqual(leitner.due(p, 0, 103), ["a.do"])
        self.assertEqual(leitner.due(p, 2, 100), ["a.do"])

    def test_learnt_items_stop_coming_back(self):
        p = store.fresh()
        for _ in range(5):
            leitner.record(p, "a.do", True, 0, 100)
        self.assertEqual(leitner.due(p, 50, 1000), [])

    def test_sure_but_wrong_comes_first(self):
        p = store.fresh()
        leitner.record(p, "a.do", False, 0, 100)
        leitner.record(p, "b.do", False, 0, 100, confident=True)
        self.assertEqual(leitner.due(p, 1, 101), ["b.do", "a.do"])

    def test_warmup_skips_this_chapters_skills_and_mixes_topics(self):
        p = store.fresh()
        for item in ("a.do", "a.keys", "b.do", "c.do"):
            leitner.record(p, item, False, 0, 100)
        self.assertEqual(leitner.warmup(p, 1, 101, {"c"}), ["a.do", "b.do"])


class StoreTests(unittest.TestCase):

    def test_round_trip(self):
        p = store.fresh()
        leitner.record(p, "a.do", True, 0, 100)
        p["best"]["a"] = 1.5
        again, ok = store.loads(store.dumps(p))
        self.assertTrue(ok)
        self.assertEqual(again, p)

    def test_damaged_files_start_fresh(self):
        for text in ("{", "[]", "null", '"x"', '{"chapters_done": -1, "leitner": {"a": {"box": 9}}}'):
            progress, ok = store.loads(text)
            self.assertEqual(progress["leitner"], {})
            self.assertEqual(progress["chapters_done"], 0)

    def test_empty_file_is_fine(self):
        self.assertEqual(store.loads(""), (store.fresh(), True))


class Player:
    """Plays the coach the way the plugin does: effects in, commands out."""

    def __init__(self, platform="osx", progress=None, seed=1, day=740000, track="mix",
                 forgiving=False):
        self.sc = keys.Shortcuts(TABLE, platform)
        self.time = [0.0]
        if progress is None:
            progress = store.fresh()
            progress["track"] = track
        self.coach = flow.Coach(progress, self.sc, day, seed=seed,
                                clock=lambda: self.time[0], forgiving=forgiving)
        self.buf = None
        self.phases = []
        self.hold, self.held = False, []  # hold "later" actions, to see the screen before
        self.flush()

    def flush(self):
        while True:
            effects = self.coach.take_effects()
            if not effects:
                return
            for e in effects:
                if e["do"] == "load":
                    self.buf = e["buffer"].copy()
                elif e["do"] == "later":
                    if self.hold:
                        self.held.append(e["action"])
                    else:
                        self.coach.action(e["action"])
                elif e["do"] == "phase":
                    self.phases.append(e["value"])

    def release(self):
        """Run the held "later" actions."""
        self.hold, held, self.held = False, self.held, []
        for action in held:
            self.coach.action(action)
        self.flush()

    def finish_steps(self):
        """Do every exercise of the chapter's steps, learn and recall, in order."""
        c = self.coach
        while c.screen == "step":
            if c.rep_done:
                self.act("next")
            else:
                self.solve(c.drill)

    def act(self, name, arg=None):
        self.coach.action(name, arg)
        self.flush()

    def press(self, skill_id, times=1, keyed=True):
        cmd, args = self.sc.command(skill_id)
        for _ in range(times):
            self.buf = edits.apply(skill_id, self.buf)
        self.time[0] += 1.25
        self.coach.changed(self.buf, self.coach.commands +
                           [{"command": cmd, "args": args, "keyed": keyed}] * times)
        feedback = self.coach.feedback
        self.flush()
        return feedback

    def solve(self, drill):
        """Do an exercise the way the learner would, whatever its kind."""
        names = [step[1] for step in (drill.play or drill.steps) if step[0] == "skill"]
        commands = [dict(zip(("command", "args"), self.sc.command(n)), keyed=True)
                    for n in names if self.sc.keys(n) or self.sc.spec(n)]
        window = None
        if isinstance(drill.target, dict):
            window = dict(drill.target)
        elif drill.target:
            window = {"file": drill.target[0], "row": drill.target[1]}
        if drill.kind in ("edit", "select", "move") and len(drill.steps) == 1 and \
                not drill.play and not drill.until:
            return self.press(drill.skill, drill.times)
        self.buf = drill.expected.copy()
        if window and window.get("row") is not None and window.get("file") is None:
            self.buf.cursor(window["row"], 0)
        self.time[0] += 1.25
        self.coach.changed(self.buf, self.coach.commands + commands, window)
        feedback = self.coach.feedback
        self.flush()
        return feedback

    def type_by_hand(self, buffer):
        self.buf = buffer
        self.coach.changed(buffer, self.coach.commands + [{"command": "insert", "args": {}}])
        feedback = self.coach.feedback
        self.flush()
        return feedback

    def play_chapter(self, answer=lambda q: q.correct, chapter="lines"):
        c = self.coach
        self.act("chapter", chapter)
        self.act("next")
        while c.screen == "warmup":
            self.answer(answer)
        self.finish_steps()
        while c.screen == "quiz":
            self.answer(answer)
        if c.screen == "speed":
            while c.screen == "speed":
                self.solve(c.question.drill)
            return
        for row, skill_id in c.challenge["fixes"]:
            self.buf.row, self.buf.col = row, 0
            self.press(skill_id)
        self.act("next")

    def answer(self, choose):
        q = self.coach.question
        if q.format == "do":
            self.solve(q.drill)
        else:
            self.act("answer", choose(q))
        self.act("next")


class FlowTests(unittest.TestCase):

    def start_first_step(self, forgiving):
        p = Player(platform="windows")
        p.coach.forgiving = forgiving
        p.act("chapter", "lines")
        p.act("next")
        self.assertEqual(p.coach.screen, "step")
        return p

    def test_where_untried_a_right_result_counts_however_it_was_made(self):
        # Windows hasn't been played with real key presses: the right text,
        # even with no command heard, passes, and the keys aren't questioned
        p = self.start_first_step(forgiving=True)
        typed = [{"command": "insert", "args": {"characters": "x"}, "keyed": None}]
        p.coach.changed(p.coach.drill.expected.copy(), typed)
        self.assertTrue(p.coach.rep_done)
        self.assertIsNone(p.coach.feedback["keyed"])
        self.assertEqual(p.coach.progress["stats"]["other"], 0)

    def test_where_untried_nothing_passes_before_something_is_done(self):
        # Jump back starts where it ends: forgiving must still wait for keys.
        # Every exercise of every chapter, as loaded, with nothing done yet
        checked = 0
        for ch in course.CHAPTERS:
            p = Player(platform="windows", forgiving=True, track="python")
            p.act("chapter", ch.id)
            p.act("next")
            while p.coach.screen == "warmup":
                p.answer(lambda q: q.correct)
            while p.coach.screen == "step":
                drill = p.coach.drill
                start = drill.start.copy()
                window = {"file": None, "row": start.sels[0][1][0]}
                p.coach.changed(start, [], window)
                with self.subTest(chapter=ch.id, skill=drill.skill):
                    self.assertFalse(p.coach.rep_done)
                checked += 1
                p.solve(drill)
                if p.coach.screen == "step" and p.coach.rep_done:
                    p.act("next")
        # Every exercise: learn and recall, two for each shortcut
        self.assertEqual(checked, sum(2 * len(ch.skills) for ch in course.CHAPTERS))

    def test_where_untried_every_chapter_can_be_played(self):
        for ch in course.CHAPTERS:
            p = Player(platform="windows", forgiving=True)
            p.play_chapter(chapter=ch.id)
            with self.subTest(chapter=ch.id):
                self.assertIn(p.coach.screen, ("summary", "speed"))

    def test_elsewhere_a_right_result_without_the_shortcut_is_by_hand(self):
        p = self.start_first_step(forgiving=False)
        p.coach.changed(p.coach.drill.expected.copy(), [])
        self.assertFalse(p.coach.rep_done)
        self.assertEqual(p.coach.feedback["kind"], "hand")

    def test_where_untried_a_wrong_turn_says_how_to_move_on(self):
        p = self.start_first_step(forgiving=True)
        wrong = p.coach.drill.start.copy()
        wrong.lines = ["something else"] + wrong.lines
        p.coach.changed(wrong, [])
        html = render.render(p.coach)
        self.assertIn("tried on Windows", html)
        self.assertIn("subl:sublime_tutor_action", html)

    def test_finishing_the_last_chapter_finishes_the_course(self):
        p = Player()
        for ch in course.CHAPTERS:
            p.play_chapter(chapter=ch.id)
            while p.coach.screen == "speed":
                p.solve(p.coach.question.drill)
            last = render.render(p.coach)
            with self.subTest(chapter=ch.id):
                self.assertEqual("whole course" in last, ch is course.CHAPTERS[-1])
            p.act("next")

    def test_report_a_problem_names_the_shortcut(self):
        p = self.start_first_step(forgiving=False)
        p.coach.action("report")
        effects = [e for e in p.coach.take_effects() if e["do"] == "report"]
        self.assertEqual(effects[0]["skill"], p.coach.skill.id)
        self.assertEqual(effects[0]["chapter"], "lines")
        self.assertIn("Report a problem", render.render(p.coach))

    def test_a_whole_chapter_on_every_platform(self):
        for platform in keys.PLATFORMS:
            with self.subTest(platform=platform):
                p = Player(platform)
                p.play_chapter()
                c = p.coach
                self.assertEqual(c.screen, "summary")
                record = c.progress["chapters"]["lines"]
                self.assertEqual((record["right"], record["asked"]), (14, 14))
                self.assertEqual(c.progress["chapters_done"], 1)
                # Learn and recall each of the 7, and the quiz's 7 "do" questions
                self.assertEqual(c.progress["stats"]["keyboard"], 14 + 7)
                self.assertEqual(len(c.progress["leitner"]), 28)
                self.assertIsNone(c.progress["resume"])
                p.act("next")
                self.assertEqual(c.screen, "home")

    def test_every_chapter_plays_through(self):
        for ch in course.CHAPTERS:
            for platform in keys.PLATFORMS:
                with self.subTest(chapter=ch.id, platform=platform):
                    p = Player(platform, track=drills.TRACKS[ch.number % 4][0])
                    p.play_chapter(chapter=ch.id)
                    c = p.coach
                    self.assertEqual(c.screen, "summary")
                    record = c.progress["chapters"][ch.id]
                    self.assertEqual(record["right"], record["asked"])
                    self.assertEqual(record["asked"], 2 * len(ch.skills))
                    if ch.challenge == "speed":
                        self.assertEqual(record["best_round"], c.round_seconds)

    def test_continue_goes_to_the_next_chapter(self):
        p = Player()
        p.play_chapter()
        p.act("next")
        p.act("continue")
        self.assertEqual(p.coach.chapter.id, course.CHAPTERS[1].id)

    def test_wrong_answers_only_from_chapters_reached(self):
        p = Player()
        p.act("chapter", "lines")
        chapter_one = {s.id for s in course.CHAPTERS[0].skills}
        self.assertEqual(set(p.coach._pool()), chapter_one)

    def test_first_start_asks_what_you_work_on(self):
        p = Player(progress=store.fresh())
        self.assertEqual(p.coach.screen, "welcome")
        self.assertEqual(p.phases[-1], "answer")
        p.act("answer", 2)
        self.assertEqual(p.coach.progress["track"], "ops")
        self.assertEqual(p.coach.screen, "home")
        p.act("track")
        self.assertEqual(p.coach.screen, "welcome")
        p.act("answer", 0)
        self.assertEqual(p.coach.track, "python")

    def test_exercises_come_from_your_kind_of_work(self):
        p = Player(track="ops")
        p.act("chapter", "lines")
        p.act("next")
        ops_files = {k.file for k in drills.KITS if "ops" in k.tracks}
        for _ in range(3):
            self.assertIn(p.coach.drill.file, ops_files)
            p.press(p.coach.drill.skill, p.coach.drill.times)

    def test_learn_each_shortcut_then_recall_it_after_another(self):
        # Learn A, learn B, recall A, learn C, recall B ... recall the last
        self.assertEqual(flow.Coach.plan_for(3), [(0, "learn"), (1, "learn"), (0, "recall"),
                                                  (2, "learn"), (1, "recall"), (2, "recall")])
        for n in range(1, 15):
            plan = flow.Coach.plan_for(n)
            self.assertEqual(sorted(plan), sorted([(i, k) for i in range(n)
                                                   for k in ("learn", "recall")]))
            for i in range(n):
                learnt, recalled = plan.index((i, "learn")), plan.index((i, "recall"))
                self.assertGreaterEqual(recalled - learnt, 2 if n > 1 else 1)
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        c = p.coach
        seen = []
        while c.screen == "step":
            seen.append((c.step_index, c.kind, c.keys_visible()))
            p.press(c.drill.skill, c.drill.times)
            if c.screen == "step" and c.rep_done:
                self.assertEqual(c.kind, "learn")
                self.assertTrue(c.keys_visible())
                p.act("next")
        self.assertEqual([(i, k) for i, k, _ in seen], flow.Coach.plan_for(7))
        self.assertEqual([v for _, k, v in seen], [k == "learn" for _, k, _ in seen])
        self.assertEqual(c.screen, "quiz")

    def test_a_recall_with_help_comes_back_until_done_from_memory(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        c = p.coach
        while (c.step_index, c.kind) != (0, "recall"):
            if c.rep_done:
                p.act("next")
            else:
                p.press(c.drill.skill, c.drill.times)
        before = len(c.steps["plan"])
        p.act("hint")
        p.press(c.drill.skill, c.drill.times)
        self.assertEqual(len(c.steps["plan"]), before + 1)
        self.assertNotIn("add_line_after", c.steps["recalled"])
        item = questions.item_id("add_line_after", "do")
        self.assertEqual(c.progress["leitner"][item]["box"], 1)
        # It comes back, and from memory this time it counts
        while (c.step_index, c.kind) != (0, "recall"):
            if c.rep_done:
                p.act("next")
            else:
                p.press(c.drill.skill, c.drill.times)
        p.press(c.drill.skill, c.drill.times)
        self.assertIn("add_line_after", c.steps["recalled"])
        self.assertEqual(c.progress["leitner"][item]["box"], 2)

    def test_skipping_a_new_shortcut_skips_its_recall(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        p.act("skip")
        self.assertNotIn((0, "recall"), p.coach.steps["plan"][p.coach.steps["position"]:])

    def test_every_exercise_is_new_text(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        texts = []
        for _ in range(3):
            texts.append(p.buf.text())
            p.press(p.coach.drill.skill, p.coach.drill.times)
            if p.coach.rep_done:
                p.act("next")
        self.assertEqual(len(set(texts)), 3)

    def test_by_hand_is_noticed(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        d = p.coach.drill
        fb = p.type_by_hand(d.expected.copy())
        self.assertEqual(fb["kind"], "hand")
        self.assertFalse(p.coach.rep_done)

    def test_wrong_shortcut_is_named(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        fb = p.press("duplicate_line")
        self.assertEqual(fb, {"kind": "wrong", "skill": "duplicate_line"})

    def test_two_presses_needed_says_keep_going(self):
        for seed in range(200):
            d = drills.generate("swap_line_up", seed, level=2)
            if d.times == 2:
                break
        p = Player()
        p.coach.chapter = course.CHAPTERS[0]
        p.coach.screen = "step"
        p.coach.drill, p.coach.rep_done, p.coach.skill = d, False, course.CHAPTERS[0].skills[4]
        p.buf = d.start.copy()
        fb = p.press("swap_line_up")
        self.assertEqual(fb, {"kind": "progress", "left": 1})

    def test_a_hint_counts_as_not_from_memory(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        c = p.coach
        p.finish_steps()
        while c.question.format != "do":
            p.answer(lambda q: q.correct)
        item = c.question.item
        p.act("hint")
        p.press(c.question.drill.skill, c.question.drill.times)
        self.assertFalse(c.answered["correct"])
        self.assertEqual(c.progress["leitner"][item]["box"], 1)

    def test_wrong_answers_come_back_first(self):
        p = Player()
        p.play_chapter(answer=lambda q: (q.correct + 1) % len(q.choices))
        due = leitner.due(p.coach.progress, 1, 740001)
        wrong = [i for i, ok in p.coach.runner["results"] if not ok]
        self.assertTrue(wrong)
        self.assertEqual(set(due[:len(wrong)]), set(wrong))

    def test_next_chapter_warmup_and_review(self):
        p = Player()
        p.play_chapter()
        p.act("next")
        p.coach.day += 1
        p.act("review")
        self.assertEqual(p.coach.screen, "review")
        while p.coach.screen == "review":
            for _ in range(len(p.coach.runner["items"])):
                p.answer(lambda q: q.correct)
            self.assertEqual(p.coach.screen, "review_done")
            p.act("next")
            p.act("review")
        self.assertEqual(p.coach.screen, "nothing_due")
        self.assertEqual(leitner.due(p.coach.progress, 1, p.coach.day), [])

    def test_nothing_due(self):
        p = Player()
        p.act("review")
        self.assertEqual(p.coach.screen, "nothing_due")

    def test_practice_never_runs_out(self):
        p = Player()
        p.act("practice")
        self.assertEqual(p.coach.screen, "nothing_learnt")
        p.play_chapter()
        p.act("next")
        p.act("practice")
        for _ in range(flow.PRACTICE_SIZE + 3):
            self.assertEqual(p.coach.screen, "practice")
            p.answer(lambda q: q.correct)

    def test_resume_where_you_left_off(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        for _ in range(2):
            p.press(p.coach.drill.skill, p.coach.drill.times)
            p.act("next")
        self.assertEqual((p.coach.step_index, p.coach.kind), (0, "recall"))
        saved = store.loads(store.dumps(p.coach.progress))[0]
        again = Player(progress=saved, seed=9)
        again.act("continue")
        c = again.coach
        self.assertEqual((c.screen, c.step_index, c.kind, c.steps["position"]),
                         ("step", 0, "recall", 2))

    def test_personal_best(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        first = p.press(p.coach.drill.skill, p.coach.drill.times)
        self.assertEqual((first["seconds"], first["best"]), (1.2, False))
        p.act("next")
        p.press(p.coach.drill.skill, p.coach.drill.times)   # the next shortcut
        p.act("next")
        p.time[0] -= 1.0  # recalling the first one is faster
        second = p.press(p.coach.drill.skill, p.coach.drill.times)
        self.assertTrue(second["best"])

    def test_skip_and_home_always_work(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        for _ in range(7):
            p.act("skip")
        self.assertEqual(p.coach.screen, "quiz")
        for _ in range(14):
            p.act("skip")
        self.assertEqual(p.coach.screen, "challenge")
        p.act("skip")
        self.assertEqual(p.coach.screen, "summary")
        p.act("home")
        self.assertEqual(p.coach.screen, "home")

    def test_challenges_are_solvable(self):
        for seed in SEEDS:
            ch = flow.make_challenge(random.Random(seed), drills.TRACKS[seed % 4][0])
            b = ch["start"].copy()
            self.assertFalse(b.same_text(ch["target"]))
            for row, skill_id in ch["fixes"]:
                b.row, b.col = row, 0
                b = edits.apply(skill_id, b)
            self.assertTrue(b.same_text(ch["target"]))


class RenderTests(unittest.TestCase):

    _screens = {}

    def screens(self, platform):
        """Every screen the coach can show, in every chapter, rendered."""
        if platform in self._screens:
            return self._screens[platform]
        welcome = Player(platform, progress=store.fresh())
        p = Player(platform)
        c = p.coach
        out = [("welcome", render.render(welcome.coach)), ("home", render.render(c))]
        for ch in course.CHAPTERS:
            name = ch.id
            p.act("chapter", ch.id)
            out.append(("%s intro" % name, render.render(c)))
            p.act("next")
            while c.screen == "warmup":
                out.append(("%s warmup %s" % (name, c.question.format), render.render(c)))
                p.answer(lambda q: q.correct)
            while c.screen == "step":
                n = c.exercise_count()[0]
                out.append(("%s exercise %d %s" % (name, n, c.kind), render.render(c)))
                if c.kind == "recall" and n == 3:
                    # Help on a recall: the memory hook, then the keys
                    p.act("hook")
                    out.append(("%s exercise %d hook" % (name, n), render.render(c)))
                    p.act("hint")
                    out.append(("%s exercise %d keys" % (name, n), render.render(c)))
                p.hold = True
                p.solve(c.drill)
                out.append(("%s exercise %d done" % (name, n), render.render(c)))
                p.release()
                if c.screen == "step" and c.rep_done:
                    p.act("next")
            while c.screen == "quiz":
                out.append(("%s quiz %s" % (name, c.question.format), render.render(c)))
                p.answer(lambda q: q.correct)
            if c.screen == "speed":
                while c.screen == "speed":
                    out.append(("%s speed" % name, render.render(c)))
                    p.solve(c.question.drill)
            else:
                out.append(("%s challenge" % name, render.render(c)))
                for row, skill_id in c.challenge["fixes"]:
                    p.buf.row, p.buf.col = row, 0
                    p.press(skill_id)
                out.append(("%s challenge done" % name, render.render(c)))
                p.act("next")
            out.append(("%s summary" % name, render.render(c)))
            p.act("next")
            out.append(("%s home after" % name, render.render(c)))
            p.coach.day += 1
        self._screens[platform] = out
        return out

    def test_every_screen_renders_on_every_platform(self):
        for platform in keys.PLATFORMS:
            for name, html in self.screens(platform):
                with self.subTest(platform=platform, screen=name):
                    self.assertEqual(html.count("<div"), html.count("</div>"))
                    self.assertEqual(html.count("<span"), html.count("</span>"))
                    # Code from the exercises may hold anything, braces included
                    prose = re.sub(r'<(span|div) class="code-(inline|line)">.*?</\1>', "", html,
                                   flags=re.S)
                    text = re.sub(r"<style>.*?</style>|<[^>]+>", "", prose, flags=re.S)
                    self.assertNotIn("None", text)
                    self.assertNotIn("{", text)
                    self.assertNotIn("&#", html)

    def test_keys_are_the_platforms(self):
        mac = "".join(h for _, h in self.screens("osx"))
        win = "".join(h for _, h in self.screens("windows"))
        self.assertIn("⌘ Cmd", mac)
        self.assertNotIn("Cmd", win)
        self.assertIn("Ctrl", win)

    def test_links_run_the_coach(self):
        for _, html in self.screens("linux"):
            for href in re.findall(r"href='([^']*)'", html):
                command, args = href.replace("&quot;", '"').split(" ", 1)
                self.assertEqual(command, "subl:sublime_tutor_action")
                name = json.loads(args)["name"]
                self.assertTrue(hasattr(flow.Coach, "_act_" + name), name)

    def test_pictures_are_drawn_by_the_simulator(self):
        for skill_id in SKILLS:
            if skill_id not in render.PICTURES and skill_id not in render.SELECTION_PICTURES:
                self.assertEqual(render.picture(skill_id), "")
                continue
            if skill_id in render.SELECTION_PICTURES:
                self.assertIn('class="code"', render.picture(skill_id))
                continue
            html = render.picture(skill_id)
            after = edits.apply(skill_id, render.picture_buffer(skill_id))
            for line in after.lines:
                if line:
                    self.assertIn(render.esc(line).replace(" ", "&nbsp;"), html)

    def test_stylesheet_uses_selectors_minihtml_supports(self):
        # A compound class followed by a descendant (".a.b .c") is ignored
        for rule in re.findall(r"^([^{]+)\{", render.STYLESHEET, re.M):
            for selector in rule.split(","):
                parts = selector.split()
                for part in parts[:-1]:
                    self.assertLessEqual(part.count("."), 1, selector)

    def test_screens_use_only_the_design_system(self):
        # No one-off styles: every class comes from the stylesheet
        defined = set(re.findall(r"\.([a-z][a-z0-9-]*)", render.STYLESHEET))
        for platform in keys.PLATFORMS:
            for name, html in self.screens(platform):
                with self.subTest(platform=platform, screen=name):
                    body = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
                    self.assertNotIn("style=", body)
                    used = set()
                    for classes in re.findall(r'class="([^"]*)"', body):
                        used.update(classes.split())
                    self.assertLessEqual(used, defined, used - defined)

    def test_inline_code(self):
        self.assertEqual(render.rich("Delete `a < b` now"),
                         'Delete <span class="code-inline">a&nbsp;&lt;&nbsp;b</span> now')

    def test_placeholders(self):
        p = Player()
        for phase in ("answer", "next", "doing"):
            self.assertIn("<body", render.placeholder(p.coach, phase))


class CourseTests(unittest.TestCase):

    def test_every_shortcut_is_taught_planned_or_left_out_on_purpose(self):
        taught = set(SKILLS) | {a for ch in course.CHAPTERS for s in ch.skills
                                for a in s.alternates}
        planned = {k for keys_ in course.PLANNED.values() for k in keys_}
        left_out = set(course.NOT_TAUGHT)
        names = {n for n in TABLE["keys"] if not n.startswith("_")}
        self.assertEqual(names - taught - planned - left_out, set())
        self.assertEqual(taught & planned, set())
        self.assertLessEqual(planned | left_out, names)

    def test_every_skill_is_in_one_chapter(self):
        self.assertEqual(len(SKILLS), len(set(SKILLS)))

    def test_every_skill_is_in_the_shortcut_table_on_every_platform(self):
        for platform in keys.PLATFORMS:
            sc = keys.Shortcuts(TABLE, platform)
            for skill_id in SKILLS:
                self.assertTrue(sc.keys(skill_id), (platform, skill_id))

    def test_words_end_properly(self):
        for ch in course.CHAPTERS:
            for s in ch.skills:
                for field in ("action", "why", "habit", "hint"):
                    text = s.hint_for("osx") if field == "hint" else getattr(s, field)
                    with self.subTest(skill=s.id, field=field):
                        self.assertTrue(text[0].isupper() or text[0].isdigit(), text)
                        self.assertTrue(text.endswith("."), text)

    def test_hints_dont_give_the_keys_away(self):
        # A hint is a memory hook; "Show the keys" is the way to see them
        for ch in course.CHAPTERS:
            for s in ch.skills:
                for platform in keys.PLATFORMS:
                    text = keys.Shortcuts(TABLE, platform).text(s.id)
                    self.assertNotIn(text, s.hint_for(platform))


if __name__ == "__main__":
    unittest.main()
