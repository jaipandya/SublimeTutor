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
    __slots__ = ("lines", "sels", "syntax", "wrap_width", "find", "history")

    def __init__(self, lines, row=0, col=0, sels=None, syntax="", wrap_width=0):
        self.lines = list(lines)
        self.sels = [tuple(map(tuple, s)) for s in sels] if sels else [((row, col), (row, col))]
        self.syntax = syntax          # the file's syntax, for comments
        self.wrap_width = wrap_width  # the column Wrap Lines wraps at
        self.find = None              # (text, whole word) that next-occurrence looks for
        self.history = []             # earlier selections, for soft undo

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
        b = Buffer(self.lines, sels=self.sels, syntax=self.syntax, wrap_width=self.wrap_width)
        b.find = self.find
        b.history = list(self.history)
        return b

    def select(self, sels):
        """Change the selections, remembering the old ones for soft undo."""
        self.history.append(self.sels)
        self.sels = [tuple(map(tuple, s)) for s in sels]

    def offset(self, point):
        r, c = point
        return sum(len(line) + 1 for line in self.lines[:r]) + c

    def point(self, offset):
        r = 0
        while r < len(self.lines) and offset > len(self.lines[r]):
            offset -= len(self.lines[r]) + 1
            r += 1
        return (r, offset)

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

    def regions(self):
        """The selections as sorted (start, end) pairs: direction doesn't matter."""
        return sorted(tuple(sorted(s)) for s in self.sels)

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


# ----- selections and moves ---------------------------------------------------------

OPEN, CLOSE = "([{", ")]}"
QUOTES = "'\""


def _in_string(line, col):
    """Whether col is inside a quoted string on the line."""
    quote = None
    for i, ch in enumerate(line[:col]):
        if quote:
            if ch == quote and line[i - 1] != "\\":
                quote = None
        elif ch in QUOTES:
            quote = ch
    return quote is not None


def _bracket_pairs(line):
    """(open, close) columns of the bracket pairs on a line, outside strings."""
    pairs, stack, quote = [], [], None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in QUOTES:
            quote = ch
        elif ch in OPEN:
            stack.append(i)
        elif ch in CLOSE and stack:
            pairs.append((stack.pop(), i))
    return pairs


def _string_spans(line):
    spans, start, quote = [], None, None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                spans.append((start, i + 1))
                quote = None
        elif ch in QUOTES:
            quote, start = ch, i
    return spans


def expand_to_line(b):
    """Select whole lines, newline included; again, and the next line joins."""
    b = b.copy()
    new = []
    for a, c in b.sels:
        (r1, c1), (r2, c2) = sorted((a, c))
        if (r1, c1) != (r2, c2) and c2 == 0 and c1 == 0:
            new.append(((r1, 0), (r2 + 1, 0)))
        else:
            new.append(((r1, 0), (r2 + 1, 0)))
    b.sels = new
    return b


def expand_to_brackets(b):
    """Select inside the innermost brackets; if that's selected, the brackets too."""
    b = b.copy()
    (r1, c1), (r2, c2) = b.selection()
    if r1 != r2:
        return b
    line = b.lines[r1]
    best = None
    for o, c in _bracket_pairs(line):
        inside = (o + 1, c)
        if c == o + 1 and c1 == c2 == c:
            return b  # inside empty brackets, such as (): nothing to select
        if o + 1 <= c1 and c2 <= c and (c1, c2) != inside:
            if best is None or o > best[0]:
                best = (o, c)
        elif (c1, c2) == inside:
            b.sels = [((r1, o), (r1, c + 1))]
            return b
    if best:
        b.sels = [((r1, best[0] + 1), (r1, best[1]))]
    return b


def expand_to_scope(b):
    """Inside a string, select the whole string, quotes and all."""
    b = b.copy()
    r, c = b.row, b.col
    for start, end in _string_spans(b.lines[r]):
        if start < c < end:
            b.sels = [((r, start), (r, end))]
            break
    return b


