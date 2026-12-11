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
        for skill_id in drills.GENERATORS:
            for seed in SEEDS:
                for level in range(3):
                    yield drills.generate(skill_id, seed, level)

    def test_every_drill_is_solved_by_its_shortcut(self):
        for d in self.every_drill():
            self.assertTrue(d.solved_by(edits.apply(d.skill, d.start, d.times)), d.start)

    def test_no_drill_starts_solved(self):
        for d in self.every_drill():
            self.assertFalse(d.start.same_text(d.expected), (d.skill, d.start))

    def test_no_other_shortcut_solves_a_drill(self):
        # Otherwise the coach couldn't tell which shortcut was used
        for d in self.every_drill():
            for other in drills.GENERATORS:
                if other != d.skill:
                    self.assertFalse(d.solved_by(edits.apply(other, d.start, d.times)),
                                     (d.skill, other, d.start))

    def test_marks_and_cursor_are_on_real_lines(self):
        for d in self.every_drill():
            self.assertTrue(all(0 <= r < len(d.start.lines) for r in d.marks))
            self.assertIn(d.start.row, d.marks)
            self.assertLessEqual(d.start.col, len(d.start.lines[d.start.row]))

    def test_same_seed_same_drill(self):
        a, b = drills.generate("join_lines", 42), drills.generate("join_lines", 42)
        self.assertEqual(a.start, b.start)

    def test_there_is_plenty_of_variety(self):
        for skill_id in drills.GENERATORS:
            texts = {drills.generate(skill_id, seed).start.text() for seed in SEEDS}
            self.assertGreater(len(texts), 150, skill_id)

    def test_every_chapter_skill_has_a_generator_and_a_simulator(self):
        for skill_id in SKILLS:
            self.assertIn(skill_id, drills.GENERATORS)
            self.assertIn(skill_id, edits.OPERATIONS)

    def test_wrong_turn_names_the_shortcut_used(self):
        d = drills.generate("duplicate_line", 3)
        wrong = edits.delete_line(d.start)
        self.assertEqual(drills.wrong_turn(d, wrong, SKILLS), "delete_line")


class QuestionTests(unittest.TestCase):

    def every_question(self, fmt):
        for platform in keys.PLATFORMS:
            shortcuts = keys.Shortcuts(TABLE, platform)
            for skill_id in SKILLS:
                for seed in range(60):
                    yield platform, questions.make(questions.item_id(skill_id, fmt), shortcuts,
                                                   SKILLS, seed)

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

    def __init__(self, platform="osx", progress=None, seed=1, day=740000):
        self.sc = keys.Shortcuts(TABLE, platform)
        self.time = [0.0]
        self.coach = flow.Coach(progress or store.fresh(), self.sc, day, seed=seed,
                                clock=lambda: self.time[0])
        self.buf = None
        self.phases = []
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
                    self.coach.action(e["action"])
                elif e["do"] == "phase":
                    self.phases.append(e["value"])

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

    def type_by_hand(self, buffer):
        self.buf = buffer
        self.coach.changed(buffer, self.coach.commands + [{"command": "insert", "args": {}}])
        feedback = self.coach.feedback
        self.flush()
        return feedback

    def play_chapter(self, answer=lambda q: q.correct):
        c = self.coach
        self.act("chapter", "lines")
        self.act("next")
        while c.screen == "warmup":
            self.answer(answer)
        while c.screen == "step":
            while not c.step_done:
                self.press(c.drill.skill, c.drill.times)
            self.act("next")
        while c.screen == "quiz":
            self.answer(answer)
        for row, skill_id in c.challenge["fixes"]:
            self.buf.row, self.buf.col = row, 0
            self.press(skill_id)
        self.act("next")

    def answer(self, choose):
        q = self.coach.question
        if q.format == "do":
            self.press(q.drill.skill, q.drill.times)
        else:
            self.act("answer", choose(q))
        self.act("next")


