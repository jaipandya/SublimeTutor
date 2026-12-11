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
    __slots__ = ("lines", "sels")

    def __init__(self, lines, row=0, col=0, sels=None):
        self.lines = list(lines)
        self.sels = [tuple(map(tuple, s)) for s in sels] if sels else [((row, col), (row, col))]

    @classmethod
    def from_text(cls, text, row=0, col=0, sels=None):
        if text.endswith("\n"):
            text = text[:-1]
        return cls(text.split("\n"), row, col, sels)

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
        return Buffer(self.lines, sels=self.sels)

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
}


def apply(name, buffer, times=1):
    for _ in range(times):
        if buffer.row >= len(buffer.lines):
            # On the empty line at the very end there is no line to work on:
            # the exercises never put the cursor there
            break
        buffer = OPERATIONS[name](buffer)
    return buffer