def expand_smart(b):
    """Grow the selection: the word, then inside the brackets, then the brackets."""
    (r1, c1), (r2, c2) = b.selection()
    if (r1, c1) == (r2, c2):
        start, end = _word_span(b.lines[r1], c1)
        if start != end:
            b = b.copy()
            b.sels = [((r1, start), (r1, end))]
            return b
    return expand_to_brackets(b)


def select_all(b):
    b = b.copy()
    b.sels = [((0, 0), (len(b.lines), 0))]
    return b


def goto_matching_bracket(b):
    """From just before an opening bracket, to just after the one that closes it."""
    b = b.copy()
    text = "\n".join(b.lines)
    starts = [0]
    for line in b.lines:
        starts.append(starts[-1] + len(line) + 1)
    pos = starts[b.row] + b.col
    if pos < len(text) and text[pos] in OPEN:
        want, depth, quote = CLOSE[OPEN.index(text[pos])], 0, None
        for i in range(pos, len(text)):
            ch = text[i]
            if quote:
                if ch == quote:
                    quote = None
                continue
            if ch in QUOTES:
                quote = ch
            elif ch == text[pos]:
                depth += 1
            elif ch == want:
                depth -= 1
                if depth == 0:
                    end = i + 1
                    row = max(r for r in range(len(starts)) if starts[r] <= end)
                    b.cursor(row, end - starts[row])
                    break
    else:
        # Inside brackets: to just before the one that closes them
        inside = [(o, c) for o, c in _bracket_pairs(b.lines[b.row]) if o < b.col <= c]
        if inside:
            b.cursor(b.row, max(inside)[1])
    return b


def line_start(b):
    """To the start of the text; pressed there, to the very start of the line."""
    b = b.copy()
    line = b.lines[b.row]
    indent = len(line) - len(line.lstrip(" \t"))
    b.cursor(b.row, indent if b.col > indent else 0)
    return b


def line_end(b):
    b = b.copy()
    b.cursor(b.row, len(b.lines[b.row]))
    return b


# ----- multiple cursors ----------------------------------------------------------------

def _occurrences(b, text, whole):
    """Start offsets of text in the buffer; whole: only as a whole word."""
    full = "\n".join(b.lines)
    out, i = [], full.find(text)
    while i >= 0:
        before = full[i - 1] if i > 0 else " "
        after = full[i + len(text)] if i + len(text) < len(full) else " "
        if not whole or (_kind(before) != "word" and _kind(after) != "word"):
            out.append(i)
        i = full.find(text, i + 1)
    return out


def _start_find(b):
    """The text next-occurrence looks for: the selection, or the word at the cursor."""
    (r1, c1), (r2, c2) = b.selection()
    if (r1, c1) == (r2, c2):
        start, end = _word_span(b.lines[r1], c1)
        return b.lines[r1][start:end], True, ((r1, start), (r1, end))
    return b.lines[r1][c1:c2] if r1 == r2 else None, False, None


def _next_after(b, offset):
    text, whole = b.find
    found = _occurrences(b, text, whole)
    taken = {b.offset(tuple(sorted(s))[0]) for s in b.sels}
    for start in found[:]:
        if start > offset and start not in taken:
            return start
    for start in found:
        if start not in taken:
            return start
    return None


def find_under_expand(b):
    """Select the word at the cursor; then each press adds the next occurrence."""
    b = b.copy()
    if b.find is None:
        text, whole, word = _start_find(b)
        if not text:
            return b
        b.find = (text, whole)
        if word:
            b.select([word])
            return b
    last = b.offset(tuple(sorted(b.sels[-1]))[1])
    start = _next_after(b, last)
    if start is not None:
        b.select(b.sels + [(b.point(start), b.point(start + len(b.find[0])))])
    return b


def quick_skip(b):
    """Swap the last selection for the next occurrence."""
    b = b.copy()
    if b.find is None:
        return find_under_expand(b)
    last = b.sels[-1]
    rest = b.sels[:-1]
    probe = b.copy()
    probe.sels = rest or [last]
    start = _next_after(b, b.offset(tuple(sorted(last))[1]))
    if start is not None:
        b.select(rest + [(b.point(start), b.point(start + len(b.find[0])))])
    return b