class FlowTests(unittest.TestCase):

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
                self.assertEqual(c.progress["stats"]["keyboard"], 21 + 7)
                self.assertEqual(len(c.progress["leitner"]), 28)
                self.assertIsNone(c.progress["resume"])
                p.act("next")
                self.assertEqual(c.screen, "home")

    def test_three_exercises_per_step_with_fading_keys(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        c = p.coach
        seen = []
        for rep in range(3):
            self.assertEqual(c.rep, rep)
            seen.append(c.keys_visible())
            p.press(c.drill.skill, c.drill.times)
        self.assertEqual(seen, [True, True, False])
        self.assertTrue(c.step_done)
        self.assertTrue(c.keys_visible())

    def test_every_exercise_is_new_text(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        texts = []
        for _ in range(3):
            texts.append(p.buf.text())
            p.press(p.coach.drill.skill, p.coach.drill.times)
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
        while c.screen == "step":
            while not c.step_done:
                p.press(c.drill.skill, c.drill.times)
            p.act("next")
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
            while not p.coach.step_done:
                p.press(p.coach.drill.skill, p.coach.drill.times)
            p.act("next")
        saved = store.loads(store.dumps(p.coach.progress))[0]
        again = Player(progress=saved, seed=9)
        again.act("continue")
        self.assertEqual((again.coach.screen, again.coach.step_index), ("step", 2))

    def test_personal_best(self):
        p = Player()
        p.act("chapter", "lines")
        p.act("next")
        first = p.press(p.coach.drill.skill, p.coach.drill.times)
        self.assertEqual((first["seconds"], first["best"]), (1.2, False))
        p.time[0] -= 1.0  # the next one is faster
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
            ch = flow.make_challenge(random.Random(seed))
            b = ch["start"].copy()
            self.assertFalse(b.same_text(ch["target"]))
            for row, skill_id in ch["fixes"]:
                b.row, b.col = row, 0
                b = edits.apply(skill_id, b)
            self.assertTrue(b.same_text(ch["target"]))


class RenderTests(unittest.TestCase):

    def screens(self, platform):
        """Every screen the coach can show, rendered."""
        p = Player(platform)
        c = p.coach
        out = [("home", render.render(c))]
        p.act("chapter", "lines")
        out.append(("intro", render.render(c)))
        p.act("next")
        for i in range(7):
            out.append(("step %d" % i, render.render(c)))
            for _ in range(3):
                p.press(c.drill.skill, c.drill.times)
                out.append(("step %d done" % i, render.render(c)))
            p.act("next")
        while c.screen == "quiz":
            out.append(("quiz " + c.question.format, render.render(c)))
            p.answer(lambda q: q.correct)
        out.append(("challenge", render.render(c)))
        for row, skill_id in c.challenge["fixes"]:
            p.buf.row, p.buf.col = row, 0
            p.press(skill_id)
        out.append(("challenge done", render.render(c)))
        p.act("next")
        out.append(("summary", render.render(c)))
        p.act("next")
        out.append(("home after", render.render(c)))
        return out

    def test_every_screen_renders_on_every_platform(self):
        for platform in keys.PLATFORMS:
            for name, html in self.screens(platform):
                with self.subTest(platform=platform, screen=name):
                    self.assertEqual(html.count("<div"), html.count("</div>"))
                    self.assertEqual(html.count("<span"), html.count("</span>"))
                    text = re.sub(r"<style>.*?</style>|<[^>]+>", "", html, flags=re.S)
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
            html = render.picture(skill_id)
            after = edits.apply(skill_id, edits.Buffer(render.PICTURE, 1, 1))
            for line in after.lines:
                if line:
                    self.assertIn(line.replace(" ", "&nbsp;"), html)

    def test_placeholders(self):
        p = Player()
        for phase in ("answer", "next", "doing"):
            self.assertIn("<body", render.placeholder(p.coach, phase))


class CourseTests(unittest.TestCase):

    def test_every_skill_is_in_the_shortcut_table_on_every_platform(self):
        for platform in keys.PLATFORMS:
            sc = keys.Shortcuts(TABLE, platform)
            for skill_id in SKILLS:
                self.assertTrue(sc.keys(skill_id), (platform, skill_id))

    def test_words_end_properly(self):
        for ch in course.CHAPTERS:
            for s in ch.skills:
                for field in ("action", "why", "habit", "hint"):
                    text = getattr(s, field)
                    with self.subTest(skill=s.id, field=field):
                        self.assertTrue(text[0].isupper(), text)
                        self.assertTrue(text.endswith("."), text)

    def test_hints_dont_give_the_keys_away(self):
        # A hint is a memory hook; "Show the keys" is the way to see them
        for ch in course.CHAPTERS:
            for s in ch.skills:
                for platform in keys.PLATFORMS:
                    text = keys.Shortcuts(TABLE, platform).text(s.id)
                    self.assertNotIn(text, s.hint)


if __name__ == "__main__":
    unittest.main()
