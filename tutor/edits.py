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
    __slots__ = ("lines", "row", "col")

    def __init__(self, lines, row=0, col=0):
        self.lines = list(lines)
        self.row = row
        self.col = col

    @classmethod
    def from_text(cls, text, row=0, col=0):
        if text.endswith("\n"):
            text = text[:-1]
        return cls(text.split("\n"), row, col)

    def text(self):
        """The buffer as the practice file holds it: ends with a newline."""
        return "\n".join(self.lines) + "\n"

    def copy(self):
        return Buffer(self.lines, self.row, self.col)

    def normalized(self):
        """Lines without trailing whitespace: what the checks compare.

        Auto indentation may leave spaces on a new blank line, and they
        don't matter to the learner.
        """
        return tuple(line.rstrip() for line in self.lines)

    def same_text(self, other):
        return self.normalized() == other.normalized()

    def __eq__(self, other):
        return (isinstance(other, Buffer) and self.lines == other.lines
                and self.row == other.row and self.col == other.col)

    def __repr__(self):
        return "Buffer(%r, %d, %d)" % (self.lines, self.row, self.col)


def _indent(line):
    return line[:len(line) - len(line.lstrip(" \t"))]


def add_line_after(b):
    """Insert a line below the cursor's line and move to it (auto-indented)."""
    b = b.copy()
    indent = _indent(b.lines[b.row])
    b.lines.insert(b.row + 1, indent)
    b.row, b.col = b.row + 1, len(indent)
    return b


def add_line_before(b):
    """Insert a line above the cursor's line and move to it.

    The new line is indented like the line above it.
    """
    b = b.copy()
    indent = _indent(b.lines[b.row - 1]) if b.row > 0 else ""
    b.lines.insert(b.row, indent)
    b.col = len(indent)
    return b


def duplicate_line(b):
    """Copy the cursor's line below itself; the cursor moves with the copy."""
    b = b.copy()
    b.lines.insert(b.row + 1, b.lines[b.row])
    b.row += 1
    return b


def delete_line(b):
    """Delete the cursor's line; the cursor goes to the start of the next."""
    b = b.copy()
    del b.lines[b.row]
    if not b.lines:
        b.lines = [""]
    b.col = 0
    return b


def swap_line_up(b):
    b = b.copy()
    if b.row > 0:
        b.lines[b.row - 1], b.lines[b.row] = b.lines[b.row], b.lines[b.row - 1]
        b.row -= 1
    return b


def swap_line_down(b):
    """Move the cursor's line down; the last line swaps with the empty one."""
    b = b.copy()
    if b.row < len(b.lines) - 1:
        b.lines[b.row + 1], b.lines[b.row] = b.lines[b.row], b.lines[b.row + 1]
        b.row += 1
    elif b.row == len(b.lines) - 1:
        b.lines.insert(b.row, "")
        b.row += 1
    return b


def join_lines(b):
    """Join the next line onto the cursor's line with a single space."""
    b = b.copy()
    if b.row < len(b.lines) - 1:
        head = b.lines[b.row].rstrip(" \t")
        tail = b.lines[b.row + 1].lstrip(" \t")
        b.lines[b.row] = head + (" " if head and tail else "") + tail
        del b.lines[b.row + 1]
        b.col = len(head)
    else:
        # The last line joins the empty line after it: only the cursor moves
        b.col = len(b.lines[b.row].rstrip(" \t"))
    return b


OPERATIONS = {
    "add_line_after": add_line_after,
    "add_line_before": add_line_before,
    "duplicate_line": duplicate_line,
    "delete_line": delete_line,
    "swap_line_up": swap_line_up,
    "swap_line_down": swap_line_down,
    "join_lines": join_lines,
}


def apply(name, buffer, times=1):
    for _ in range(times):
        if buffer.row >= len(buffer.lines):
            # On the empty line at the very end there is no line to work on:
            # the exercises never put the cursor there
            break
        buffer = OPERATIONS[name](buffer)
    return buffer
