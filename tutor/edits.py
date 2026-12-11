"""What Sublime Text's line commands do, simulated on plain text.

The coach uses these to make exercises (the text you should end up with),
to make "what happens if…" questions, and to recognise a wrong turn ("that
was Duplicate Line"). The live test runs every one of them against the real
Sublime Text command, so they can't drift from what the editor does.

A buffer is a list of lines plus one cursor (row, column). The file always
ends with a newline, so below the last line there is an empty one: the
cursor can be on it (row == len(lines)), as in Sublime Text. Pure Python.
"""


class Buffer:
    """Lines of text and the selections in them.

    Each selection is ((anchor_row, anchor_col), (caret_row, caret_col)); an
    empty one is a plain cursor. row and col are the last selection's caret:
    setting them leaves a single cursor there, which is all the line edits
    need.
    """
    __slots__ = ("lines", "sels", "syntax", "wrap_width")

    def __init__(self, lines, row=0, col=0, sels=None, syntax="", wrap_width=0):
        self.lines = list(lines)
        self.sels = [tuple(map(tuple, s)) for s in sels] if sels else [((row, col), (row, col))]
        self.syntax = syntax          # the file's syntax, for comments
        self.wrap_width = wrap_width  # the column Wrap Lines wraps at

    @classmethod
    def from_text(cls, text, row=0, col=0, sels=None, syntax="", wrap_width=0):
        if text.endswith("\n"):
            text = text[:-1]
        return cls(text.split("\n"), row, col, sels, syntax, wrap_width)

    @property
    def row(self):
        return self.sels[-1][1][0]

    @row.setter
    def row(self, value):
        self.sels = [((value, self.col), (value, self.col))]

    @property
    def col(self):
        return self.sels[-1][1][1]

    @col.setter
    def col(self, value):
        self.sels = [((self.row, value), (self.row, value))]

    def cursor(self, row, col):
        self.sels = [((row, col), (row, col))]

    def selection(self):
        """The last selection's (start, end), in document order."""
        a, b = self.sels[-1]
        return (a, b) if a <= b else (b, a)

    def text(self):
        """The buffer as the practice file holds it: ends with a newline."""
        return "\n".join(self.lines) + "\n"

    def copy(self):
        return Buffer(self.lines, sels=self.sels, syntax=self.syntax, wrap_width=self.wrap_width)

    def selected_rows(self):
        """Every row a selection touches."""
        rows = set()
        for a, b in self.sels:
            (r1, _), (r2, c2) = sorted((a, b))
            if r2 > r1 and c2 == 0:
                r2 -= 1
            rows.update(range(r1, r2 + 1))
        return sorted(rows)

    def shift(self, row, delta, from_col=0):
        """Move every selection end on a row by delta columns, at or after from_col."""
        def move(point):
            r, c = point
            return (r, max(0, c + delta)) if r == row and c >= from_col else point
        self.sels = [(move(a), move(b)) for a, b in self.sels]

    def normalized(self):
        """Lines without trailing whitespace: what the checks compare.

        Auto indentation may leave spaces on a new blank line, and they
        don't matter to the learner.
        """
        return tuple(line.rstrip() for line in self.lines)

    def same_text(self, other):
        return self.normalized() == other.normalized()

    def __eq__(self, other):
        return isinstance(other, Buffer) and self.lines == other.lines and self.sels == other.sels

    def __repr__(self):
        return "Buffer(%r, sels=%r)" % (self.lines, self.sels)


def _indent(line):
    return line[:len(line) - len(line.lstrip(" \t"))]


def add_line_after(b):
    """Insert a line below the cursor's line and move to it (auto-indented)."""
    b = b.copy()
    indent = _indent(b.lines[b.row])
    b.lines.insert(b.row + 1, indent)
    b.cursor(b.row + 1, len(indent))
    return b


def add_line_before(b):
    """Insert a line above the cursor's line and move to it.

    The new line is indented like the line above it.
    """
    b = b.copy()
    indent = _indent(b.lines[b.row - 1]) if b.row > 0 else ""
    b.lines.insert(b.row, indent)
    b.cursor(b.row, len(indent))
    return b


def duplicate_line(b):
    """Copy the cursor's line below itself; the cursor moves with the copy."""
    b = b.copy()
    b.lines.insert(b.row + 1, b.lines[b.row])
    b.cursor(b.row + 1, b.col)
    return b


def delete_line(b):
    """Delete the cursor's line; the cursor goes to the start of the next."""
    b = b.copy()
    del b.lines[b.row]
    if not b.lines:
        b.lines = [""]
    b.cursor(b.row, 0)
    return b


