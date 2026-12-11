"""Read Sublime Text's relaxed JSON: comments and trailing commas allowed."""
import json
import re

_TRAILING_COMMA = re.compile(r",(\s*[\]}])")


def strip_comments(text):
    """Remove // and /* */ comments that are not inside strings."""
    out = []
    i = 0
    length = len(text)
    in_string = False
    while i < length:
        char = text[i]
        if in_string:
            out.append(char)
            if char == "\\":
                out.append(text[i + 1])
                i += 2
                continue
            if char == '"':
                in_string = False
            i += 1
            continue
        if char == '"':
            in_string = True
            out.append(char)
            i += 1
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = length if end < 0 else end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                raise ValueError("unterminated /* comment")
            i = end + 2
        else:
            out.append(char)
            i += 1
    return "".join(out)


def loads(text):
    """Parse a Sublime Text resource file (keymap, menu, settings...)."""
    return json.loads(_TRAILING_COMMA.sub(r"\1", strip_comments(text)))


def load(path):
    with open(path, encoding="utf-8") as handle:
        return loads(handle.read())
