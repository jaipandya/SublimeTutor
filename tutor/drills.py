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
              "export WORKERS=4", "export TZ=UTC", "export NODE_ENV=production"],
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
                 "syntax", "settings")

    def __init__(self, skill, start, expected, marks, task, note, times=1, file="practice.txt",
                 syntax=PLAIN, settings=None):
        self.settings = settings or {}  # view settings for the exercise, such as a ruler
        self.skill = skill
        self.start = start
        self.expected = expected
        self.marks = marks
        self.task = task
        self.note = note
        self.times = times
        self.file = file
        self.syntax = syntax

    def solved_by(self, buffer):
        return buffer.same_text(self.expected)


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
                 "Make room for a new line in %s, right below %s." % (code(kit.file),
                                                                     code(lines[row])),
                 "add a line")


def add_line_before(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    # Not the last line: there, moving the line down looks just the same
    row = rng.randint(1, len(lines) - 2)
    return _make("add_line_before", rng, kit, lines, row,
                 "Make room for a new line in %s, right above %s." % (code(kit.file),
                                                                     code(lines[row])),
                 "add a line")


def duplicate_line(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    row = rng.randint(0, len(lines) - 1)
    return _make("duplicate_line", rng, kit, lines, row,
                 "You need another line like %s, to edit into a new one. Duplicate it."
                 % code(lines[row]),
                 "duplicate")


def delete_line(rng, level, track):
    kit = rng.choice(kits(track, "pool"))
    lines = _sample(rng, kit.pool, 4 + level, 6 + level)
    row = rng.randint(1, len(lines) - 1)
    if kit.debug and rng.random() < 0.5:
        leftover = rng.choice(kit.debug)
        lines.insert(row, leftover)
        task = "Delete the leftover %s before you commit." % code(leftover)
    else:
        lines.insert(row, lines[rng.randint(0, row - 1)])
        task = "%s is in %s twice. Delete the repeat." % (code(lines[row]), code(kit.file))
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
                 "%s comes too late in the %s. Move it up %s." % (code(lines[row]), kit.what, where),
                 "move up", times=distance)


def swap_line_down(rng, level, track):
    kit, lines, row, distance = _misplace(rng, level, False, track)
    where = "one line" if distance == 1 else "two lines"
    return _make("swap_line_down", rng, kit, lines, row,
                 "%s comes too early in the %s. Move it down %s."
                 % (code(lines[row]), kit.what, where),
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
        task = "%s belongs inside the block above it. Indent it." % code(lines[row].strip())
        sels = None
    elif skill == "unindent":
        if top and rng.random() < 0.5:
            row = rng.choice(top)
            lines[row] = "    " + lines[row]
            task = "%s should run at the top level, not inside the block. Unindent it." % (
                code(lines[row].strip()))
        else:
            row = rng.choice(body)
            lines[row] = "    " + lines[row]
            task = "%s is indented one level too far. Unindent it." % code(lines[row].strip())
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
            task = "Comment out %s for now, without deleting it." % code(line)
        elif rng.random() < 0.5:
            task = "Comment out %s for now, without deleting it." % code(lines[row])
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
}


def _ambiguous(drill):
    """Whether another shortcut would also solve the exercise.

    Then the coach couldn't tell which one was used, so such exercises are
    never given.
    """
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
    """
    for other in skills:
        if other == drill.skill:
            continue
        if buffer.same_text(edits.apply(other, drill.start)):
            return other
    return None