def swap_line_up(b):
    b = b.copy()
    if b.row > 0:
        b.lines[b.row - 1], b.lines[b.row] = b.lines[b.row], b.lines[b.row - 1]
        b.cursor(b.row - 1, b.col)
    return b


def swap_line_down(b):
    """Move the cursor's line down; the last line swaps with the empty one."""
    b = b.copy()
    if b.row < len(b.lines) - 1:
        b.lines[b.row + 1], b.lines[b.row] = b.lines[b.row], b.lines[b.row + 1]
        b.cursor(b.row + 1, b.col)
    elif b.row == len(b.lines) - 1:
        b.lines.insert(b.row, "")
        b.cursor(b.row + 1, b.col)
    return b


def join_lines(b):
    """Join the next line onto the cursor's line with a single space."""
    b = b.copy()
    if b.row < len(b.lines) - 1:
        head = b.lines[b.row].rstrip(" \t")
        tail = b.lines[b.row + 1].lstrip(" \t")
        b.lines[b.row] = head + (" " if head and tail else "") + tail
        del b.lines[b.row + 1]
        b.cursor(b.row, len(head))
    else:
        # The last line joins the empty line after it: only the cursor moves
        b.cursor(b.row, len(b.lines[b.row].rstrip(" \t")))
    return b


def _kind(ch):
    if ch.isalnum() or ch == "_":
        return "word"
    if ch in " \t":
        return "space"
    return "other"


def _word_span(line, col):
    """Start and end of the word at col, or (col, col) if there is none."""
    start = col
    while start > 0 and _kind(line[start - 1]) == "word":
        start -= 1
    end = col
    while end < len(line) and _kind(line[end]) == "word":
        end += 1
    return start, end


def delete_word_back(b):
    """Delete back to the start of the word; spaces before the cursor go too."""
    b = b.copy()
    line, col = b.lines[b.row], b.col
    start = col
    while start > 0 and _kind(line[start - 1]) == "space":
        start -= 1
    if start > 0:
        kind = _kind(line[start - 1])
        while start > 0 and _kind(line[start - 1]) == kind:
            start -= 1
    b.lines[b.row] = line[:start] + line[col:]
    b.cursor(b.row, start)
    return b


def delete_word_forward(b):
    """Delete to the end of the word; spaces after the cursor go too."""
    b = b.copy()
    line, col = b.lines[b.row], b.col
    end = col
    while end < len(line) and _kind(line[end]) == "space":
        end += 1
    if end < len(line):
        kind = _kind(line[end])
        while end < len(line) and _kind(line[end]) == kind:
            end += 1
    b.lines[b.row] = line[:col] + line[end:]
    b.cursor(b.row, col)
    return b


def delete_to_eol(b):
    b = b.copy()
    b.lines[b.row] = b.lines[b.row][:b.col]
    return b


def delete_to_bol(b):
    b = b.copy()
    b.lines[b.row] = b.lines[b.row][b.col:]
    b.cursor(b.row, 0)
    return b


def _change_case(b, change):
    """The selection, or with none the word at the cursor; the selection stays."""
    b = b.copy()
    (r1, c1), (r2, c2) = b.selection()
    if (r1, c1) == (r2, c2):
        c1, c2 = _word_span(b.lines[r1], c1)
    if r1 == r2:
        line = b.lines[r1]
        b.lines[r1] = line[:c1] + change(line[c1:c2]) + line[c2:]
    return b


def upper_case(b):
    return _change_case(b, str.upper)


def lower_case(b):
    return _change_case(b, str.lower)


def transpose(b):
    """Swap the characters either side of the cursor; the cursor moves on."""
    b = b.copy()
    line, col = b.lines[b.row], b.col
    if 0 < col < len(line):
        b.lines[b.row] = line[:col - 1] + line[col] + line[col - 1] + line[col + 1:]
        b.cursor(b.row, col + 1)
    return b


TAB = 4


def indent(b):
    """Indent every line the selections touch by one level."""
    b = b.copy()
    # A selection that starts at column 0 keeps starting there, taking in the
    # new indentation; a plain cursor moves with its text
    selecting = any(x != y for x, y in b.sels)
    for row in b.selected_rows():
        if b.lines[row].strip() or len(b.selected_rows()) == 1:
            b.lines[row] = " " * TAB + b.lines[row]
            b.shift(row, TAB, 1 if selecting else 0)
    return b


