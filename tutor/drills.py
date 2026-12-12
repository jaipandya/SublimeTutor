"""Practice exercises on real-looking files, generated fresh every time.

Every exercise is a small file from everyday work (requirements.txt, a
Dockerfile, a deploy script, a SQL query…), with one line to work on
(outlined in the practice file), a task that names that line, and the text
you should end up with, worked out by tutor/edits.py.

The files come from the kind of work you picked: Python, JavaScript and web,
DevOps and sysadmin, or a mix. The same seed always makes the same exercise,
so a test can check thousands of them. Pure Python.
"""
import random
import re

from . import edits

PLAIN = "Packages/Text/Plain text.tmLanguage"
SYNTAX = {
    "python": "Packages/Python/Python.sublime-syntax",
    "javascript": "Packages/JavaScript/JavaScript.sublime-syntax",
    "css": "Packages/CSS/CSS.sublime-syntax",
    "sql": "Packages/SQL/SQL.sublime-syntax",
    "bash": "Packages/ShellScript/Bash.sublime-syntax",
    "yaml": "Packages/YAML/YAML.sublime-syntax",
    "gitignore": "Packages/Git Formats/Git Ignore.sublime-syntax",
    "html": "Packages/HTML/HTML.sublime-syntax",
    "markdown": "Packages/Markdown/Markdown.sublime-syntax",
    "plain": PLAIN,
}

# What you can pick on the welcome screen
TRACKS = [
    ("python", "Python", "Scripts, `requirements.txt`, SQL and settings files."),
    ("web", "JavaScript and web", "JavaScript, CSS, CI workflows and SQL."),
    ("ops", "DevOps and sysadmin", "Shell scripts, Dockerfiles, hosts, crontab and CI."),
    ("mix", "A mix of everything", "A little of each."),
]


class Kit:
    """One kind of file, and lines from it to build exercises with.

    pool:    lines in no particular order, to add to, copy and tidy
    ordered: sequences of lines whose order matters, to put back in order
    joins:   (start, end) of a line that is broken in two
    debug:   leftovers to delete before committing
    what:    what the ordered lines are, for the task ("build steps")
    """

    def __init__(self, file, syntax, tracks, pool=(), ordered=(), joins=(), debug=(), what=""):
        self.file = file
        self.syntax = SYNTAX[syntax]
        self.tracks = tracks
        self.pool = list(pool)
        self.ordered = list(ordered)
        self.joins = list(joins)
        self.debug = list(debug)
        self.what = what


KITS = [
    Kit("app.py", "python", ("python",),
        pool=["import os", "import sys", "import json", "import logging", "import argparse",
              "from pathlib import Path", "from datetime import datetime",
              "from collections import Counter"],
        ordered=[["config = load_config()", "db = connect(config.database_url)",
                  "users = db.fetch_active_users()", "report = build_report(users)",
                  "send_report(report, to=config.admin_email)", "db.close()"],
                 ["parser = argparse.ArgumentParser()", "parser.add_argument('--input')",
                  "parser.add_argument('--verbose', action='store_true')",
                  "args = parser.parse_args()", "data = load(args.input)",
                  "print(summarize(data))"],
                 ["logging.basicConfig(level=logging.INFO)", "log = logging.getLogger(__name__)",
                  "log.info('Starting the import')", "rows = read_csv(path)", "save(rows)",
                  "log.info('Imported %d rows', len(rows))"]],
        joins=[("response = requests.get(url,", "timeout=10)"),
               ("send_email(to=user.email,", "subject='Welcome aboard')"),
               ("logger.info('Imported %d rows',", "len(rows))"),
               ("active = [u for u in users", "if u.is_active]")],
        debug=["print('here')", "breakpoint()", "import pdb; pdb.set_trace()", "print(users)"],
        what="script"),
    Kit("requirements.txt", "plain", ("python",),
        pool=["flask==3.0.3", "requests==2.32.3", "gunicorn==22.0.0", "psycopg[binary]==3.2.1",
              "redis==5.0.7", "pytest==8.3.2", "python-dotenv==1.0.1", "sqlalchemy==2.0.31"]),
    Kit("report.sql", "sql", ("python", "web"),
        pool=["CREATE INDEX idx_users_email ON users (email);",
              "CREATE INDEX idx_users_team ON users (team);",
              "CREATE INDEX idx_orders_user ON orders (user_id);",
              "CREATE INDEX idx_orders_status ON orders (status);",
              "CREATE INDEX idx_sessions_expiry ON sessions (expires_at);"],
        ordered=[["SELECT team, COUNT(*) AS members", "FROM users", "WHERE active = 1",
                  "GROUP BY team", "ORDER BY members DESC", "LIMIT 10;"],
                 ["BEGIN;", "UPDATE accounts SET balance = balance - 100 WHERE id = 1;",
                  "UPDATE accounts SET balance = balance + 100 WHERE id = 2;",
                  "INSERT INTO transfers (from_id, to_id, amount) VALUES (1, 2, 100);",
                  "COMMIT;"],
                 ["SELECT o.id, c.name, o.total", "FROM orders o",
                  "JOIN customers c ON c.id = o.customer_id", "WHERE o.total > 100",
                  "ORDER BY o.created_at DESC", "LIMIT 50;"]],
        joins=[("SELECT id, name, email FROM users", "WHERE created_at > '2026-01-01';"),
               ("UPDATE orders SET status = 'shipped'", "WHERE id = 1042;"),
               ("DELETE FROM sessions", "WHERE expires_at < NOW();")],
        what="query"),
    Kit("app.js", "javascript", ("web",),
        pool=["import express from 'express';", "import cors from 'cors';",
              "import helmet from 'helmet';", "import morgan from 'morgan';",
              "import path from 'node:path';", "import { readFile } from 'node:fs/promises';"],
        ordered=[["const app = express();", "app.use(express.json());",
                  "app.use('/api', routes);", "app.use(handleErrors);", "app.listen(PORT);"],
                 ["const res = await fetch(url);",
                  "if (!res.ok) throw new Error(res.statusText);",
                  "const data = await res.json();", "const rows = data.items.map(toRow);",
                  "render(rows);"]],
        joins=[("const total = items.reduce((sum, item) =>", "sum + item.price, 0);"),
               ("await fetch('/api/users', { method: 'POST',", "body: JSON.stringify(user) });"),
               ("const name = user?.profile?.name", "?? 'Anonymous';")],
        debug=["console.log('here');", "debugger;", "console.log(user);"],
        what="server setup"),
    Kit("styles.css", "css", ("web",),
        pool=["color: #1f2328;", "margin: 0 auto;", "padding: 1rem 2rem;", "font-size: 1rem;",
              "line-height: 1.5;", "border-radius: 6px;", "max-width: 72ch;"],
        joins=[("font-family: 'Inter',", "system-ui, sans-serif;"),
               ("box-shadow: 0 1px 2px rgb(0 0 0 / 0.1),", "0 4px 12px rgb(0 0 0 / 0.08);"),
               ("transition: opacity 150ms ease,", "transform 150ms ease;")]),
    Kit(".gitignore", "gitignore", ("python", "web"),
        pool=["node_modules/", "dist/", ".env", "*.log", "__pycache__/", ".venv/", ".DS_Store",
              "coverage/"]),
    Kit(".env", "bash", ("python", "web", "ops"),
        pool=["DATABASE_URL=postgres://localhost:5432/app", "REDIS_URL=redis://localhost:6379/0",
              "SECRET_KEY=change-me", "DEBUG=false", "PORT=8000", "ALLOWED_HOSTS=example.com",
              "LOG_LEVEL=info"]),
    Kit("ci.yml", "yaml", ("python", "web", "ops"),
        ordered=[["- uses: actions/checkout@v4", "- uses: actions/setup-node@v4", "- run: npm ci",
                  "- run: npm run lint", "- run: npm test", "- run: npm run build"],
                 ["- uses: actions/checkout@v4", "- uses: actions/setup-python@v5",
                  "- run: pip install -r requirements.txt", "- run: ruff check .",
                  "- run: pytest", "- run: python -m build"]],
        what="CI steps"),
    Kit("release.sh", "bash", ("python", "web", "ops"),
        ordered=[["git switch main", "git pull --rebase", "git switch -c fix-login-redirect",
                  "git add src/login.py", "git commit -m 'Fix the login redirect'",
                  "git push -u origin fix-login-redirect"],
                 ["git switch main", "git pull --rebase", "npm version minor",
                  "git push --follow-tags", "gh release create v2.4.0 --generate-notes"],
                 ["git fetch origin", "git switch feature/search", "git rebase origin/main",
                  "npm test", "git push --force-with-lease"]],
        joins=[("git log --oneline --graph", "--since='2 weeks ago'"),
               ("git commit -m 'Fix the login redirect'", "-m 'Users now land on their dashboard.'")],
        what="git steps"),
    Kit("deploy.sh", "bash", ("ops",),
        pool=["export APP_ENV=production", "export PORT=8080", "export LOG_LEVEL=info",
              "export WORKERS=4", "export TZ=UTC", "export NODE_ENV=production",
              "export BACKUP=/backups/app-$(date +%F).sql"],
        ordered=[["cd /srv/app", "git pull --rebase", "npm ci", "npm run build",
                  "sudo systemctl restart app", "curl -fsS http://localhost:8080/health"],
                 ["sudo apt update", "sudo apt install -y nginx",
                  "sudo cp site.conf /etc/nginx/sites-available/app",
                  "sudo ln -s /etc/nginx/sites-available/app /etc/nginx/sites-enabled/",
                  "sudo nginx -t", "sudo systemctl reload nginx"],
                 ["pg_dump app > /backups/app.sql", "gzip /backups/app.sql",
                  "aws s3 cp /backups/app.sql.gz s3://example-backups/app/",
                  "rm /backups/app.sql.gz"],
                 ["ssh-keygen -t ed25519 -C 'deploy'", "ssh-copy-id deploy@203.0.113.10",
                  "ssh deploy@203.0.113.10", "sudo usermod -aG docker deploy"]],
        joins=[("docker run --rm -d -p 8080:80", "--name web nginx:1.27"),
               ("rsync -avz --delete ./dist/", "deploy@203.0.113.10:/srv/app/"),
               ("tar -czf /backups/site.tar.gz", "/var/www/html"),
               ("find /var/log/app -name '*.log'", "-mtime +30 -delete")],
        debug=["set -x", "echo \"DEBUG: $PORT\""],
        what="deploy steps"),
    Kit("Dockerfile", "plain", ("ops",),
        pool=["ENV PYTHONUNBUFFERED=1", "ENV PORT=8000", "ENV APP_ENV=production",
              "ENV WORKERS=4", "ENV LOG_LEVEL=info"],
        ordered=[["FROM python:3.12-slim", "WORKDIR /app", "COPY requirements.txt .",
                  "RUN pip install -r requirements.txt", "COPY . .", "EXPOSE 8000",
                  "CMD [\"gunicorn\", \"app:app\"]"],
                 ["FROM node:22-alpine", "WORKDIR /app", "COPY package*.json ./", "RUN npm ci",
                  "COPY . .", "RUN npm run build", "CMD [\"node\", \"dist/server.js\"]"]],
        joins=[("RUN apt-get update &&", "apt-get install -y --no-install-recommends curl"),
               ("HEALTHCHECK --interval=30s", "CMD curl -f http://localhost:8000/health")],
        what="build steps"),
    Kit("hosts", "plain", ("ops",),
        pool=["127.0.0.1    localhost", "10.0.0.10    web-1.internal",
              "10.0.0.11    web-2.internal", "10.0.0.20    db.internal",
              "10.0.0.30    cache.internal", "10.0.0.40    queue.internal"]),
    Kit("crontab", "bash", ("ops",),
        pool=["0 3 * * * /usr/local/bin/backup.sh", "*/5 * * * * /usr/local/bin/healthcheck.sh",
              "30 2 * * 0 /usr/local/bin/rotate-logs.sh",
              "0 * * * * /usr/local/bin/sync-reports.sh",
              "15 4 * * * /usr/local/bin/renew-certs.sh"]),
]


