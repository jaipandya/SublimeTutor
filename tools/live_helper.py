"""Helper commands for tools/live_test.py, installed only while it runs.

It lives in its own package (Packages/SublimeTutorLiveTest), so nothing
test-only ships with Sublime Tutor.
"""
import importlib
import json
import os

import sublime
import sublime_plugin


def driver():
    return importlib.import_module("Sublime Tutor.tutor.driver")


def state(window):
    session = driver().session_for(window)
    if not session:
        return {"session": False}
    c = session.coach
    out = {"session": True, "screen": c.screen, "phase": session.phase,
           "feedback": c.feedback, "progress": c.progress, "errors": session.errors}
    if c.screen == "step":
        # step: which exercise of the chapter's steps; kind: "learn" or "recall"
        out.update(step=c.steps["position"], kind=c.kind, skill_index=c.step_index,
                   rep=0, rep_done=c.rep_done, step_done=c.rep_done and c.kind == "learn",
                   skill=c.drill.skill, times=c.drill.times, until=c.drill.until,
                   steps=c.drill.steps, play=c.drill.play)
    if c.screen in ("warmup", "quiz", "review", "practice", "speed") and c.question:
        q = c.question
        out.update(index=c.runner["index"], count=len(c.runner["items"]), format=q.format,
                   skill=q.skill, correct=q.correct, answered=c.answered,
                   times=q.drill.times if q.drill else 1,
                   until=q.drill.until if q.drill else False,
                   steps=q.drill.steps if q.drill else [],
                   play=q.drill.play if q.drill else None)
    if c.screen == "challenge":
        out.update(fixes=c.challenge["fixes"], done=c.challenge_done, used=c.used)
    view = session.practice
    out["text"] = view.substr(sublime.Region(0, view.size()))
    # For a failure report: what the exercise wants, and what the editor has
    drill = c.drill if c.screen == "step" else (c.question.drill if getattr(
        c, "question", None) else None)
    if drill is not None:
        out["debug"] = {
            "expected": drill.expected.text() if drill.expected else None,
            "expected_sels": drill.expected.sels if drill.expected else None,
            "target": drill.target,
            "sels": [[list(view.rowcol(r.a)), list(view.rowcol(r.b))] for r in view.sel()],
            "where": session.where(),
            "commands": session.commands,
            "panel": session.window.active_panel(),
        }
    return out


class SublimeTutorLiveStateCommand(sublime_plugin.WindowCommand):
    def run(self, out):
        window = next((w for w in sublime.windows() if driver().session_for(w)), self.window)
        with open(out + ".tmp", "w") as handle:
            json.dump(state(window), handle, default=str)
        os.replace(out + ".tmp", out)


WINDOW_COMMANDS = {"focus_group", "move_to_group", "set_layout", "show_panel", "hide_panel",
                   "show_overlay", "next_view", "prev_view", "toggle_side_bar", "replace_all"}


class SublimeTutorLiveRunCommand(sublime_plugin.WindowCommand):
    """Run a command in the practice file, for keys another app takes first."""

    def run(self, command, args=None):
        window = next((w for w in sublime.windows() if driver().session_for(w)), self.window)
        session = driver().session_for(window)
        if command in WINDOW_COMMANDS:
            window.run_command(command, args or {})
        else:
            session.practice.run_command(command, args or {})
        # A command run by a plugin isn't reported to listeners: tell the coach
        session.command_ran(command, args or {})


class SublimeTutorLiveCursorCommand(sublime_plugin.WindowCommand):
    def run(self, row, col=0):
        window = next((w for w in sublime.windows() if driver().session_for(w)), self.window)
        view = driver().session_for(window).practice
        point = view.text_point(row, col)
        view.sel().clear()
        view.sel().add(sublime.Region(point, point))


class SublimeTutorLiveEditsCommand(sublime_plugin.WindowCommand):
    """Run exercises through the real commands, each in its file's syntax."""

    def run(self, cases, out):
        with open(cases) as handle:
            cases = json.load(handle)
        view = self.window.new_file()
        view.set_scratch(True)
        results = []
        for case in cases:
            if view.settings().get("syntax") != case["syntax"]:
                view.assign_syntax(case["syntax"])
            for key, value in dict({"rulers": [], "wrap_width": 0},
                                   **case.get("settings", {})).items():
                view.settings().set(key, value)
            for key, value in {"translate_tabs_to_spaces": True, "tab_size": 4,
                               "detect_indentation": False, "auto_complete": False}.items():
                view.settings().set(key, value)
            view.run_command("sublime_tutor_replace", {"text": case["text"],
                                                       "sels": case["sels"]})
            steps = []
            for command, args in case.get("script") or []:
                view.run_command(command, args)
            # "until" exercises: every intermediate selection, up to five presses
            for _ in range(0 if case.get("script") else 5 if case.get("until")
                           else case["times"]):
                view.run_command(case["command"], case["args"])
                steps.append({"text": view.substr(sublime.Region(0, view.size())),
                              "sels": [[list(view.rowcol(r.a)), list(view.rowcol(r.b))]
                                       for r in view.sel()]})
            final = {"text": view.substr(sublime.Region(0, view.size())),
                     "sels": [[list(view.rowcol(r.a)), list(view.rowcol(r.b))]
                              for r in view.sel()]}
            results.append(dict(steps[-1] if steps else final, steps=steps))
        view.close()
        with open(out + ".tmp", "w") as handle:
            json.dump(results, handle)
        os.replace(out + ".tmp", out)


class SublimeTutorLiveReloadCommand(sublime_plugin.ApplicationCommand):
    """Reload the tutor plugin: a zipped install doesn't reload when touched."""

    def run(self, module):
        sublime_plugin.reload_plugin(module)
