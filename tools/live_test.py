#!/usr/bin/env python3
"""Play a chapter in the real Sublime Text, with real key presses.

    python3 tools/live_test.py [--chapter ID] [--track TRACK] [--shots DIR]

On macOS it needs Sublime Text 4 (build 4213 or later) with this
repository installed as the "Sublime Tutor" package, and the Accessibility
permission for the terminal (System Settings > Privacy & Security >
Accessibility), because it presses keys. Don't type while it runs: Sublime
Text comes to the front and the keys go to whatever app is in front.

On Linux it runs in an X server of its own, and presses keys with xdotool:
tools/linux_live_test.sh builds a Docker image with Sublime Text and runs
it there, so nothing on your desktop is touched.

It checks that every exercise passes with its shortcut, that the coach saw
the keys being pressed (not a menu), that the quiz and challenge work, and
that progress is saved. With --shots it saves a screenshot of every screen.
Your own progress file is set aside first and put back afterwards.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tutor import course, drills, edits  # noqa: E402
from tutor.keys import Shortcuts  # noqa: E402

PLATFORM = "osx" if sys.platform == "darwin" else "linux"
if PLATFORM == "osx":
    SUBL = "/Applications/Sublime Text.app/Contents/SharedSupport/bin/subl"
    DATA = os.path.expanduser("~/Library/Application Support/Sublime Text")
else:
    SUBL = os.environ.get("SUBL", "/opt/sublime_text/sublime_text")
    DATA = os.path.expanduser("~/.config/sublime-text")
HELPER = os.path.join(DATA, "Packages", "SublimeTutorLiveTest")
PROGRESS = os.path.join(DATA, "Packages", "User", "Sublime Tutor", "progress.json")

KEY_CODES = {"enter": 36, "keypad_enter": 76, "up": 126, "down": 125, "left": 123,
             "right": 124, "escape": 53, "tab": 48, "backspace": 51, "delete": 117,
             "forward_slash": 44, "f5": 96, "f9": 101, "f12": 111, "home": 115, "end": 119,
             "pageup": 116, "pagedown": 121, "space": 49, "minus": 27, "-": 27,
             "f3": 99, "f4": 118, "f6": 97, "backquote": 50, "`": 50,
             # Digits as keys, not characters: keystroke "1" with modifiers doesn't
             # reach Sublime Text as Ctrl+1 or Cmd+1, and made working shortcuts
             # look taken
             "0": 29, "1": 18, "2": 19, "3": 20, "4": 21, "5": 23, "6": 22, "7": 26,
             "8": 28, "9": 25}
MODIFIERS = {"super": "command down", "ctrl": "control down", "alt": "option down",
             "shift": "shift down"}
# Key names for xdotool, where Sublime Text's differ
X_KEYS = {"enter": "Return", "keypad_enter": "KP_Enter", "up": "Up", "down": "Down",
          "left": "Left", "right": "Right", "escape": "Escape", "tab": "Tab",
          "backspace": "BackSpace", "delete": "Delete", "forward_slash": "slash", "/": "slash",
          "home": "Home", "end": "End", "pageup": "Prior", "pagedown": "Next",
          "space": "space", "minus": "minus", "-": "minus", "backquote": "grave", "`": "grave",
          "[": "bracketleft", "]": "bracketright", ".": "period", ",": "comma", ";": "semicolon",
          "'": "apostrophe", "=": "equal", "\\": "backslash", "super": "super", "ctrl": "ctrl",
          "alt": "alt", "shift": "shift"}

WINDOW_ID_SWIFT = r"""
import CoreGraphics
let list = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as! [[String: Any]]
for w in list {
    if (w[kCGWindowOwnerName as String] as? String) == "Sublime Text",
       (w[kCGWindowLayer as String] as? Int) == 0,
       let name = w[kCGWindowName as String] as? String, name.hasPrefix("Practice") {
        print(w[kCGWindowNumber as String]!)
    }
}
"""


TRACK_KEYS = {key: i + 1 for i, (key, _, _) in enumerate(drills.TRACKS)}


class Failure(Exception):
    pass


class Live:

    def __init__(self, shots, track, chapter):
        self.chapter = course.chapter(chapter)
        self.shots = shots
        self.track = track
        self.tmp = tempfile.mkdtemp(prefix="sublime-tutor-live-")
        self.state_path = os.path.join(self.tmp, "state.json")
        self.table = json.load(open(os.path.join(ROOT, "source", "shortcuts.json")))
        self.shortcuts = Shortcuts(self.table, PLATFORM)
        self.window_id = None
        self.shot_names = set()
        self.presses = 0
        self.retries = 0
        self.unseen = 0
        self.run_directly = 0  # exercises whose keys another app takes: run as commands

    # ----- Sublime Text ------------------------------------------------------

    def command(self, name, args=None):
        text = name if args is None else "%s %s" % (name, json.dumps(args))
        subprocess.run([SUBL, "--command", text], check=True)

    def state(self):
        if os.path.exists(self.state_path):
            os.remove(self.state_path)
        self.command("sublime_tutor_live_state", {"out": self.state_path})
        for _ in range(100):
            if os.path.exists(self.state_path):
                with open(self.state_path) as handle:
                    s = json.load(handle)
                if s.get("errors"):
                    raise Failure("the plugin hit an error:\n" + s["errors"][0])
                return s
            time.sleep(0.05)
        raise Failure("no state from Sublime Text")

    def wait_for(self, test, what, timeout=4.0):
        end = time.time() + timeout
        while True:
            s = self.state()
            if test(s):
                return s
            if time.time() > end:
                self.shot("failed-%d" % int(time.time()))
                debug = s.get("debug") or {}
                raise Failure("timed out waiting for %s; state: %s\ntext: %r\n%s" % (
                    what, summary(s), s.get("text"),
                    "\n".join("%s: %r" % (k, v) for k, v in debug.items())))
            time.sleep(0.15)

    def press(self, key, front=True):
        """Press one key like 'super+shift+d' in Sublime Text."""
        # Bring the tutor window to the front: another Sublime Text window may be
        # in front, and the key would go there. Not between the keys of a
        # two-step shortcut: running a command there cancels the first step
        if front:
            self.command("sublime_tutor")
        if PLATFORM == "linux":
            return self._press_x(key, front)
        *mods, main = key.split("+")
        using = ", ".join(MODIFIERS[m] for m in mods)
        using = " using {%s}" % using if using else ""
        if main in KEY_CODES:
            action = "key code %d%s" % (KEY_CODES[main], using)
        else:
            action = 'keystroke "%s"%s' % (main, using)
        # Not even "activate" in the middle of a script: Sublime Text may be
        # showing a native popup menu (Paste from History), which blocks it
        script = (['tell application "Sublime Text" to activate', "delay 0.25"] if front
                  else []) + ['tell application "System Events" to %s' % action]
        args = []
        for line in script:
            args += ["-e", line]
        result = subprocess.run(["osascript"] + args, capture_output=True, text=True)
        if result.returncode:
            raise Failure("could not press %s: %s" % (key, result.stderr.strip()))
        self.presses += 1
        time.sleep(0.25)

    def _press_x(self, key, front):
        if front:
            raise_window()
        *mods, main = key.split("+")
        names = [X_KEYS.get(m, m) for m in mods]
        names.append(X_KEYS.get(main) or (main.upper() if main[0] == "f" and main[1:].isdigit()
                                          else main))
        result = subprocess.run(["xdotool", "key", "+".join(names)], capture_output=True,
                                text=True)
        if result.returncode:
            raise Failure("could not press %s: %s" % (key, result.stderr.strip()))
        self.presses += 1
        time.sleep(0.25)

    def press_until(self, key, test, what):
        """Press a key and wait; press it once more if it got lost on the way."""
        self.press(key)
        try:
            return self.wait_for(test, what, timeout=3)
        except Failure:
            self.retries += 1
            self.press(key)
            return self.wait_for(test, what)

    def enter_until(self, test, what):
        """Press Return and wait; press it once more if it got lost on the way.

        Keys go to whatever Sublime Text window macOS has in front, and now and
        then one goes astray while windows switch. The retry is counted.
        """
        return self.press_until("enter", test, what)

    def press_skill(self, skill_id, times=1, front=True):
        if taken(skill_id):
            # Launchers and input sources often take these keys (Raycast has
            # Cmd+Shift+Space): pressing them would open that app instead, so
            # run the command the keys run
            command, args = self.shortcuts.command(skill_id)
            for _ in range(times):
                self.command("sublime_tutor_live_run", {"command": command, "args": args})
                time.sleep(0.3)
            self.unseen += 1
            self.run_directly += 1
            return
        for _ in range(times):
            for i, key in enumerate(self.shortcuts.keys(skill_id)):
                self.press(key, front=front and i == 0)

    def shot(self, name):
        if not self.shots or name in self.shot_names:
            return
        self.shot_names.add(name)
        time.sleep(0.35)
        if PLATFORM == "osx" and not self.window_id:
            swift = os.path.join(self.tmp, "winid.swift")
            with open(swift, "w") as handle:
                handle.write(WINDOW_ID_SWIFT)
            binary = os.path.join(self.tmp, "winid")
            subprocess.run(["swiftc", "-O", swift, "-o", binary], check=True,
                           capture_output=True)
            ids = subprocess.run([binary], capture_output=True, text=True).stdout.split()
            if not ids:
                raise Failure("tutor window not found for screenshots")
            self.window_id = ids[0]
        path = os.path.join(self.shots, "%02d-%s.png" % (len(self.shot_names), name))
        if PLATFORM == "linux":
            subprocess.run(["scrot", "--overwrite", path], check=True, capture_output=True)
            return
        subprocess.run(["screencapture", "-x", "-o", "-l" + self.window_id, path], check=True)

    # ----- the simulators against the real editor ----------------------------------

    def check_edits(self, seeds=40):
        """Every kind of exercise, in its file's syntax, through the real command."""
        cases, expected = [], []
        for track, _, _ in drills.TRACKS:
            for skill_id in drills.GENERATORS:
                for seed in range(seeds):
                    d = drills.generate(skill_id, seed, seed % 3, track)
                    if d.play:
                        continue  # played in the Find panel: checked by the key run
                    command, args = self.shortcuts.command(skill_id)
                    script = None
                    if d.kind == "type":
                        script = []
                        for step in d.steps:
                            if step[0] == "skill":
                                script += [list(self.shortcuts.command(step[1]))] * step[2]
                            elif step[0] == "key":
                                script.append(["move", {"by": "characters", "forward": True}])
                            else:
                                script.append(["insert", {"characters": step[1]}])
                    cases.append({"script": script,"text": d.start.text(),
                                  "sels": [list(map(list, s)) for s in d.start.sels],
                                  "syntax": d.syntax, "settings": d.settings,
                                  "command": command, "args": args, "times": d.times,
                                  "until": d.until})
                    expected.append(d)
        path = os.path.join(self.tmp, "cases.json")
        out = os.path.join(self.tmp, "edits.json")
        with open(path, "w") as handle:
            json.dump(cases, handle)
        self.command("sublime_tutor_live_edits", {"cases": path, "out": out})
        for _ in range(1200):
            if os.path.exists(out):
                break
            time.sleep(0.1)
        else:
            raise Failure("no results from the edits check after two minutes")
        with open(out) as handle:
            results = json.load(handle)
        for d, r in zip(expected, results):
            got = edits.Buffer.from_text(r["text"], sels=r["sels"])
            if d.until and any(d.solved_by(edits.Buffer.from_text(st["text"], sels=st["sels"]))
                               for st in r["steps"]):
                continue
            if not d.solved_by(got):
                raise Failure("%s in %s doesn't do what the simulator says:\n%s %s\n"
                              "expected:\n%s %s" % (d.skill, d.file, got.lines, got.regions(),
                                                     d.expected.lines, d.expected.regions()))
        return len(results)

    # ----- the run ---------------------------------------------------------------

    def run(self):
        s = self.wait_for(lambda s: s.get("session"), "the tutor window", 6)
        s = self.wait_for(lambda s: s["screen"] == "welcome", "the welcome screen")
        self.shot("welcome")
        s = self.press_until(str(TRACK_KEYS[self.track]), lambda s: s["screen"] == "home",
                             "the home screen")
        self.shot("home")
        if self.chapter.number == 1:
            s = self.enter_until(lambda s: s["screen"] == "intro", "the chapter intro")
        else:
            self.command("sublime_tutor_action", {"name": "chapter", "arg": self.chapter.id})
            s = self.wait_for(lambda s: s["screen"] == "intro", "the chapter intro")
        self.shot("intro")
        s = self.enter_until(lambda s: s["screen"] in ("step", "warmup"), "the first step")
        while s["screen"] == "warmup":
            s = self.answer(s, "warmup")
        self.exercises = 0
        while s["screen"] == "step":
            step = s["step"]
            for rep in range(3):
                s = self.wait_for(lambda s: s["screen"] == "step" and s["rep"] == rep
                                  and not s["rep_done"], "step %d exercise %d" % (step, rep))
                self.shot("step%d-rep%d" % (step + 1, rep + 1) if step == 0 or rep == 2
                          else "step%d" % (step + 1))
                # Or already on the next exercise: it comes a moment after a pass,
                # and a poll may miss that moment
                s = self.do_drill(s, lambda s, at=(step, rep): s.get("rep_done")
                                  or s.get("step_done") or s["screen"] != "step"
                                  or (s["step"], s["rep"]) != at)
                # Once on the next exercise, its feedback is not this one's: the
                # keyboard count in the saved progress checks it at the end
                fb = (s["feedback"] or {}) if s["screen"] == "step" and \
                    (s["step"], s["rep"]) == (step, rep) else {"keyed": True}
                # None: macOS gave the keys to a menu item, so it can't be told
                # apart from a click (see Session.command_ran)
                if fb.get("keyed") is False and not taken(s["skill"]):
                    raise Failure("%s passed but the key press wasn't seen: %s"
                                  % (s["skill"], fb))
                self.unseen += fb.get("keyed") is None
                self.exercises += 1
                if rep == 0 and step == 0:
                    self.shot("step1-rep1-done")
            s = self.wait_for(lambda s: s.get("step_done"), "step %d to finish" % step)
            if step in (0, len(self.chapter.skills) - 1):
                self.shot("step%d-done" % (step + 1))
            s = self.enter_until(lambda s: s["screen"] != "step" or s["step"] == step + 1,
                              "the next step")
        if s["screen"] != "quiz":
            raise Failure("expected the quiz, got %s" % s["screen"])
        right = 0
        while s["screen"] == "quiz":
            s = self.answer(s, "quiz")
        if s["screen"] == "speed":
            self.shot("speed")
            while s["screen"] == "speed":
                index = s["index"]
                s = self.do_drill(s, lambda s: s["screen"] != "speed" or s["index"] == index + 1)
            self.shot("summary")
            right = s["progress"]["chapters"][self.chapter.id]["right"]
            s = self.enter_until(lambda s: s["screen"] == "home", "the home screen again")
            return self.finish(s, right)
        if s["screen"] != "challenge":
            raise Failure("expected the challenge, got %s" % s["screen"])
        self.shot("challenge")
        for row, skill_id in s["fixes"]:
            self.command("sublime_tutor_live_cursor", {"row": row, "col": 0})
            time.sleep(0.2)
            self.press_skill(skill_id)
        s = self.wait_for(lambda s: s.get("done"), "the challenge to be tidy")
        self.shot("challenge-done")
        s = self.enter_until(lambda s: s["screen"] == "summary", "the summary")
        self.shot("summary")
        s = self.enter_until(lambda s: s["screen"] == "home", "the home screen again")
        right = s["progress"]["chapters"][self.chapter.id]["right"]
        return self.finish(s, right)

    def type_text(self, text):
        # Sublime Text first, so the letters can't go to another app.
        # "activate" leaves an open panel or Goto Anything as it is
        # One letter at a time, as a person types: a whole word at once can
        # outrun the Find panel's search as you type, and letters get lost
        if PLATFORM == "linux":
            subprocess.run(["xdotool", "type", "--delay", "60", "--", text], check=True)
            time.sleep(0.3)
            return
        script = ['tell application "Sublime Text" to activate', "delay 0.2"]
        for letter in text:
            script += ['tell application "System Events" to keystroke %s' % json.dumps(letter),
                       "delay 0.06"]
        args = []
        for line in script:
            args += ["-e", line]
        subprocess.run(["osascript"] + args, check=True, capture_output=True)
        time.sleep(0.3)

    def do_drill(self, s, done):
        """Press the exercise's shortcut, or keep pressing it for an "until" one.

        Scripted exercises (several shortcuts, then typing) play their script.
        """
        steps = s.get("play") or s.get("steps") or []
        if s.get("play") or any(step[0] != "skill" for step in steps) or len(steps) > 1:
            # Bring the tutor to the front before the first key only: the
            # command that does it would close a panel opened by the script
            for i, step in enumerate(steps):
                if step[0] == "skill":
                    if i and steps[i - 1][0] == "key":
                        # Let what the key started finish, as a person would
                        # watch it: Find in Files searches after Return
                        time.sleep(0.8)
                    self.press_skill(step[1], step[2] if len(step) > 2 else 1, front=i == 0)
                elif step[0] == "key":
                    if i and steps[i - 1][0] == "skill":
                        # Paste from history's list, or a panel, takes a moment to open
                        time.sleep(0.6)
                    self.press(step[1], front=i == 0)
                else:
                    # A panel or Goto Anything takes a moment to open, and
                    # letters typed before it has opened land in the file.
                    # Asking the helper for the state would close Goto Anything
                    time.sleep(0.8)
                    self.type_text(step[1])
            return self.wait_for(done, "%s to pass" % s["skill"])
        if not s.get("until"):
            self.press_skill(s["skill"], s["times"])
            return self.wait_for(done, "%s to pass" % s["skill"])
        for _ in range(5):
            self.press_skill(s["skill"])
            s2 = self.state()
            if done(s2):
                return s2
        return self.wait_for(done, "%s to pass" % s["skill"])

    def answer(self, s, kind):
        fmt = s["format"]
        self.shot("%s-%s" % (kind, fmt))
        if fmt == "do":
            self.do_drill(s, lambda s: s.get("answered"))
        else:
            self.press(str(s["correct"] + 1))
        s = self.wait_for(lambda s: s.get("answered"), "an answer to %s" % fmt)
        self.shot("%s-%s-answered" % (kind, fmt))
        index = s["index"]
        return self.enter_until(lambda s: s["screen"] != kind or s["index"] == index + 1,
                                "the next question")

    def finish(self, s, right):
        self.shot("home-after")
        saved = self.wait_for_progress()
        problems = []
        if not saved.get("chapters", {}).get(self.chapter.id, {}).get("done"):
            problems.append("chapter %d not saved as done" % self.chapter.number)
        if saved.get("chapters_done") != 1:
            problems.append("chapters_done is %r" % saved.get("chapters_done"))
        # Commands the test ran itself, for keys other apps take, count as not keyed
        if saved.get("stats", {}).get("other", 0) > self.run_directly:
            problems.append("%d exercises not done with the keyboard" % saved["stats"]["other"])
        if problems:
            raise Failure("; ".join(problems))
        return self.exercises, right

    def wait_for_progress(self):
        for _ in range(40):
            if os.path.exists(PROGRESS):
                with open(PROGRESS) as handle:
                    data = json.load(handle)
                if data.get("chapters_done"):
                    return data
            time.sleep(0.1)
        raise Failure("progress was not saved")