def kits(track, need):
    """Kits for a track that have the part an exercise needs."""
    out = [k for k in KITS if getattr(k, need) and (track == "mix" or track in k.tracks)]
    return out or [k for k in KITS if getattr(k, need)]


class Drill:
    """One exercise: start here, end there, with this many presses."""

    __slots__ = ("skill", "start", "expected", "marks", "task", "note", "times", "file",
                 "syntax", "settings", "until", "steps", "play", "any_match", "target", "stage")

    def __init__(self, skill, start, expected, marks, task, note, times=1, file="practice.txt",
                 syntax=PLAIN, settings=None):
        self.settings = settings or {}  # view settings for the exercise, such as a ruler
        # Press until it's right: the number of presses depends on the language
        self.until = False
        # The whole script, when an exercise is more than one shortcut: steps of
        # ("skill", name, presses), ("key", "right") and ("type", text)
        self.steps = [("skill", skill, times)]
        # What the learner presses and types, when that differs from the steps
        # (in the Find panel): ("skill", name), ("key", key) and ("type", text)
        self.play = None
        # Find: any match of this text selected will do, since typing in the
        # panel already highlights the first one
        self.any_match = None
        # Goto: where you should end up, (file or None for the practice file, row
        # or None for anywhere in it). Window exercises: a dict of what the window
        # should look like, compared with the driver's report (see Session.where)
        self.target = None
        # Window exercises: how to set the window up first, such as extra tabs
        self.stage = None
        self.skill = skill
        self.start = start
        self.expected = expected
        self.marks = marks
        self.task = task
        self.note = note
        self.times = times
        self.file = file
        self.syntax = syntax

    @property
    def kind(self):
        return edits.kind(self.skill)

    def solved_by(self, buffer, window=None):
        """Edits are judged by the text; selections and moves by where they end.

        window: what's open, for Goto exercises: {"file": name or None for the
        practice file, "row": the cursor's row there}.
        """
        if isinstance(self.target, dict):
            # "min_" keys are at-least counts; the rest must match exactly
            return window is not None and all(
                (window.get(k, 0) >= v) if k.startswith("min_") else window.get(k) == v
                for k, v in self.target.items())
        if self.target:
            file, row = self.target
            if window is None:
                window = {"file": None, "row": buffer.row}
            return window.get("file") == file and (row is None or window.get("row") == row)
        if not buffer.same_text(self.expected):
            return False
        if self.any_match:
            hits = edits._matches(buffer, self.any_match)
            regions = buffer.regions()
            return len(regions) == 1 and any(
                regions[0] == (buffer.point(i), buffer.point(i + len(self.any_match)))
                for i in hits)
        if self.kind == "select":
            return buffer.regions() == self.expected.regions()
        if self.kind == "move":
            return (buffer.row, buffer.col) == (self.expected.row, self.expected.col)
        return True


def _sample(rng, items, lo, hi):
    n = rng.randint(min(lo, len(items)), min(hi, len(items)))
    return rng.sample(items, n)


def _run(rng, items, lo, hi):
    """A run of lo..hi items, in their order."""
    n = rng.randint(min(lo, len(items)), min(hi, len(items)))
    first = rng.randint(0, len(items) - n)
    return list(items[first:first + n])


def code(text):
    return "`%s`" % text


def _make(skill, rng, kit, lines, row, task, note, times=1, marks=None):
    start = edits.Buffer(lines, row, rng.randint(0, len(lines[row])), syntax=kit.syntax)
    expected = edits.apply(skill, start, times)
    return Drill(skill, start, expected, marks if marks is not None else [row], task, note,
                 times, kit.file, kit.syntax)


