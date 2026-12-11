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
                 "syntax")

    def __init__(self, skill, start, expected, marks, task, note, times=1, file="practice.txt",
                 syntax=PLAIN):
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
    start = edits.Buffer(lines, row, rng.randint(0, len(lines[row])))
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


GENERATORS = {
    "add_line_after": add_line_after,
    "add_line_before": add_line_before,
    "duplicate_line": duplicate_line,
    "delete_line": delete_line,
    "swap_line_up": swap_line_up,
    "swap_line_down": swap_line_down,
    "join_lines": join_lines,
}


def generate(skill, seed, level=0, track="mix"):
    """A fresh exercise for a skill. level 0..2 makes it a little longer."""
    return GENERATORS[skill](random.Random(seed), level, track)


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