def quick_find_all(b):
    """Select every occurrence of the word at the cursor, or of the selection."""
    b = b.copy()
    text, whole, _ = _start_find(b)
    if not text:
        return b
    b.find = (text, whole)
    b.select([(b.point(i), b.point(i + len(text))) for i in _occurrences(b, text, whole)])
    return b


def split_into_lines(b):
    """One selection per line of the selection."""
    b = b.copy()
    new = []
    for a, c in b.sels:
        (r1, c1), (r2, c2) = sorted((a, c))
        for r in range(r1, r2 + 1):
            start = c1 if r == r1 else 0
            end = c2 if r == r2 else len(b.lines[r])
            if r == r2 and r > r1 and c2 == 0:
                continue
            new.append(((r, start), (r, end)))
    b.select(new)
    return b


def _column(b, down):
    """Add a cursor on the next line down (or up), at the column it started at.

    Past a short line, the cursor goes back to that column on longer ones.
    """
    b = b.copy()
    r = (b.sels[-1] if down else b.sels[0])[1][0]
    c = (b.sels[0] if down else b.sels[-1])[1][1]
    r += 1 if down else -1
    if 0 <= r < len(b.lines):
        point = (r, min(c, len(b.lines[r])))
        b.select(b.sels + [(point, point)] if down else [(point, point)] + b.sels)
    return b


def column_select_down(b):
    return _column(b, True)


def column_select_up(b):
    return _column(b, False)


def soft_undo(b):
    """Take back the last change of selection."""
    b = b.copy()
    if b.history:
        b.sels = b.history.pop()
    return b


def type_text(b, text):
    """Type text at every selection, replacing what's selected.

    Each cursor ends just after its own copy of the text.
    """
    b = b.copy()
    regions = sorted(tuple(sorted(sel)) for sel in b.sels)
    full = "\n".join(b.lines)
    pieces, carets, at, shift = [], [], 0, 0
    for start, end in regions:
        s0, e0 = b.offset(start), b.offset(end)
        pieces.append(full[at:s0])
        pieces.append(text)
        at = e0
        shift += len(text) - (e0 - s0)
        carets.append(e0 + shift)
    pieces.append(full[at:])
    b.lines = "".join(pieces).split("\n")
    b.sels = [(b.point(c), b.point(c)) for c in carets]
    b.find = None
    return b


def press_right(b):
    """The Right arrow: each selection collapses to its end."""
    b = b.copy()
    new = []
    for a, c in b.sels:
        start, end = sorted((a, c))
        if start == end:
            r, col = end
            end = (r, min(col + 1, len(b.lines[r])))
        new.append((end, end))
    b.select(new)
    return b


# What an exercise checks: the text (edit), the selection (select) or where the
# cursor is (move)
KINDS = {"expand_to_line": "select", "expand_to_brackets": "select",
         "expand_to_scope": "select", "expand_smart": "select", "select_all": "select",
         "goto_matching_bracket": "move", "line_start": "move", "line_end": "move",
         # Select with the shortcut, then type: judged by the text you end up with
         "find_under_expand": "type", "quick_skip": "type", "quick_find_all": "type",
         "split_into_lines": "type", "column_select_down": "type", "column_select_up": "type",
         "soft_undo": "type",
         # The Find panel: judged by what ends up selected, or by the text
         "find": "select", "find_next": "select", "find_prev": "select",
         "use_selection_for_find": "select", "quick_find": "select",
         "incremental_find": "select", "find_all": "type", "replace_all": "type",
         # Goto: judged by which file is open and where the cursor is
         "goto_anything": "goto", "goto_symbol": "goto", "goto_line": "goto",
         "jump_back": "goto", "jump_forward": "goto", "goto_symbol_in_project": "goto",
         "goto_definition": "goto", "goto_reference": "goto",
         # Panes and tabs: judged by how the window looks
         "next_tab": "window", "prev_tab": "window", "close_tab": "window",
         "reopen_closed_tab": "window", "new_file": "window", "layout_two_columns": "window",
         "layout_single": "window", "focus_group_1": "window", "focus_group_2": "window",
         "move_to_group_1": "window", "move_to_group_2": "window", "toggle_side_bar": "window",
         "add_tab_right": "window", "unselect_other_tabs": "window",
         "fold": "window", "unfold": "window", "fold_all": "window", "unfold_all": "window",
         "next_modification": "goto", "prev_modification": "goto",
         "toggle_inline_diff": "window", "revert_hunk": "type",
         "command_palette": "type", "console": "window", "toggle_spell_check": "window",
         "auto_complete": "type", "paste_from_history": "type", "find_in_files": "window",
         "next_result": "window", "prev_result": "window"}