def add_line_after(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    row = rng.randint(0, len(lines) - 2)
    return _make("add_line_after", rng, kit, lines, row,
                 "Make room for a new line in %s, right below this one: %s."
                 % (code(kit.file), code(lines[row])),
                 "add a line")


def add_line_before(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    # Not the last line: there, moving the line down looks just the same
    row = rng.randint(1, len(lines) - 2)
    return _make("add_line_before", rng, kit, lines, row,
                 "Make room for a new line in %s, right above this one: %s."
                 % (code(kit.file), code(lines[row])),
                 "add a line")


def duplicate_line(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    row = rng.randint(0, len(lines) - 1)
    return _make("duplicate_line", rng, kit, lines, row,
                 "You need another line like this one, to edit into a new one. Duplicate "
                 "it: %s." % code(lines[row]),
                 "duplicate")


def delete_line(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    row = rng.randint(1, len(lines) - 1)
    if kit.debug and rng.random() < 0.5:
        leftover = rng.choice(kit.debug)
        lines.insert(row, leftover)
        task = "Delete the leftover line before you commit: %s." % code(leftover)
    else:
        lines.insert(row, lines[rng.randint(0, row - 1)])
        task = "This line is in %s twice. Delete the repeat: %s." % (code(kit.file),
                                                                     code(lines[row]))
    return _make("delete_line", rng, kit, lines, row, task, "delete")


def _misplace(rng, level, up, track):
    """Lines in an order that matters, with one moved out of place by 1 or 2."""
    kit = rng.choice(kits(track, "ordered"))
    lines = _run(rng, rng.choice(kit.ordered), 4 + level, 6)
    distance = 2 if level >= 2 and len(lines) >= 5 else 1
    if up:
        home = rng.randint(0, len(lines) - 1 - distance)
        row = home + distance
    else:
        home = rng.randint(distance, len(lines) - 1)
        row = home - distance
    item = lines.pop(home)
    lines.insert(row, item)
    return kit, lines, row, distance


def swap_line_up(rng, level, track):
    kit, lines, row, distance = _misplace(rng, level, True, track)
    where = "one line" if distance == 1 else "two lines"
    return _make("swap_line_up", rng, kit, lines, row,
                 "This line comes too late in the %s. Move it up %s: %s."
                 % (kit.what, where, code(lines[row])),
                 "move up", times=distance)


def swap_line_down(rng, level, track):
    kit, lines, row, distance = _misplace(rng, level, False, track)
    where = "one line" if distance == 1 else "two lines"
    return _make("swap_line_down", rng, kit, lines, row,
                 "This line comes too early in the %s. Move it down %s: %s."
                 % (kit.what, where, code(lines[row])),
                 "move down", times=distance)


def join_lines(rng, level, track):
    kit = rng.choice(kits(track, "joins"))
    head, tail = rng.choice(kit.joins)
    around = []
    if kit.pool:
        around = _sample(rng, kit.pool, 1 + level, 2 + level)
    elif kit.ordered:
        around = _run(rng, rng.choice(kit.ordered), 1 + level, 2 + level)
    split = rng.randint(0, len(around))
    lines = around[:split] + [head, tail] + around[split:]
    return _make("join_lines", rng, kit, lines, split,
                 "This line in %s is broken in two. Join it back into one." % code(kit.file),
                 "join", marks=[split, split + 1])


# ----- chapter 2: words ---------------------------------------------------------

def _tokens(line):
    """(start, end) of each word: letters, digits and underscores."""
    out, i = [], 0
    while i < len(line):
        if edits._kind(line[i]) == "word":
            j = i
            while j < len(line) and edits._kind(line[j]) == "word":
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def _all_lines(track):
    out = []
    for kit in kits(track, "pool"):
        out.extend((kit, line) for line in kit.pool)
    for kit in kits(track, "ordered"):
        for seq in kit.ordered:
            out.extend((kit, line) for line in seq)
    return out


def _word_drill(rng, level, track, skill, make):
    """Break one line of a real file, so that the skill fixes it exactly.

    make(rng, line) returns (broken line, cursor column, task) or None. The
    exercise is kept only if the simulator turns the broken line back into
    the original.
    """
    for _ in range(200):
        kit, line = rng.choice(_all_lines(track))
        made = make(rng, line)
        if not made:
            continue
        broken, col, task = made
        around = [l for _, l in _all_lines(track) if _ is kit and l != line]
        context = rng.sample(around, min(len(around), 2 + level)) if around else []
        split = rng.randint(0, len(context))
        lines = context[:split] + [broken] + context[split:]
        start = edits.Buffer(lines, split, col)
        expected = edits.apply(skill, start)
        if expected.lines[split] != line or len(set(lines)) != len(lines):
            continue
        return Drill(skill, start, expected, [split], task, NOTES[skill], 1, kit.file,
                     kit.syntax)
    raise RuntimeError("no %s exercise for %s" % (skill, track))


def _repeat_word(rng, line):
    """A word typed twice: 'git push origin origin main'."""
    words = [t for t in _tokens(line) if t[1] - t[0] >= 2]
    choices = [t for t in words if t[1] < len(line) and line[t[1]] == " "]
    if not choices:
        return None
    a, b = rng.choice(choices)
    word = line[a:b]
    return line[:b] + " " + word + line[b:], word


def _delete_word_back(rng, line):
    made = _repeat_word(rng, line)
    if not made:
        return None
    broken, word = made
    # The cursor right after the repeat and its space: one press removes both
    col = broken.index(" " + word + " ", ) + len(word) + 2 if (" " + word + " ") in broken \
        else None
    if col is None:
        return None
    return broken, col, "%s is typed twice. Delete the repeat before the cursor." % code(word)


def _delete_word_forward(rng, line):
    made = _repeat_word(rng, line)
    if not made:
        return None
    broken, word = made
    at = broken.find(word + " " + word)
    if at < 0:
        return None
    return broken, at + len(word), "%s is typed twice. Delete the repeat after the cursor." % (
        code(word))


COMMENT = {"Python": ("#", ""), "Bash": ("#", ""), "YAML": ("#", ""),
           "JavaScript": ("//", ""), "SQL": ("--", ""), "CSS": ("/*", " */")}
LEFTOVERS = ["TODO: remove", "old value", "temporary", "debug only", "FIXME"]


def _comment_mark(syntax):
    for name, mark in COMMENT.items():
        if name in syntax:
            return mark
    return ("#", "")


def _delete_to_eol_factory(syntax_of):
    def make(rng, line):
        start, end = _comment_mark(syntax_of(line))
        junk = "  %s %s%s" % (start, rng.choice(LEFTOVERS), end)
        return line + junk, len(line), "Delete the leftover comment at the end of the line."
    return make


# The prompt a line would be pasted with, from a terminal, a REPL or a diff
# Each has more than one word, so deleting one word can't remove it all
PROMPTS = {"Bash": "deploy@web-1:~$ ", "Python": "In [3]: ", "SQL": "app=# ",
           "JavaScript": "node> "}


def _delete_to_bol_factory(syntax_of):
    def make(rng, line):
        return _delete_to_bol(rng, line, syntax_of(line))
    return make


def _delete_to_bol(rng, line, syntax):
    if line.startswith((" ", "-", "#", "$", ">", "+")):
        return None
    prompt = next((p for name, p in PROMPTS.items() if name in syntax), None)
    if not prompt:
        return None
    return prompt + line, len(prompt), (
        "This line was pasted with its %s prompt. Delete everything before the cursor."
        % code(prompt.strip()))


def _upper_case(rng, line):
    words = [t for t in _tokens(line)
             if line[t[0]:t[1]].isupper() and any(c.isalpha() for c in line[t[0]:t[1]])
             and t[1] - t[0] >= 2]
    if not words:
        return None
    a, b = rng.choice(words)
    word = line[a:b]
    broken = line[:a] + word.lower() + line[b:]
    return broken, rng.randint(a + 1, b - 1), "%s should be upper case, like the rest. Change it." % (
        code(word.lower()))


def _lower_case(rng, line):
    words = [t for t in _tokens(line)
             if line[t[0]:t[1]].islower() and t[1] - t[0] >= 3]
    if not words:
        return None
    a, b = rng.choice(words)
    word = line[a:b]
    broken = line[:a] + word.upper() + line[b:]
    return broken, rng.randint(a + 1, b - 1), "Caps Lock was on for %s. Make it lower case again." % (
        code(word.upper()))


def _transpose(rng, line):
    words = [t for t in _tokens(line) if t[1] - t[0] >= 4
             and line[t[0]:t[1]].isalpha()]
    if not words:
        return None
    a, b = rng.choice(words)
    i = rng.randint(a + 1, b - 2)
    if line[i] == line[i + 1]:
        return None
    broken = line[:i] + line[i + 1] + line[i] + line[i + 2:]
    typo = broken[a:b]
    return broken, i + 1, "Fix the typo in %s: the cursor is between the swapped letters." % (
        code(typo))


NOTES = {
    "delete_word_back": "delete the word before",
    "delete_word_forward": "delete the word after",
    "delete_to_eol": "delete to the end",
    "delete_to_bol": "delete to the start",
    "upper_case": "upper case",
    "lower_case": "lower case",
    "transpose": "swap",
    "indent": "indent",
    "unindent": "unindent",
    "indent_selection": "indent",
    "toggle_comment": "comment",
    "sort_lines": "sort",
    "wrap_lines": "wrap",
    "close_tag": "close the tag",
    "find_under_expand": "start here",
    "quick_skip": "start here",
    "quick_find_all": "start here",
    "split_into_lines": "selected",
    "column_select_down": "start here",
    "column_select_up": "start here",
    "soft_undo": "start here",
    "find": "search this file",
    "use_selection_for_find": "start here",
    "find_next": "start here",
    "find_prev": "start here",
    "quick_find": "start here",
    "incremental_find": "search this file",
    "find_all": "search this file",
    "replace_all": "search this file",
    "goto_anything": "",
    "goto_symbol": "",
    "goto_line": "",
    "jump_back": "you are here",
    "jump_forward": "you are here",
    "goto_symbol_in_project": "",
    "goto_definition": "on the name",
    "goto_reference": "on the name",
    "next_tab": "", "prev_tab": "", "close_tab": "", "reopen_closed_tab": "", "new_file": "",
    "layout_two_columns": "", "layout_single": "", "focus_group_1": "", "focus_group_2": "",
    "move_to_group_1": "", "move_to_group_2": "", "toggle_side_bar": "", "add_tab_right": "",
    "unselect_other_tabs": "",
    "fold": "fold this", "unfold": "unfold this", "fold_all": "", "unfold_all": "",
    "next_modification": "changed", "prev_modification": "changed",
    "toggle_inline_diff": "changed", "revert_hunk": "revert this",
    "command_palette": "", "console": "", "toggle_spell_check": "", "auto_complete": "finish this",
    "paste_from_history": "paste here", "find_in_files": "", "next_result": "",
    "prev_result": "",
}


def _syntax_of_kit_line(track):
    syntax = {}
    for kit, line in _all_lines(track):
        syntax.setdefault(line, kit.syntax)
    return lambda line: syntax.get(line, PLAIN)


def delete_word_back(rng, level, track):
    return _word_drill(rng, level, track, "delete_word_back", _delete_word_back)


def delete_word_forward(rng, level, track):
    return _word_drill(rng, level, track, "delete_word_forward", _delete_word_forward)


def delete_to_eol(rng, level, track):
    return _word_drill(rng, level, track, "delete_to_eol",
                       _delete_to_eol_factory(_syntax_of_kit_line(track)))


def delete_to_bol(rng, level, track):
    return _word_drill(rng, level, track, "delete_to_bol",
                       _delete_to_bol_factory(_syntax_of_kit_line(track)))


def upper_case(rng, level, track):
    return _word_drill(rng, level, track, "upper_case", _upper_case)


def lower_case(rng, level, track):
    return _word_drill(rng, level, track, "lower_case", _lower_case)


def transpose(rng, level, track):
    return _word_drill(rng, level, track, "transpose", _transpose)


# ----- chapter 3: tidy code -------------------------------------------------------

# Code with blocks, for indenting: (file, syntax, tracks, lines)
BLOCKS = [
    ("app.py", "python", ("python",),
     ["def main():", "    config = load_config()", "    db = connect(config.database_url)",
      "    report = build_report(db.fetch_users())", "    send_report(report)", "",
      "main()"]),
    ("app.py", "python", ("python",),
     ["for user in users:", "    if user.is_active:", "        send_digest(user)",
      "    user.last_seen = now()", "    db.save(user)", "", "db.commit()"]),
    ("app.js", "javascript", ("web",),
     ["async function loadUsers() {", "    const res = await fetch('/api/users');",
      "    const data = await res.json();", "    render(data.items);", "}", "",
      "loadUsers();"]),
    ("app.js", "javascript", ("web",),
     ["app.get('/health', (req, res) => {", "    const uptime = process.uptime();",
      "    res.json({ ok: true, uptime });", "});", "", "app.listen(PORT);"]),
    ("deploy.sh", "bash", ("ops",),
     ["deploy() {", "    git pull --rebase", "    npm ci", "    npm run build",
      "    sudo systemctl restart app", "}", "", "deploy"]),
    ("deploy.sh", "bash", ("ops",),
     ["for host in web-1 web-2 web-3; do", "    ssh \"$host\" 'sudo apt update'",
      "    ssh \"$host\" 'sudo systemctl restart nginx'", "done", "",
      "echo 'All hosts updated'"]),
    ("app.py", "python", ("python",),
     ["def load_config(path):", "    with open(path) as f:", "        data = json.load(f)",
      "    data.setdefault('debug', False)", "    return Config(**data)", "",
      "config = load_config('settings.json')"]),
    ("app.py", "python", ("python",),
     ["try:", "    response = requests.get(url, timeout=10)",
      "    response.raise_for_status()", "except requests.Timeout:",
      "    log.warning('Timed out: %s', url)", "    retry(url)", "", "log.info('Done')"]),
    ("tests/test_report.py", "python", ("python",),
     ["def test_report_counts_active_users():", "    users = [User(active=True), User()]",
      "    report = build_report(users)", "    assert report.active == 1",
      "    assert report.total == 2", "", "test_report_counts_active_users()"]),
    ("app.js", "javascript", ("web",),
     ["if (!user) {", "    showLogin();", "    track('login_shown');", "    return;", "}", "",
      "renderDashboard(user);"]),
    ("app.js", "javascript", ("web",),
     ["for (const item of cart.items) {", "    total += item.price * item.quantity;",
      "    count += item.quantity;", "    log(item.name);", "}", "", "showTotal(total);"]),
    ("app.test.js", "javascript", ("web",),
     ["test('adds the price of every item', () => {",
      "    const cart = { items: [{ price: 2 }, { price: 3 }] };",
      "    const total = sumPrices(cart);", "    expect(total).toBe(5);", "});", "",
      "runTests();"]),
    ("backup.sh", "bash", ("ops",),
     ["backup() {", "    pg_dump app > /backups/app.sql", "    gzip -f /backups/app.sql",
      "    aws s3 cp /backups/app.sql.gz s3://example-backups/", "}", "", "backup"]),
    ("deploy.sh", "bash", ("ops",),
     ["if [ \"$APP_ENV\" = production ]; then", "    npm run build",
      "    sudo systemctl restart app", "    notify 'Deployed to production'", "fi", "",
      "echo 'Done'"]),
    ("healthcheck.sh", "bash", ("ops",),
     ["while true; do", "    curl -fsS http://localhost:8080/health || alert",
      "    date >> /var/log/healthcheck.log", "    sleep 60", "done", "",
      "echo 'Stopped'"]),
]

# Lines too long for the ruler: (file, syntax, tracks, line)
LONG = [
    ("app.py", "python", ("python",),
     "# Retry failed payments up to three times before marking the order as failed and "
     "emailing the customer."),
    ("app.py", "python", ("python",),
     "# Load the settings from the environment first, so that tests can override them "
     "without touching the config file."),
    ("app.js", "javascript", ("web",),
     "// Cache the user list for five minutes: the dashboard asks for it on every page "
     "load and it rarely changes."),
    ("app.js", "javascript", ("web",),
     "// Debounce the search box so that we send one request when the user stops typing, "
     "not one per key press."),
    ("deploy.sh", "bash", ("ops",),
     "# Restart the app only after the build succeeds, so that a broken build never "
     "replaces the running version."),
    ("deploy.sh", "bash", ("ops",),
     "# Keep thirty days of logs: older files are compressed and uploaded to the backup "
     "bucket before they are deleted."),
    ("README.md", "markdown", ("python", "web", "ops"),
     "Run the test suite before you open a pull request, and add a test for every bug you "
     "fix so that it stays fixed."),
    ("README.md", "markdown", ("python", "web", "ops"),
     "The app reads its settings from environment variables, so the same build runs in "
     "development, staging and production."),
    ("app.py", "python", ("python",),
     "# Parse the CSV in chunks: the nightly export can be several gigabytes, which is "
     "more than the worker has memory for."),
    ("app.py", "python", ("python",),
     "# Use the replica for reports so that long queries never slow down the database "
     "that serves the website."),
    ("app.js", "javascript", ("web",),
     "// Prefetch the next page while the user reads this one, so that clicking Next "
     "feels instant on slow connections."),
    ("app.js", "javascript", ("web",),
     "// Keep the form values in local storage, so that a refresh or a crash never loses "
     "what the user typed."),
    ("deploy.sh", "bash", ("ops",),
     "# Drain the node from the load balancer first, so that requests in flight finish "
     "before the service restarts."),
    ("ci.yml", "yaml", ("web", "ops"),
     "# Run the slow end-to-end tests only on the main branch, to keep pull request checks "
     "under five minutes."),
    ("README.md", "markdown", ("python", "web", "ops"),
     "If the build fails on your machine but passes in CI, delete the cache folder and the "
     "virtual environment, then try again."),
    ("CHANGELOG.md", "markdown", ("python", "web", "ops"),
     "Search results now load as you type, and the filters remember what you chose the "
     "last time you searched."),
]
WRAP_WIDTHS = (48, 56, 64, 72)

HTML_KIT = Kit("index.html", "html", ("python", "web", "ops"),
               pool=["<title>Release notes</title>", "<h1>What's new</h1>",
                     "<li>Faster search</li>", "<li>Dark mode</li>",
                     "<p>Sign in to see your dashboard.</p>", "<button>Save changes</button>",
                     "<a href=\"/docs\">Read the docs</a>", "<td>Pending</td>",
                     "<label>Email</label>", "<strong>Note:</strong>"])


def _for_track(items, track):
    return [i for i in items if track == "mix" or track in i[2]] or list(items)


def _block_drill(rng, level, track, skill):
    file, syntax, _, lines = rng.choice(_for_track(BLOCKS, track))
    lines = list(lines)
    body = [i for i, line in enumerate(lines) if line.startswith("    ")]
    top = [i for i, line in enumerate(lines) if line and not line.startswith((" ", "}"))
           and i > 0 and not line.endswith(("{", ":", "do"))]
    task_note = None
    if skill == "indent":
        row = rng.choice(body)
        lines[row] = lines[row][4:]
        task = "This line belongs inside the block above it. Indent it: %s." % code(
            lines[row].strip())
        sels = None
    elif skill == "unindent":
        if top and rng.random() < 0.5:
            row = rng.choice(top)
            lines[row] = "    " + lines[row]
            task = ("This line should run at the top level, not inside the block. "
                    "Unindent it: %s." % code(lines[row].strip()))
        else:
            row = rng.choice(body)
            lines[row] = "    " + lines[row]
            task = "This line is indented one level too far. Unindent it: %s." % code(
                lines[row].strip())
        sels = None
    else:
        runs = [i for i in body if i + 1 in body]
        first = rng.choice(runs)
        last = first + 1
        if last + 1 in body and rng.random() < 0.5:
            last += 1
        for r in range(first, last + 1):
            lines[r] = lines[r][4:]
        row = first
        sels = [((first, 0), (last, len(lines[last])))]
        task = "These %d lines belong inside the block. They're selected: indent them " \
               "together." % (last - first + 1)
        task_note = "indent these"
    kit_syntax = SYNTAX[syntax]
    # The cursor inside the line's text, never at the edge of its indentation,
    # where deleting a word would remove the same spaces
    indent_len = len(lines[row]) - len(lines[row].lstrip(" "))
    col = rng.randint(indent_len + 1, len(lines[row])) if lines[row].strip() else 0
    start = edits.Buffer(lines, row, col, sels=sels, syntax=kit_syntax)
    expected = edits.apply(skill, start)
    marks = list(range(row, (sels[0][1][0] if sels else row) + 1))
    return Drill(skill, start, expected, marks, task, task_note or NOTES[skill], 1, file,
                 kit_syntax)


def indent(rng, level, track):
    return _block_drill(rng, level, track, "indent")


def unindent(rng, level, track):
    return _block_drill(rng, level, track, "unindent")


def indent_selection(rng, level, track):
    return _block_drill(rng, level, track, "indent_selection")


def toggle_comment(rng, level, track):
    for _ in range(200):
        kit = rng.choice([k for k in kits(track, "pool") + kits(track, "ordered")
                          if edits.comment_marks(k.syntax)])
        pool = kit.pool or rng.choice(kit.ordered)
        lines = _sample(rng, pool, 3 + level, 5 + level)
        row = rng.randint(0, len(lines) - 1)
        if kit.debug and rng.random() < 0.5:
            line = rng.choice(kit.debug)
            lines.insert(row, line)
            task = "Comment out this line for now, without deleting it: %s." % code(line)
        elif rng.random() < 0.5:
            task = "Comment out this line for now, without deleting it: %s." % code(
                lines[row])
        else:
            original = lines[row]
            start = edits.Buffer([original], 0, 0, syntax=kit.syntax)
            lines[row] = edits.toggle_comment(start).lines[0]
            task = "Bring back the commented-out %s." % code(original)
        if len(set(lines)) != len(lines):
            continue
        # The cursor inside the text, past any comment mark, where no other
        # shortcut could do the same
        line = lines[row]
        lead = len(line) - len(line.lstrip(" #/-*"))
        col = rng.randint(lead + 1, len(line)) if lead < len(line) else len(line)
        start = edits.Buffer(lines, row, col, syntax=kit.syntax)
        expected = edits.apply("toggle_comment", start)
        if expected.lines == start.lines:
            continue
        return Drill("toggle_comment", start, expected, [row], task, NOTES["toggle_comment"], 1,
                     kit.file, kit.syntax)
    raise RuntimeError("no comment exercise")


SORTABLE = ("requirements.txt", ".gitignore", "app.py", "app.js", ".env", "styles.css")


def sort_lines(rng, level, track):
    choices = [k for k in kits(track, "pool") if k.file in SORTABLE] or \
        [k for k in KITS if k.file in SORTABLE]
    for _ in range(100):
        kit = rng.choice(choices)
        lines = _sample(rng, kit.pool, 4 + level, 6 + level)
        # At least three lines out of place, or moving one line would do
        if sum(a != b for a, b in zip(lines, sorted(lines, key=str.lower))) < 3:
            continue
        if level >= 1 and kit.ordered:
            # Sort only the block, with code after it: the block is selected
            after = _run(rng, rng.choice(kit.ordered), 2, 3)
            all_lines = lines + [""] + after
            sels = [((0, 0), (len(lines) - 1, len(lines[-1])))]
            task = "Sort the selected lines of %s alphabetically, and only those." % (
                code(kit.file))
        else:
            all_lines = lines
            sels = None
            task = "Sort %s alphabetically: nothing needs selecting." % code(kit.file)
        start = edits.Buffer(all_lines, 0, 0, sels=sels, syntax=kit.syntax)
        expected = edits.apply("sort_lines", start)
        return Drill("sort_lines", start, expected, list(range(len(lines))), task,
                     NOTES["sort_lines"], 1, kit.file, kit.syntax)
    raise RuntimeError("no sort exercise")


def wrap_lines(rng, level, track):
    file, syntax, _, line = rng.choice(_for_track(LONG, track))
    kit_syntax = SYNTAX[syntax]
    width = rng.choice(WRAP_WIDTHS)
    start = edits.Buffer([line], 0, rng.randint(0, 20), syntax=kit_syntax, wrap_width=width)
    expected = edits.apply("wrap_lines", start)
    return Drill("wrap_lines", start, expected, [0],
                 "This line runs past the ruler. Wrap it so every line fits.",
                 NOTES["wrap_lines"], 1, file, kit_syntax,
                 settings={"rulers": [width], "wrap_width": width})


def close_tag(rng, level, track):
    lines = _sample(rng, HTML_KIT.pool, 3 + level, 5 + level)
    row = rng.randint(0, len(lines) - 1)
    line = lines[row]
    cut = line.rindex("</")
    tag = line[cut:]
    lines[row] = line[:cut]
    start = edits.Buffer(lines, row, cut, syntax=HTML_KIT.syntax)
    expected = edits.apply("close_tag", start)
    return Drill("close_tag", start, expected, [row],
                 "This element is missing its %s. Close it." % code(tag),
                 NOTES["close_tag"], 1, HTML_KIT.file, HTML_KIT.syntax)


# ----- chapter 4: selections ----------------------------------------------------------

# Multi-line brackets, for jumping to the one that closes a block
BRACKET_BLOCKS = [
    ("app.py", "python", ("python",),
     ["settings = {", "    'debug': False,", "    'port': 8000,", "    'workers': 4,", "}", "",
      "app.run(**settings)"]),
    ("app.py", "python", ("python",),
     ["ALLOWED_HOSTS = [", "    'example.com',", "    'www.example.com',",
      "    'api.example.com',", "]", "", "check_hosts(ALLOWED_HOSTS)"]),
]


def _lines_with(track, test):
    """(kit, line) pairs from the track's files where test(line) holds.

    Falls back to every file when the track has none.
    """
    return [(k, l) for k, l in _all_lines(track) if test(l)] or \
        [(k, l) for k, l in _all_lines("mix") if test(l)]


def _in_file(rng, kit, line, level, track):
    """The line among a few others from its file: (lines, row)."""
    around = [l for k, l in _all_lines(track) if k is kit and l != line]
    context = rng.sample(around, min(len(around), 2 + level)) if around else []
    split = rng.randint(0, len(context))
    return context[:split] + [line] + context[split:], split


def _select_drill(skill, rng, kit, lines, row, col, task, note, times=1, sels=None):
    start = edits.Buffer(lines, row, col, sels=sels, syntax=kit.syntax)
    expected = edits.apply(skill, start, times)
    return Drill(skill, start, expected, [row], task, note, times, kit.file, kit.syntax)


def expand_to_line(rng, level, track):
    kit, line = rng.choice(_all_lines(track))
    lines, row = _in_file(rng, kit, line, level, track)
    times = 2 if level == 2 and row < len(lines) - 1 else 1
    task = "Select the outlined line, newline and all." if times == 1 else \
        "Select the outlined line and the one below it: press it twice."
    return _select_drill("expand_to_line", rng, kit, lines, row, rng.randint(0, len(line)),
                         task, "select this line", times)


def _inside_brackets(line):
    return [(o, c) for o, c in edits._bracket_pairs(line) if c - o > 2]


def _free_columns(line, o, c):
    """Columns inside the pair (o, c) that are not inside or next to a smaller pair.

    A cursor right before an inner bracket, or right after one, counts as
    inside that pair in Sublime Text.
    """
    inner = [(a, b) for a, b in edits._bracket_pairs(line) if o < a and b < c]
    return [col for col in range(o + 1, c) if not any(a <= col <= b + 1 for a, b in inner)]


def expand_to_brackets(rng, level, track):
    kit, line = rng.choice(_lines_with(track, _inside_brackets))
    o, c = rng.choice(_inside_brackets(line))
    lines, row = _in_file(rng, kit, line, level, track)
    # Not inside an inner pair such as json(): there, the inner pair is selected
    col = rng.choice(_free_columns(line, o, c))
    return _select_drill("expand_to_brackets", rng, kit, lines, row, col,
                         "Select everything between %s and %s around the cursor." % (
                             code(line[o]), code(line[c])), "select inside")


def _plain_strings(line):
    """Strings with no placeholders inside: in those, the string is the scope.

    `%d`, `$host` or `{name}` inside a string are scopes of their own.
    """
    # Not inside brackets, such as a Dockerfile's CMD ["node", "app.js"]: there
    # the whole list is the scope
    return [(s, e) for s, e in edits._string_spans(line)
            if e - s > 4 and not any(c in line[s:e] for c in "%${}\\")
            and not (line.lstrip().split(" ")[0] in DOCKER_LISTS and "[" in line[:s])]


DOCKER_LISTS = ("CMD", "ENTRYPOINT", "RUN", "SHELL", "VOLUME")


def expand_to_scope(rng, level, track):
    kit, line = rng.choice(_lines_with(track, _plain_strings))
    s, e = rng.choice(_plain_strings(line))
    lines, row = _in_file(rng, kit, line, level, track)
    # Away from the quotes: next to one, the quote itself is the innermost scope
    return _select_drill("expand_to_scope", rng, kit, lines, row, rng.randint(s + 2, e - 2),
                         "Select the whole string %s, quotes and all." % code(line[s:e]),
                         "select the string")


def _smart_spots(line):
    """Cursor columns inside a word that sits inside brackets, outside strings."""
    spots = []
    for o, c in _inside_brackets(line):
        for a, b in _tokens(line[o + 1:c]):
            a, b = a + o + 1, b + o + 1
            if b - a >= 2 and not edits._in_string(line, a):
                spots.extend(range(a + 1, b))
    return spots


def expand_smart(rng, level, track):
    """Expand until everything inside the brackets is selected.

    How many presses that takes depends on the language (SQL stops at the list
    item first, Python doesn't), so only the final selection is checked.
    """
    kit, line = rng.choice(_lines_with(track, _smart_spots))
    lines, row = _in_file(rng, kit, line, level, track)
    col = rng.choice(_smart_spots(line))
    start = edits.Buffer(lines, row, col, syntax=kit.syntax)
    expected = edits.expand_to_brackets(start)
    drill = Drill("expand_smart", start, expected, [row],
                  "Press it until everything inside the brackets is selected. Each press "
                  "grows the selection a step.", "expand", 2, kit.file, kit.syntax)
    drill.until = True
    return drill


def select_all(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 3 + level, 5 + level)
    row = rng.randint(0, len(lines) - 1)
    return _select_drill("select_all", rng, kit, lines, row, rng.randint(0, len(lines[row])),
                         "Select everything in %s." % code(kit.file), "select all")


def goto_matching_bracket(rng, level, track):
    blocks = [b for b in _for_track(BLOCKS + BRACKET_BLOCKS, track)
              if any(l.rstrip().endswith(("{", "[", "(")) for l in b[3])]
    if blocks and rng.random() < 0.7:
        file, syntax, _, lines = rng.choice(blocks)
        lines = list(lines)
        row = [i for i, l in enumerate(lines) if l.rstrip().endswith(("{", "[", "("))][0]
        col = len(lines[row].rstrip()) - 1
        kit = Kit(file, syntax, ())
    else:
        kit, line = rng.choice(_lines_with(track, lambda l: any(
            c < len(l) - 2 for o, c in _inside_brackets(l))))
        o, c = rng.choice([p for p in _inside_brackets(line) if p[1] < len(line) - 2])
        lines, row = _in_file(rng, kit, line, level, track)
        col = o
    return _select_drill("goto_matching_bracket", rng, kit, lines, row, col,
                         "The cursor is just before an opening bracket. Jump to the one that "
                         "closes it.", "jump to its partner")


def line_start(rng, level, track):
    if rng.random() < 0.5:
        file, syntax, _, lines = rng.choice(_for_track(BLOCKS, track))
        lines = list(lines)
        row = rng.choice([i for i, l in enumerate(lines) if l.startswith("    ")])
        kit = Kit(file, syntax, ())
    else:
        kit, line = rng.choice(_all_lines(track))
        lines, row = _in_file(rng, kit, line, level, track)
    indent = len(lines[row]) - len(lines[row].lstrip())
    return _select_drill("line_start", rng, kit, lines, row,
                         rng.randint(indent + 2, len(lines[row])),
                         "Jump to where the text on the outlined line starts.", "to the start")


def line_end(rng, level, track):
    kit, line = rng.choice(_all_lines(track))
    lines, row = _in_file(rng, kit, line, level, track)
    return _select_drill("line_end", rng, kit, lines, row, rng.randint(0, len(line) - 2),
                         "Jump to the end of the outlined line.", "to the end")


# ----- chapter 5: multiple cursors ----------------------------------------------------

# Code where a name comes up several times: (file, syntax, tracks, lines, name, new name)
RENAMES = [
    ("app.py", "python", ("python",),
     ["for user in users:", "    send_welcome(user)", "    log.info(user.email)",
      "    user.notified = True"], "user", "member"),
    ("app.py", "python", ("python",),
     ["total = 0", "for item in cart:", "    total += item.price", "print(total)"],
     "total", "subtotal"),
    ("app.py", "python", ("python",),
     ["config = load_config()", "db = connect(config.database_url)", "if config.debug:",
      "    print(config)"], "config", "settings"),
    ("report.sql", "sql", ("python", "web"),
     ["SELECT name, email FROM users", "WHERE users.active = 1", "ORDER BY users.name;"],
     "users", "customers"),
    ("app.js", "javascript", ("web",),
     ["const total = cart.items.length;", "render(total);", "log('Items:', total);"],
     "total", "count"),
    ("app.js", "javascript", ("web",),
     ["const user = await getUser(id);", "if (!user) return;", "greet(user.name);",
      "track(user.id);"], "user", "account"),
    ("styles.css", "css", ("web",),
     ["color: #1f2328;", "border-color: #1f2328;", "outline: 1px solid #1f2328;"],
     "1f2328", "0969da"),
    ("deploy.sh", "bash", ("ops",),
     ["HOST=web-1", "ssh $HOST uptime", "scp app.tar.gz $HOST:/srv/app/",
      "ssh $HOST 'sudo systemctl restart app'"], "HOST", "TARGET"),
    ("nginx.conf", "plain", ("ops",),
     ["server_name example.com;", "return 301 https://example.com$request_uri;",
      "ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;"],
     "example", "mysite"),
    ("docker-compose.yml", "yaml", ("ops",),
     ["services:", "  web:", "    image: app:latest", "    depends_on: [db]", "  db:",
      "    image: postgres:16"], "db", "database"),
]

# A name to rename everywhere but one place: (…, which occurrence to leave)
SKIPS = [
    ("app.py", "python", ("python",),
     ["user = current_user()", "log.info('user signed in')", "notify(user)"],
     "user", "member", 1),
    ("app.js", "javascript", ("web",),
     ["let price = 10;", "// the price is in euros", "total += price;"], "price", "cost", 1),
    ("deploy.sh", "bash", ("ops",),
     ["PORT=8080", "# PORT is also set in the Dockerfile", "curl localhost:$PORT/health"],
     "PORT", "APP_PORT", 1),
    ("report.sql", "sql", ("python", "web", "ops"),
     ["SELECT status FROM orders", "-- status is NULL for drafts", "WHERE status = 'paid';"],
     "status", "state", 1),
]

# Lines to end the same way: (file, syntax, tracks, lines, what to type at each end)
ENDINGS = [
    ("styles.css", "css", ("web",),
     ["color: #1f2328", "margin: 0 auto", "padding: 1rem 2rem", "line-height: 1.5"], ";"),
    ("app.py", "python", ("python",),
     ["'debug': False", "'port': 8000", "'workers': 4", "'log_level': 'info'"], ","),
    ("app.js", "javascript", ("web",),
     ["'apples'", "'bread'", "'milk'", "'eggs'"], ","),
    ("crontab", "bash", ("ops",),
     ["0 3 * * * /usr/local/bin/backup.sh", "*/5 * * * * /usr/local/bin/healthcheck.sh",
      "15 4 * * * /usr/local/bin/renew-certs.sh"], " >> /var/log/cron.log 2>&1"),
    ("report.sql", "sql", ("python", "ops"),
     ["CREATE INDEX idx_users_email ON users (email)",
      "CREATE INDEX idx_orders_user ON orders (user_id)",
      "CREATE INDEX idx_orders_status ON orders (status)"], ";"),
]

# Lines to start the same way: (file, syntax, tracks, lines, what to type at each start)
STARTS = [
    ("TODO.md", "markdown", ("python", "web", "ops"),
     ["Write the migration", "Update the docs", "Ask for a review", "Deploy to staging"],
     "- [ ] "),
    (".env", "bash", ("ops",),
     ["DATABASE_URL=postgres://localhost:5432/app", "DEBUG=false", "PORT=8000",
      "LOG_LEVEL=info"], "export "),
    ("app.py", "python", ("python",),
     ["print(response.status_code)", "print(response.headers)", "print(response.text)"],
     "# "),
    ("app.js", "javascript", ("web",),
     ["console.log(user);", "console.log(cart);", "console.log(total);"], "// "),
]


def _rename_drill(skill, rng, track, task, steps_for, least=2):
    choices = [r for r in _for_track(RENAMES, track)
               if len(edits._occurrences(edits.Buffer(r[3]), r[4], True)) >= least] or \
        [r for r in RENAMES if len(edits._occurrences(edits.Buffer(r[3]), r[4], True)) >= least]
    file, syntax, _, lines, word, new = rng.choice(choices)
    kit_syntax = SYNTAX[syntax]
    start = edits.Buffer(list(lines), 0, 0, syntax=kit_syntax)
    hits = edits._occurrences(start, word, True)
    first = start.point(hits[0])
    start.cursor(first[0], first[1] + rng.randint(0, len(word) - 1))
    steps = steps_for(len(hits)) + [("type", new)]
    expected = edits.run_steps(start, steps)
    drill = Drill(skill, start, expected, [first[0]], task % (code(word), code(new), len(hits)),
                  NOTES[skill], 1, file, kit_syntax)
    drill.steps = steps
    return drill


def find_under_expand(rng, level, track):
    return _rename_drill(
        "find_under_expand", rng, track,
        "Rename %s to %s everywhere here: press the shortcut until all %d are selected, then "
        "type the new name.", lambda n: [("skill", "find_under_expand", n)])


def quick_find_all(rng, level, track):
    return _rename_drill(
        "quick_find_all", rng, track,
        "Rename %s to %s: select all %d at once, then type the new name.",
        lambda n: [("skill", "quick_find_all", 1)])


def soft_undo(rng, level, track):
    return _rename_drill(
        "soft_undo", rng, track,
        "Rename only the first two %s to %s (there are %d): select three with next "
        "occurrence, take the third back with soft undo, then type.",
        lambda n: [("skill", "find_under_expand", 3), ("skill", "soft_undo", 1)], least=3)


def quick_skip(rng, level, track):
    file, syntax, _, lines, word, new, skip = rng.choice(_for_track(SKIPS, track))
    kit_syntax = SYNTAX[syntax]
    start = edits.Buffer(list(lines), 0, 0, syntax=kit_syntax)
    hits = edits._occurrences(start, word, True)
    first = start.point(hits[0])
    start.cursor(first[0], first[1] + rng.randint(0, len(word) - 1))
    steps = [("skill", "find_under_expand", skip + 1), ("skill", "quick_skip", 1)]
    if len(hits) > skip + 2:
        steps.append(("skill", "find_under_expand", len(hits) - skip - 2))
    steps.append(("type", new))
    expected = edits.run_steps(start, steps)
    drill = Drill("quick_skip", start, expected, [first[0]],
                  "Rename %s to %s, except the one on line %d: select with next occurrence, "
                  "and when that one is selected, skip it. Then type." % (
                      code(word), code(new), start.point(hits[skip])[0] + 1),
                  NOTES["quick_skip"], 1, file, kit_syntax)
    drill.steps = steps
    return drill


def split_into_lines(rng, level, track):
    file, syntax, _, lines, ending = rng.choice(_for_track(ENDINGS, track))
    kit_syntax = SYNTAX[syntax]
    lines = rng.sample(lines, len(lines))
    last = len(lines) - 1
    start = edits.Buffer(lines, sels=[((0, 0), (last, len(lines[last])))], syntax=kit_syntax)
    steps = [("skill", "split_into_lines", 1), ("key", "right"), ("type", ending)]
    expected = edits.run_steps(start, steps)
    drill = Drill("split_into_lines", start, expected, list(range(len(lines))),
                  "Add %s at the end of every selected line: split the selection into lines, "
                  "press the Right arrow, then type it." % code(ending),
                  NOTES["split_into_lines"], 1, file, kit_syntax)
    drill.steps = steps
    return drill


def _column_drill(skill, rng, track, down):
    file, syntax, _, lines, prefix = rng.choice(_for_track(STARTS, track))
    kit_syntax = SYNTAX[syntax]
    lines = rng.sample(lines, len(lines))
    row = 0 if down else len(lines) - 1
    start = edits.Buffer(lines, row, 0, syntax=kit_syntax)
    steps = [("skill", skill, len(lines) - 1), ("type", prefix)]
    expected = edits.run_steps(start, steps)
    where = "below" if down else "above"
    drill = Drill(skill, start, expected, list(range(len(lines))),
                  "Add %s at the start of every line: add a cursor on each line %s, then type "
                  "it once." % (code(prefix.strip() or prefix), where),
                  NOTES[skill], 1, file, kit_syntax)
    drill.steps = steps
    return drill


def column_select_down(rng, level, track):
    return _column_drill("column_select_down", rng, track, True)


def column_select_up(rng, level, track):
    return _column_drill("column_select_up", rng, track, False)


# ----- chapter 6: find and replace -----------------------------------------------------

def _find_snippet(rng, track, whole_only=False):
    """A snippet with a name used several times, the cursor before the first use.

    whole_only: every match of the name is a whole word with the same case, so
    the Find panel, whole-word search and case all agree on what it finds.
    """
    options = []
    for item in _for_track(RENAMES, track) + list(RENAMES):
        file, syntax, _, lines, word, new = item
        b = edits.Buffer(list(lines), syntax=SYNTAX[syntax])
        if whole_only and len(edits._matches(b, word)) != len(edits._occurrences(b, word, True)):
            continue
        if len(edits._occurrences(b, word, True)) >= 2:
            options.append(item)
    return rng.choice(options[:len(_for_track(RENAMES, track))] or options)


def _find_drill(skill, rng, track, task, steps, play, at_word=True, whole_only=True,
                any_match=False, select_last=False):
    file, syntax, _, lines, word, new = _find_snippet(rng, track, whole_only)
    kit_syntax = SYNTAX[syntax]
    start = edits.Buffer(list(lines), 0, 0, syntax=kit_syntax)
    hits = edits._occurrences(start, word, True)
    first = start.point(hits[0])
    if select_last:
        # The last one selected: from inside a word, going back finds that
        # same word first
        first = start.point(hits[-1])
        start.select([(first, start.point(hits[-1] + len(word)))])
    elif at_word:
        start.cursor(first[0], first[1] + rng.randint(1, len(word) - 1))
    fill = lambda x: tuple(p.replace("{word}", word).replace("{new}", new)
                           if isinstance(p, str) else p for p in x)
    steps, play = [fill(x) for x in steps], [fill(x) for x in play]
    expected = edits.run_steps(start, steps)
    drill = Drill(skill, start, expected, [first[0]],
                  task.replace("{word}", code(word)).replace("{new}", code(new)),
                  NOTES[skill], 1, file, kit_syntax)
    drill.steps, drill.play = steps, play
    if any_match:
        drill.any_match = word
    return drill


def find(rng, level, track):
    return _find_drill(
        "find", rng, track,
        "Find {word}: open the Find panel, type it, press Return, then Escape.",
        [("find", "{word}")],
        [("skill", "find"), ("type", "{word}"), ("key", "enter"), ("key", "escape")],
        at_word=False, any_match=True)


def use_selection_for_find(rng, level, track):
    return _find_drill(
        "use_selection_for_find", rng, track,
        "Search for the word at the cursor without typing it, then jump to where it's next "
        "used with Find next.",
        [("skill", "use_selection_for_find", 1), ("skill", "find_next", 1)],
        [("skill", "use_selection_for_find"), ("skill", "find_next")])


def find_next(rng, level, track):
    return _find_drill(
        "find_next", rng, track,
        "Use the word at the cursor for searching, then jump to its next use twice: two "
        "presses of Find next.",
        [("skill", "use_selection_for_find", 1), ("skill", "find_next", 2)],
        [("skill", "use_selection_for_find"), ("skill", "find_next"), ("skill", "find_next")])


def find_prev(rng, level, track):
    drill = _find_drill(
        "find_prev", rng, track,
        "{word} is selected. Use it for searching, then jump back to where it was used "
        "before: Find previous.",
        [("skill", "use_selection_for_find", 1), ("skill", "find_prev", 1)],
        [("skill", "use_selection_for_find"), ("skill", "find_prev")], select_last=True)
    return drill


def quick_find(rng, level, track):
    return _find_drill(
        "quick_find", rng, track,
        "Jump straight to the next {word}, no panel needed.",
        [("skill", "quick_find", 1)], [("skill", "quick_find")])


def incremental_find(rng, level, track):
    return _find_drill(
        "incremental_find", rng, track,
        "Find {word} as you type: open incremental find, type it, and press Return.",
        [("find", "{word}")],
        [("skill", "incremental_find"), ("type", "{word}"), ("key", "enter")],
        at_word=False)


def find_all(rng, level, track):
    return _find_drill(
        "find_all", rng, track,
        "Change every {word} to {new}: open Find, type {word}, select every match with Find "
        "all, then type {new}.",
        [("find_all", "{word}"), ("type", "{new}")],
        [("skill", "find"), ("type", "{word}"), ("skill", "find_all"), ("type", "{new}")],
        at_word=False, whole_only=True)


def replace_all(rng, level, track):
    return _find_drill(
        "replace_all", rng, track,
        "Replace every {word} with {new}: open the Replace panel, type {word}, press Tab, type "
        "{new}, then replace them all.",
        [("replace_all", "{word}", "{new}")],
        [("skill", "replace_panel"), ("type", "{word}"), ("key", "tab"), ("type", "{new}"),
         ("skill", "replace_all"), ("key", "escape")],
        at_word=False, whole_only=True)


# ----- chapter 7: goto anything -----------------------------------------------------

# A small project the tutor writes to disk, for jumping between files
PROJECT = {
    "app.py": "\n".join([
        "import json", "import logging", "", "log = logging.getLogger(__name__)", "", "",
        "def load_config(path):", "    with open(path) as f:", "        return json.load(f)",
        "", "", "def fetch_users(db):", "    return db.query('SELECT * FROM users')", "", "",
        "def build_report(users):", "    active = [u for u in users if u.is_active]",
        "    return {'total': len(users), 'active': len(active)}", "", "",
        "def send_report(report, to):", "    log.info('Sending the report to %s', to)",
        "    mail(to, json.dumps(report))", ""]),
    "main.py": "\n".join([
        "from app import load_config, fetch_users, build_report, send_report", "",
        "config = load_config('settings.json')", "users = fetch_users(config.db)",
        "report = build_report(users)", "send_report(report, to=config.admin_email)", ""]),
    "app.js": "\n".join([
        "export async function loadUsers() {", "    const res = await fetch('/api/users');",
        "    return res.json();", "}", "", "export function formatPrice(cents) {",
        "    return (cents / 100).toFixed(2);", "}", "", "export function renderCart(cart) {",
        "    const total = cart.items.reduce((sum, item) => sum + item.price, 0);",
        "    return `Total: ${formatPrice(total)}`;", "}", ""]),
    "index.js": "\n".join([
        "import { loadUsers, renderCart } from './app.js';", "",
        "const users = await loadUsers();", "document.body.textContent = renderCart(cart);",
        ""]),
    "deploy.sh": "\n".join([
        "#!/usr/bin/env bash", "set -euo pipefail", "", "build() {", "    npm ci",
        "    npm run build", "}", "", "restart() {", "    sudo systemctl restart app", "}", "",
        "check_health() {", "    curl -fsS http://localhost:8080/health", "}", ""]),
    "release.sh": "\n".join([
        "#!/usr/bin/env bash", "source ./deploy.sh", "", "build", "restart", "check_health",
        ""]),
    "report.sql": "\n".join(["SELECT team, COUNT(*) AS members", "FROM users",
                             "WHERE active = 1", "GROUP BY team;", ""]),
    "requirements.txt": "\n".join(["flask==3.0.3", "requests==2.32.3", "gunicorn==22.0.0", ""]),
    "Dockerfile": "\n".join(["FROM python:3.12-slim", "WORKDIR /app", "COPY . .",
                             "CMD [\"gunicorn\", \"app:app\"]", ""]),
    "README.md": "\n".join(["# Reports", "", "Builds the weekly user report and emails it.",
                            ""]),
    "styles.css": "\n".join(["body {", "    margin: 0 auto;", "    max-width: 72ch;", "}", ""]),
    "ci.yml": "\n".join(["name: CI", "on: [push]", ""]),
}
PROJECT_SYNTAX = {"py": "python", "js": "javascript", "sh": "bash", "sql": "sql",
                  "md": "markdown", "css": "css", "yml": "yaml"}

# Per track: (file the symbols are in, the file that uses them, the symbols)
PROJECT_CODE = {
    "python": ("app.py", "main.py", ["load_config", "fetch_users", "build_report",
                                     "send_report"]),
    "web": ("app.js", "index.js", ["loadUsers", "formatPrice", "renderCart"]),
    "ops": ("deploy.sh", "release.sh", ["build", "restart", "check_health"]),
}
FILES_BY_TRACK = {
    "python": ["app.py", "main.py", "report.sql", "requirements.txt", "README.md"],
    "web": ["app.js", "index.js", "styles.css", "ci.yml", "README.md"],
    "ops": ["deploy.sh", "release.sh", "Dockerfile", "ci.yml", "report.sql"],
}


def _syntax_for(name):
    ext = name.rsplit(".", 1)[-1] if "." in name else ""
    return SYNTAX[PROJECT_SYNTAX.get(ext, "plain")]


def _fuzzy(typed, name):
    """Whether Goto Anything would list name for typed: its letters in order."""
    rest = iter(name.lower())
    return all(c in rest for c in typed.lower())


def _letters_for(target, others, least=3):
    """The shortest start of target that lists only target in Goto Anything.

    "app" would list app.py and app.js, so the exercise suggests "app.p".
    """
    others = [o for o in others if o != target]
    for k in range(min(least, len(target)), len(target) + 1):
        if not any(_fuzzy(target[:k], o) for o in others):
            return target[:k]
    return target


def _symbols_in(names):
    """Every function defined in some project files (as _def_row finds them)."""
    found = []
    for name in names:
        for line in PROJECT[name].split("\n"):
            m = re.match(r"(?:def |export function |export async function )(\w+)\(|(\w+)\(\) \{",
                         line.strip())
            if m:
                found.append(m.group(1) or m.group(2))
    return found


def _code_for(track, rng):
    return PROJECT_CODE[track] if track in PROJECT_CODE else PROJECT_CODE[rng.choice(
        sorted(PROJECT_CODE))]


def _def_row(text, symbol):
    """The row a function is defined on."""
    for i, line in enumerate(text.split("\n")):
        stripped = line.strip()
        if stripped.startswith(("def %s(" % symbol, "export function %s(" % symbol,
                                "export async function %s(" % symbol, "%s() {" % symbol)):
            return i
    raise KeyError(symbol)


def _practice(name, rng, row=0, col=0):
    text = PROJECT[name]
    return edits.Buffer.from_text(text, row, col, syntax=_syntax_for(name))


def _goto(skill, start, name, task, play, target, marks=()):
    drill = Drill(skill, start, start.copy(), list(marks), task, NOTES[skill], 1, name,
                  _syntax_for(name))
    drill.play, drill.target = play, target
    drill.steps = [("skill", skill, 1)]
    return drill


def goto_anything(rng, level, track):
    files = FILES_BY_TRACK.get(track) or sorted(PROJECT)
    here, there = rng.sample(files, 2)
    stem = _letters_for(there, sorted(PROJECT), least=4)
    return _goto("goto_anything", _practice(here, rng), here,
                 "Open %s with Goto Anything: type a few letters of its name, such as %s, and "
                 "press Return." % (code(there), code(stem)),
                 [("skill", "goto_anything"), ("type", stem), ("key", "enter")], (there, None))


def goto_symbol(rng, level, track):
    defs, _, symbols = _code_for(track, rng)
    symbol = rng.choice(symbols[1:])
    row = _def_row(PROJECT[defs], symbol)
    return _goto("goto_symbol", _practice(defs, rng), defs,
                 "Jump to the function %s in this file: open Goto Symbol, type part of its "
                 "name, and press Return." % code(symbol),
                 [("skill", "goto_symbol"),
                  ("type", _letters_for(symbol, _symbols_in([defs]), least=5)), ("key", "enter")],
                 (None, row))


def goto_line(rng, level, track):
    name = max(PROJECT, key=lambda n: PROJECT[n].count("\n"))
    rows = PROJECT[name].count("\n")
    row = rng.randint(rows // 2, rows - 1)
    return _goto("goto_line", _practice(name, rng), name,
                 "Go to line %d: open Goto Line, type the number, and press Return." % (row + 1),
                 [("skill", "goto_line"), ("type", str(row + 1)), ("key", "enter")],
                 (None, row))


def jump_back(rng, level, track):
    name = max(PROJECT, key=lambda n: PROJECT[n].count("\n"))
    rows = PROJECT[name].count("\n")
    here, there = rng.randint(1, 4), rng.randint(rows - 6, rows - 1)
    start = _practice(name, rng, here, 0)
    return _goto("jump_back", start, name,
                 "Go to line %d with Goto Line, then jump back to where you were with one "
                 "press." % (there + 1),
                 [("skill", "goto_line"), ("type", str(there + 1)), ("key", "enter"),
                  ("skill", "jump_back")], (None, here), marks=[here])


def jump_forward(rng, level, track):
    name = max(PROJECT, key=lambda n: PROJECT[n].count("\n"))
    rows = PROJECT[name].count("\n")
    here, there = rng.randint(1, 4), rng.randint(rows - 6, rows - 1)
    start = _practice(name, rng, here, 0)
    return _goto("jump_forward", start, name,
                 "Go to line %d, jump back, then jump forward to line %d again." % (
                     there + 1, there + 1),
                 [("skill", "goto_line"), ("type", str(there + 1)), ("key", "enter"),
                  ("skill", "jump_back"), ("skill", "jump_forward")], (None, there))


def goto_symbol_in_project(rng, level, track):
    defs, uses, symbols = _code_for(track, rng)
    symbol = rng.choice(symbols)
    return _goto("goto_symbol_in_project", _practice(uses, rng), uses,
                 "%s is defined in another file. Find it with Goto Symbol in Project: type part "
                 "of the name and press Return." % code(symbol),
                 [("skill", "goto_symbol_in_project"),
                  ("type", _letters_for(symbol, _symbols_in(sorted(PROJECT)), least=6)),
                  ("key", "enter")],
                 (defs, _def_row(PROJECT[defs], symbol)))


def goto_definition(rng, level, track):
    defs, uses, symbols = _code_for(track, rng)
    start = _practice(uses, rng)
    calls = [(i, line.index(sym), sym) for i, line in enumerate(start.lines) for sym in symbols
             if sym + "(" in line and not line.startswith(("from", "import"))] or \
        [(i, line.index(sym), sym) for i, line in enumerate(start.lines) for sym in symbols
         if line.strip() == sym]
    row, col, symbol = rng.choice(calls)
    start.cursor(row, col + 1)
    return _goto("goto_definition", start, uses,
                 "The cursor is on %s. Jump to where it's defined." % code(symbol),
                 [("skill", "goto_definition")], (defs, _def_row(PROJECT[defs], symbol)),
                 marks=[row])


def goto_reference(rng, level, track):
    defs, uses, symbols = _code_for(track, rng)
    start = _practice(defs, rng)
    used = [sym for sym in symbols if sym in PROJECT[uses]]
    symbol = rng.choice(used)
    row = _def_row(PROJECT[defs], symbol)
    start.cursor(row, start.lines[row].index(symbol) + 1)
    use_row = next(i for i, line in enumerate(PROJECT[uses].split("\n"))
                   if symbol in line and not line.startswith(("from", "import")))
    return _goto("goto_reference", start, defs,
                 "The cursor is on the definition of %s. Jump to where it's used." % code(symbol),
                 [("skill", "goto_reference")], (uses, use_row), marks=[row])


# ----- chapter 8: panes and tabs ------------------------------------------------------

def _tabs(rng, track, n):
    files = FILES_BY_TRACK.get(track) or sorted(PROJECT)
    return rng.sample(files, n)


def _window_drill(skill, rng, task, play, target, stage, name="Practice"):
    start = edits.Buffer([""])
    drill = Drill(skill, start, start.copy(), [], task, NOTES[skill], 1, name, PLAIN)
    drill.play, drill.target, drill.stage = play, target, stage
    return drill


def next_tab(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("next_tab", rng,
                         "Switch to the %s tab, the next one along, with Next tab." % code(tabs[1]),
                         [("skill", "next_tab")], {"active": tabs[1]},
                         {"tabs": tabs, "active": tabs[0]})


def prev_tab(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("prev_tab", rng,
                         "Switch to the %s tab, the one before this, with Previous tab." % (
                             code(tabs[0])),
                         [("skill", "prev_tab")], {"active": tabs[0]},
                         {"tabs": tabs, "active": tabs[1]})


def close_tab(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("close_tab", rng,
                         "Close the %s tab: it's the one in front." % code(tabs[1]),
                         [("skill", "close_tab")], {"open:" + tabs[1]: False},
                         {"tabs": tabs, "active": tabs[1]})


def reopen_closed_tab(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("reopen_closed_tab", rng,
                         "Close the %s tab, then bring it straight back with Reopen closed tab." % (
                             code(tabs[1])),
                         [("skill", "close_tab"), ("skill", "reopen_closed_tab")],
                         {"active": tabs[1], "reopened": True},
                         {"tabs": tabs, "active": tabs[1]})


def new_file(rng, level, track):
    tabs = _tabs(rng, track, 2)
    return _window_drill("new_file", rng, "Open a new, empty file.",
                         [("skill", "new_file")], {"untitled": True},
                         {"tabs": tabs, "active": tabs[0]})


def layout_two_columns(rng, level, track):
    return _window_drill("layout_two_columns", rng,
                         "Arrange the window in two columns.",
                         [("skill", "layout_two_columns")], {"groups": 2},
                         {"tabs": _tabs(rng, track, 2), "groups": 3})


def layout_single(rng, level, track):
    return _window_drill("layout_single", rng,
                         "Put everything back into a single column. The coach comes back by "
                         "itself afterwards.",
                         [("skill", "layout_single")], {"groups": 1},
                         {"tabs": _tabs(rng, track, 2), "groups": 3})


def focus_group_2(rng, level, track):
    tabs = _tabs(rng, track, 2)
    return _window_drill("focus_group_2", rng,
                         "Move the keyboard to the second column, where %s is." % code(tabs[1]),
                         [("skill", "focus_group_2")], {"group": 1},
                         {"tabs": tabs, "groups": 3, "split": True, "active": tabs[0]})


def focus_group_1(rng, level, track):
    tabs = _tabs(rng, track, 2)
    return _window_drill("focus_group_1", rng,
                         "Move the keyboard back to the first column, where %s is." % (
                             code(tabs[0])),
                         [("skill", "focus_group_1")], {"group": 0},
                         {"tabs": tabs, "groups": 3, "split": True, "active": tabs[1]})


def move_to_group_2(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("move_to_group_2", rng,
                         "Move the %s tab into the second column, next to the others." % (
                             code(tabs[0])),
                         [("skill", "move_to_group_2")], {"group_of:" + tabs[0]: 1},
                         {"tabs": tabs, "groups": 3, "split": True, "active": tabs[0]})


def move_to_group_1(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("move_to_group_1", rng,
                         "Move the %s tab back into the first column." % code(tabs[-1]),
                         [("skill", "move_to_group_1")], {"group_of:" + tabs[-1]: 0},
                         {"tabs": tabs, "groups": 3, "split": True, "active": tabs[-1]})


def toggle_side_bar(rng, level, track):
    return _window_drill("toggle_side_bar", rng,
                         "Show the side bar, with the practice project's files in it.",
                         [("skill", "toggle_side_bar")], {"sidebar": True},
                         {"tabs": _tabs(rng, track, 2)})


def add_tab_right(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("add_tab_right", rng,
                         "Select the tab to the right as well, so that two tabs are selected.",
                         [("skill", "add_tab_right")], {"selected": 2},
                         {"tabs": tabs, "active": tabs[0]})


def unselect_other_tabs(rng, level, track):
    tabs = _tabs(rng, track, 3)
    return _window_drill("unselect_other_tabs", rng,
                         "Select the tab to the right too, then go back to just one tab "
                         "selected.",
                         [("skill", "add_tab_right"), ("skill", "unselect_other_tabs")],
                         {"selected": 1, "multi_selected": True},
                         {"tabs": tabs, "active": tabs[0]})


# ----- chapter 9: folding and changes -------------------------------------------------

def _blocks_file(rng, track):
    """A file with several indented blocks: (name, lines, [(header row, last row)])."""
    defs, _, _ = _code_for(track, rng)
    lines = PROJECT[defs].split("\n")[:-1]
    blocks, i = [], 0
    while i < len(lines):
        if lines[i] and not lines[i].startswith(" ") and i + 1 < len(lines) and \
                lines[i + 1].startswith("    "):
            j = i + 1
            while j + 1 < len(lines) and lines[j + 1].startswith("    "):
                j += 1
            blocks.append((i, j))
            i = j
        i += 1
    return defs, lines, blocks


def _fold_drill(skill, rng, track, task, play, target, stage=None, row=None):
    name, lines, blocks = _blocks_file(rng, track)
    block = rng.choice(blocks)
    r = block[0] if row is None else row(block)
    start = edits.Buffer(lines, r, len(lines[r]), syntax=_syntax_for(name))
    drill = Drill(skill, start, start.copy(), [block[0]], task, NOTES[skill], 1, name,
                  _syntax_for(name))
    drill.play, drill.target = play, target
    drill.stage = dict(stage or {}, blocks=blocks, block=block)
    return drill


def fold(rng, level, track):
    return _fold_drill("fold", rng, track,
                       "Fold the outlined function: the cursor is on its first line.",
                       [("skill", "fold")], {"folds": 1})


def unfold(rng, level, track):
    return _fold_drill("unfold", rng, track,
                       "The outlined function is folded. Unfold it: the cursor is on it.",
                       [("skill", "unfold")], {"folds": 0}, {"fold": "block"})


def fold_all(rng, level, track):
    name, lines, blocks = _blocks_file(rng, track)
    drill = _fold_drill("fold_all", rng, track,
                        "Fold every function in the file at once, to see just their names.",
                        [("skill", "fold_all")], None)
    # More than one fold at once (the editor may fold a little differently)
    drill.target = {"min_folds": 2}
    return drill


def unfold_all(rng, level, track):
    return _fold_drill("unfold_all", rng, track,
                       "Every function is folded. Unfold them all at once.",
                       [("skill", "unfold_all")], {"folds": 0}, {"fold": "all"})


# Changes: a file with edits made since it was saved, so the editor marks them
def _changed(rng, track):
    """(name, saved lines, current lines, changed rows)."""
    defs, _, _ = _code_for(track, rng)
    saved = PROJECT[defs].split("\n")[:-1]
    current = list(saved)
    body = [i for i, l in enumerate(saved) if l.startswith("    ")]
    # Changed lines next to each other are one change to Sublime Text: Revert
    # takes both back, and Next change stops once. Keep a line between them
    while True:
        rows = sorted(rng.sample(body, 3))
        if all(b - a >= 2 for a, b in zip(rows, rows[1:])):
            break
    for r in rows:
        current[r] = current[r] + "  # changed" if not defs.endswith(".js") else \
            current[r] + "  // changed"
    return defs, saved, current, rows


def _change_drill(skill, rng, track, task, play, pick):
    name, saved, current, rows = _changed(rng, track)
    here, there = pick(rows)
    start = edits.Buffer(current, here, 0, syntax=_syntax_for(name))
    drill = Drill(skill, start, start.copy(), list(rows), task, NOTES[skill], 1, name,
                  _syntax_for(name))
    drill.play, drill.target = play, (None, there)
    drill.stage = {"reference": "\n".join(saved) + "\n"}
    return drill


def next_modification(rng, level, track):
    return _change_drill("next_modification", rng, track,
                         "The outlined lines changed since the file was saved. Jump to the "
                         "next change.", [("skill", "next_modification")],
                         lambda rows: (0, rows[0]))


def prev_modification(rng, level, track):
    return _change_drill("prev_modification", rng, track,
                         "Jump back to the previous change.", [("skill", "prev_modification")],
                         lambda rows: (len(rows) and rows[-1] + 1, rows[-1]))


def toggle_inline_diff(rng, level, track):
    drill = _change_drill("toggle_inline_diff", rng, track,
                          "The cursor is on a changed line. Show what it was before, right in "
                          "the file.", [("skill", "toggle_inline_diff")],
                          lambda rows: (rows[0], rows[0]))
    drill.target = {"inline_diff": True}
    return drill


def revert_hunk(rng, level, track):
    name, saved, current, rows = _changed(rng, track)
    start = edits.Buffer(current, rows[0], 2, syntax=_syntax_for(name))
    expected_lines = list(current)
    expected_lines[rows[0]] = saved[rows[0]]
    drill = Drill("revert_hunk", start, edits.Buffer(expected_lines), [rows[0]],
                  "The cursor is on a change you don't want. Revert just that change.",
                  NOTES["revert_hunk"], 1, name, _syntax_for(name))
    drill.play = [("skill", "revert_hunk")]
    drill.stage = {"reference": "\n".join(saved) + "\n"}
    return drill


# ----- chapter 10: power tools ----------------------------------------------------------

def command_palette(rng, level, track):
    kit = rng.choice([k for k in kits(track, "pool") if k.file in SORTABLE] or
                     [k for k in KITS if k.file in SORTABLE])
    while True:
        lines = _sample(rng, kit.pool, 4, 6)
        if sum(a != b for a, b in zip(lines, sorted(lines, key=str.lower))) >= 3:
            break
    start = edits.Buffer(lines, 0, 0, syntax=kit.syntax)
    drill = Drill("command_palette", start, edits.sort_lines(start), list(range(len(lines))),
                  "Sort this file with the command palette: open it, type %s and press Return."
                  % code("sort lines"), NOTES["command_palette"], 1, kit.file, kit.syntax)
    drill.play = [("skill", "command_palette"), ("type", "sort lines"), ("key", "enter")]
    return drill


def console(rng, level, track):
    return _window_drill("console", rng,
                         "Open the console, where Sublime Text and its packages log messages.",
                         [("skill", "console")], {"panel": "console"}, {"tabs": []})


def toggle_spell_check(rng, level, track):
    # Prose, where spell checking helps: README lines and long comments
    file, syntax, _, line = rng.choice(_for_track(LONG, track))
    start = edits.Buffer([line], 0, 0, syntax=SYNTAX[syntax])
    drill = Drill("toggle_spell_check", start, start.copy(), [], "Turn spell checking on for "
                  "this file.", NOTES["toggle_spell_check"], 1, file, SYNTAX[syntax])
    drill.play, drill.target = [("skill", "toggle_spell_check")], {"spell_check": True}
    return drill


def auto_complete(rng, level, track):
    defs, uses, symbols = _code_for(track, rng)
    symbol = rng.choice([s for s in symbols if len(s) >= 6])
    lines = PROJECT[defs].split("\n")[:-1]
    typed = symbol[:3]
    lines.append(typed)
    start = edits.Buffer(lines, len(lines) - 1, len(typed), syntax=_syntax_for(defs))
    expected = list(lines)
    expected[-1] = symbol
    drill = Drill("auto_complete", start, edits.Buffer(expected), [len(lines) - 1],
                  "Finish typing %s: show the completions, pick it and press Return." % (
                      code(symbol)), NOTES["auto_complete"], 1, defs, _syntax_for(defs))
    drill.play = [("skill", "auto_complete"), ("type", symbol[3:6]), ("key", "enter")]
    return drill


def paste_from_history(rng, level, track):
    kit = rng.choice([k for k in kits(track, "pool") if len(k.pool) >= 6] or
                     [k for k in KITS if len(k.pool) >= 6])
    lines = _sample(rng, kit.pool, 3, 4)
    older, newer = rng.sample([l for l in kit.pool if l not in lines], 2)
    lines.append("")
    start = edits.Buffer(lines, len(lines) - 1, 0, syntax=kit.syntax)
    expected = list(lines)
    expected[-1] = older
    drill = Drill("paste_from_history", start, edits.Buffer(expected), [len(lines) - 1],
                  "You copied %s, then %s. Paste %s: open the paste history, pick it with "
                  "the arrow keys and press Return."
                  % (code(older), code(newer), code(older)),
                  NOTES["paste_from_history"], 1, kit.file, kit.syntax)
    # The list opens with nothing picked on macOS and Linux: the first Down
    # picks the newest, the second the one before it
    drill.play = [("skill", "paste_from_history"), ("key", "down"), ("key", "down"),
                  ("key", "enter")]
    drill.stage = {"copied": [older, newer]}
    return drill


def find_in_files(rng, level, track):
    defs, uses, symbols = _code_for(track, rng)
    symbol = rng.choice([s for s in symbols if s in PROJECT[uses]])
    drill = _window_drill("find_in_files", rng,
                          "Find every file that mentions %s: open Find in Files, type it, and "
                          "press Return." % code(symbol),
                          [("skill", "find_in_files"), ("type", symbol), ("key", "enter")],
                          {"find_results": True}, {"tabs": []})
    return drill


def _results(word):
    """Find in Files' results for word, in its order: (file, row) for each line.

    It ignores case by default, lists files by name ignoring case, and lines
    in order.
    """
    found = []
    for name in sorted(PROJECT, key=str.lower):
        for row, line in enumerate(PROJECT[name].split("\n")):
            if word.lower() in line.lower():
                found.append((name, row))
    return found


def _result_drill(skill, rng, track, task, keys, pick):
    defs, uses, symbols = _code_for(track, rng)
    # Results in two files at least, and one on each line, so that each press
    # lands somewhere new
    symbol = rng.choice([s for s in symbols if len({f for f, _ in _results(s)}) >= 2 and
                         all(line.lower().count(s.lower()) <= 1
                             for text in PROJECT.values() for line in text.split("\n"))])
    name, row = pick(_results(symbol))
    drill = _window_drill(skill, rng, task % code(symbol),
                          [("skill", "find_in_files"), ("type", symbol), ("key", "enter")] + keys,
                          {"active": name, "row": row}, {"tabs": []})
    return drill


def next_result(rng, level, track):
    return _result_drill("next_result", rng, track,
                         "Search the project for %s with Find in Files, then open the first "
                         "result with Next result.", [("skill", "next_result")],
                         lambda results: results[0])


def prev_result(rng, level, track):
    # Measured: Previous result doesn't wrap round from the first result
    return _result_drill("prev_result", rng, track,
                         "Search the project for %s, press Next result twice, then go back "
                         "one with Previous result.",
                         [("skill", "next_result"), ("skill", "next_result"),
                          ("skill", "prev_result")],
                         lambda results: results[0])


GENERATORS = {
    "add_line_after": add_line_after,
    "add_line_before": add_line_before,
    "duplicate_line": duplicate_line,
    "delete_line": delete_line,
    "swap_line_up": swap_line_up,
    "swap_line_down": swap_line_down,
    "join_lines": join_lines,
    "delete_word_back": delete_word_back,
    "delete_word_forward": delete_word_forward,
    "delete_to_eol": delete_to_eol,
    "delete_to_bol": delete_to_bol,
    "upper_case": upper_case,
    "lower_case": lower_case,
    "transpose": transpose,
    "indent": indent,
    "unindent": unindent,
    "indent_selection": indent_selection,
    "toggle_comment": toggle_comment,
    "sort_lines": sort_lines,
    "wrap_lines": wrap_lines,
    "close_tag": close_tag,
    "expand_to_line": expand_to_line,
    "expand_to_brackets": expand_to_brackets,
    "expand_to_scope": expand_to_scope,
    "expand_smart": expand_smart,
    "select_all": select_all,
    "goto_matching_bracket": goto_matching_bracket,
    "line_start": line_start,
    "line_end": line_end,
    "find_under_expand": find_under_expand,
    "quick_skip": quick_skip,
    "quick_find_all": quick_find_all,
    "split_into_lines": split_into_lines,
    "column_select_down": column_select_down,
    "column_select_up": column_select_up,
    "soft_undo": soft_undo,
    "find": find,
    "use_selection_for_find": use_selection_for_find,
    "find_next": find_next,
    "find_prev": find_prev,
    "quick_find": quick_find,
    "incremental_find": incremental_find,
    "find_all": find_all,
    "replace_all": replace_all,
    "goto_anything": goto_anything,
    "goto_symbol": goto_symbol,
    "goto_line": goto_line,
    "jump_back": jump_back,
    "jump_forward": jump_forward,
    "goto_symbol_in_project": goto_symbol_in_project,
    "goto_definition": goto_definition,
    "goto_reference": goto_reference,
    "next_tab": next_tab,
    "prev_tab": prev_tab,
    "close_tab": close_tab,
    "reopen_closed_tab": reopen_closed_tab,
    "new_file": new_file,
    "layout_two_columns": layout_two_columns,
    "layout_single": layout_single,
    "focus_group_1": focus_group_1,
    "focus_group_2": focus_group_2,
    "move_to_group_1": move_to_group_1,
    "move_to_group_2": move_to_group_2,
    "toggle_side_bar": toggle_side_bar,
    "add_tab_right": add_tab_right,
    "unselect_other_tabs": unselect_other_tabs,
    "fold": fold,
    "unfold": unfold,
    "fold_all": fold_all,
    "unfold_all": unfold_all,
    "next_modification": next_modification,
    "prev_modification": prev_modification,
    "toggle_inline_diff": toggle_inline_diff,
    "revert_hunk": revert_hunk,
    "command_palette": command_palette,
    "console": console,
    "toggle_spell_check": toggle_spell_check,
    "auto_complete": auto_complete,
    "paste_from_history": paste_from_history,
    "find_in_files": find_in_files,
    "next_result": next_result,
    "prev_result": prev_result,
}


def _ambiguous(drill):
    """Whether another shortcut would also solve the exercise.

    Then the coach couldn't tell which one was used, so such exercises are
    never given.
    """
    if drill.target or drill.kind == "type" or len(drill.steps) > 1 or \
            drill.steps[0][0] != "skill":
        # A script (several shortcuts, typing, a panel) is judged by all of it,
        # including that its own shortcut ran
        return False
    mine = edits.OPERATIONS.get(drill.skill)
    for name, op in edits.OPERATIONS.items():
        if op is not mine and drill.solved_by(edits.apply(name, drill.start, drill.times)):
            return True
    return False


def generate(skill, seed, level=0, track="mix"):
    """A fresh exercise for a skill. level 0..2 makes it a little longer."""
    rng = random.Random(seed)
    for _ in range(50):
        drill = GENERATORS[skill](rng, level, track)
        if not _ambiguous(drill):
            return drill
    raise RuntimeError("no unambiguous %s exercise" % skill)


def short_file(rng, track, longest=24, least=5):
    """A file of the track with enough short lines for side-by-side pictures.

    Returns (kit, its short lines).
    """
    choices = []
    for kit in kits(track, "pool"):
        lines = [line for line in kit.pool if len(line) <= longest]
        if len(lines) >= least:
            choices.append((kit, lines))
    if not choices:
        return short_file(rng, "mix", longest, least)
    return rng.choice(choices)


def wrong_turn(drill, buffer, skills):
    """If the buffer is what another shortcut would have made, name it.

    Lets the coach say "that was Duplicate Line" instead of just "not quite".
    Only a changed text can tell: opening a panel or moving the cursor
    leaves the text as it was, and so would every shortcut that only moves
    or selects.
    """
    if buffer.same_text(drill.start):
        return None
    for other in skills:
        if other == drill.skill:
            continue
        if buffer.same_text(edits.apply(other, drill.start)):
            return other
    return None