def unindent(b):
    b = b.copy()
    for row in b.selected_rows():
        line = b.lines[row]
        n = min(TAB, len(line) - len(line.lstrip(" ")))
        b.lines[row] = line[n:]
        b.shift(row, -n, 0)
    return b


# Line comments by syntax: (start, end, at the indentation rather than column 0)
COMMENTS = [("Python", ("# ", "", True)), ("JavaScript", ("// ", "", False)),
            ("CSS", ("/*", "*/", False)), ("SQL", ("-- ", "", False)),
            ("Bash", ("# ", "", False)), ("YAML", ("# ", "", False)),
            ("Git Ignore", ("# ", "", False))]


def comment_marks(syntax):
    for name, marks in COMMENTS:
        if name in syntax:
            return marks
    return None


def toggle_comment(b):
    """Comment the lines the selections touch, or uncomment them if they all are."""
    b = b.copy()
    marks = comment_marks(b.syntax)
    if not marks:
        return b
    start, end, at_indent = marks
    rows = b.selected_rows()
    stripped = [b.lines[r].lstrip(" ") for r in rows]
    commented = all(line.startswith(start.strip()) for line in stripped if line)
    for row in rows:
        line = b.lines[row]
        indent_len = len(line) - len(line.lstrip(" "))
        if commented:
            body = line[indent_len:]
            for mark in (start, start.strip()):
                if body.startswith(mark):
                    body = body[len(mark):]
                    break
            if end and body.endswith(end):
                body = body[:-len(end)]
            b.lines[row] = line[:indent_len] + body
            b.shift(row, -len(start), indent_len)
        else:
            at = indent_len if at_indent else 0
            b.lines[row] = line[:at] + start + line[at:] + end
            b.shift(row, len(start), at)
    return b


def sort_lines(b):
    """Sort the selected lines, ignoring case; with no selection, the whole file."""
    b = b.copy()
    (r1, c1), (r2, c2) = b.selection()
    if (r1, c1) == (r2, c2):
        b.lines = sorted(b.lines, key=str.lower)
        last = len(b.lines) - 1
        b.sels = [((0, 0), (last, len(b.lines[last])))]
    else:
        rows = b.selected_rows()
        lo, hi = rows[0], rows[-1]
        b.lines[lo:hi + 1] = sorted(b.lines[lo:hi + 1], key=str.lower)
    return b


def wrap_lines(b):
    """Wrap the cursor's line at the wrap width, keeping a comment mark on each line."""
    b = b.copy()
    width = b.wrap_width or 78
    line = b.lines[b.row]
    indent_len = len(line) - len(line.lstrip(" "))
    prefix = line[:indent_len]
    body = line[indent_len:]
    marks = comment_marks(b.syntax)
    if marks and not marks[1] and body.startswith(marks[0]):
        prefix += marks[0]
        body = body[len(marks[0]):]
    wrapped = _wrap_words(body.split(), prefix, width)
    b.lines[b.row:b.row + 1] = wrapped or [line]
    return b


def _wrap_words(words, prefix, width):
    """Sublime Text's own wrapping rule, measured on 159 real wraps.

    The first line may reach the ruler; later lines stop one column short;
    and the paragraph's final newline counts towards its last line.
    """
    if not words:
        return []
    lines, current, limit = [], prefix + words[0], width
    for i, word in enumerate(words[1:], 1):
        newline = 1 if i == len(words) - 1 else 0
        if len(current) + 1 + len(word) + newline <= limit:
            current += " " + word
        else:
            lines.append(current)
            current, limit = prefix + word, width - 1
    lines.append(current)
    return lines


def close_tag(b):
    """Type the closing tag for the element the cursor is in (on its line)."""
    import re
    b = b.copy()
    line, col = b.lines[b.row], b.col
    before = line[:col]
    open_tags = []
    for m in re.finditer(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)[^>]*>", before):
        if m.group(1):
            if open_tags and open_tags[-1] == m.group(2):
                open_tags.pop()
        else:
            open_tags.append(m.group(2))
    if open_tags:
        tag = "</%s>" % open_tags[-1]
        b.lines[b.row] = before + tag + line[col:]
        b.cursor(b.row, col + len(tag))
    return b


OPERATIONS = {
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
    "indent_selection": indent,
    "toggle_comment": toggle_comment,
    "sort_lines": sort_lines,
    "wrap_lines": wrap_lines,
    "close_tag": close_tag,
}


def apply(name, buffer, times=1):
    for _ in range(times):
        if buffer.row >= len(buffer.lines):
            # On the empty line at the very end there is no line to work on:
            # the exercises never put the cursor there
            break
        buffer = OPERATIONS[name](buffer)
    return buffer