def raise_window():
    """Give the tutor window the keyboard (Linux: an X server with no window manager)."""
    ids = subprocess.run(["xdotool", "search", "--name", "Practice project"],
                         capture_output=True, text=True).stdout.split()
    if ids:
        subprocess.run(["xdotool", "windowraise", ids[0], "windowfocus", "--sync", ids[0]],
                       capture_output=True)
        # The whole screen, as a learner would have it
        subprocess.run(["xdotool", "windowmove", ids[0], "0", "0", "windowsize", ids[0],
                        "100%", "100%"], capture_output=True)


# Shortcuts whose keys another app takes on the Mac the test was written on
# (see Skill.clash): Raycast has Cmd+Shift+Space and Ctrl+Option+Return, and
# Ctrl+Space switches input sources. Change it for your own Mac.
TAKEN_ON_MAC = {"expand_to_scope", "auto_complete", "replace_all"}


def taken(skill_id):
    """Whether another app takes this shortcut's keys, so the test runs it.

    On Linux the test has an X server of its own, with no window manager or
    desktop: nothing else takes any keys.
    """
    return PLATFORM == "osx" and skill_id in TAKEN_ON_MAC


def summary(s):
    keep = ("screen", "phase", "step", "rep", "rep_done", "step_done", "skill", "format",
            "index", "feedback", "answered", "done")
    return {k: s.get(k) for k in keep if k in s}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--shots", help="save a screenshot of every screen in this folder")
    parser.add_argument("--no-edits", action="store_true",
                        help="skip checking every exercise against the real commands")
    parser.add_argument("--chapter", default="lines", choices=[c.id for c in course.CHAPTERS],
                        help="the chapter to play")
    parser.add_argument("--track", default="ops", choices=sorted(TRACK_KEYS),
                        help="the kind of work to pick on the welcome screen")
    args = parser.parse_args()
    if sys.platform not in ("darwin", "linux"):
        print("The live test runs on macOS and Linux.", file=sys.stderr)
        return 2
    if args.shots:
        os.makedirs(args.shots, exist_ok=True)

    os.makedirs(HELPER, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "tools", "live_helper.py"), os.path.join(HELPER, "live_helper.py"))
    with open(os.path.join(HELPER, ".python-version"), "w") as handle:
        handle.write("3.8\n")
    backup = PROGRESS + ".live-test-backup"
    if os.path.exists(PROGRESS):
        os.replace(PROGRESS, backup)
    live = Live(args.shots, args.track, args.chapter)
    try:
        # Reload the plugin so an open tutor window starts with fresh progress
        if os.environ.get("LIVE_RELOAD"):
            # A zipped install (tools/linux_live_test.sh with INSTALL=1)
            live.command("sublime_tutor_live_reload", {"module": "Sublime Tutor.sublime_tutor"})
        else:
            os.utime(os.path.join(ROOT, "sublime_tutor.py"))
        time.sleep(1.5)  # let Sublime Text load the helper and the plugin
        if not args.no_edits:
            checked = live.check_edits()
            print("%d exercises, in their files' syntaxes, match the real commands." % checked)
        live.command("sublime_tutor")
        exercises, right = live.run()
        print("Live test passed: chapter %d, %d exercises and the quiz (%d right), the "
              "finale and the summary, with %d real key presses (%d lost Return presses "
              "retried; %d exercises run through a menu's key equivalent)."
              % (live.chapter.number, exercises, right, live.presses, live.retries,
                 live.unseen))
        if args.shots:
            print("Screenshots: %s" % args.shots)
        return 0
    except Failure as error:
        print("Live test failed: %s" % error, file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(HELPER, ignore_errors=True)
        if os.path.exists(backup):
            os.replace(backup, PROGRESS)
        elif os.path.exists(PROGRESS):
            os.remove(PROGRESS)
        shutil.rmtree(live.tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