# ----- find and replace ---------------------------------------------------------

def _matches(b, text):
    """Offsets of text, ignoring case, as the Find panel does by default."""
    full = "\n".join(b.lines).lower()
    out, i = [], full.find(text.lower())
    while i >= 0:
        out.append(i)
        i = full.find(text.lower(), i + 1)
    return out


def find_text(b, text, forward=True, after=None):
    """Select the next (or previous) match of text from the cursor, wrapping around."""
    b = b.copy()
    found = _matches(b, text)
    if not found:
        return b
    here = b.offset(after if after is not None else
                    (tuple(sorted(b.sels[-1]))[1] if forward else tuple(sorted(b.sels[0]))[0]))
    if forward:
        nxt = next((i for i in found if i >= here), found[0])
    else:
        # Measured in Sublime Text: going back finds the last match that
        # starts before the cursor, so from inside a word it is that word
        nxt = next((i for i in reversed(found) if i < here), found[-1])
    b.select([(b.point(nxt), b.point(nxt + len(text)))])
    b.find = (text, False)
    return b


def find_next(b):
    return find_text(b, b.find[0], True) if b.find else b


def find_prev(b):
    return find_text(b, b.find[0], False) if b.find else b


def use_selection_for_find(b):
    """Cmd+E: search for the selection, or the word at the cursor. Nothing moves."""
    b = b.copy()
    text, whole, _ = _start_find(b)
    if text:
        b.find = (text, False)
    return b


def quick_find(b):
    """Select the next occurrence of the word at the cursor, instead of the current one."""
    b = b.copy()
    text, whole, word = _start_find(b)
    if not text:
        return b
    hits = _occurrences(b, text, whole)
    here = b.offset(tuple(sorted(b.sels[-1]))[1]) if not word else b.offset(word[1])
    nxt = next((i for i in hits if i >= here), hits[0])
    b.select([(b.point(nxt), b.point(nxt + len(text)))])
    return b


def find_all(b, text):
    b = b.copy()
    b.select([(b.point(i), b.point(i + len(text))) for i in _matches(b, text)])
    return b


def replace_all(b, text, new):
    b = b.copy()
    found = _matches(b, text)
    full = "\n".join(b.lines)
    for i in reversed(found):
        full = full[:i] + new + full[i + len(text):]
    b.lines = full.split("\n")
    return b


# Steps an exercise's script may hold besides shortcuts
def run_steps(b, steps):
    """Play a script: ("skill", name, times), ("key", "right"), ("type", text)."""
    for step in steps:
        if step[0] == "skill":
            if step[1] in OPERATIONS:
                b = apply(step[1], b, step[2])
        elif step[0] == "key" and step[1] == "right":
            b = press_right(b)
        elif step[0] == "type":
            b = type_text(b, step[1])
        elif step[0] == "find":           # ("find", text): typed into a Find panel
            b = find_text(b, step[1])
        elif step[0] == "find_all":       # ("find_all", text)
            b = find_all(b, step[1])
        elif step[0] == "replace_all":    # ("replace_all", text, new)
            b = replace_all(b, step[1], step[2])
    return b


def kind(name):
    return KINDS.get(name, "edit")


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
    "find_next": find_next,
    "find_prev": find_prev,
    "use_selection_for_find": use_selection_for_find,
    "quick_find": quick_find,
}


def apply(name, buffer, times=1):
    for _ in range(times):
        if buffer.row >= len(buffer.lines):
            # On the empty line at the very end there is no line to work on:
            # the exercises never put the cursor there
            break
        buffer = OPERATIONS[name](buffer)
    return buffer
