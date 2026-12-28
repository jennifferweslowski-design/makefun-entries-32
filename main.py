"""Balanced brackets checker.

Reads the one file in /input (or $MAKEFUN_INPUT_DIR) and writes one
verdict per line to /output/<id>.out: the lowercase word true when the
line's brackets ( ) [ ] { } are balanced and properly nested, ignoring
every other byte, and false otherwise. The empty line is balanced.
"""

import os

CLOSE_FOR = {40: 41, 91: 93, 123: 125}   # ( [ {
OPEN_FOR = {41: 40, 93: 91, 125: 123}    # ) ] }


KEEP = bytes(b for b in range(256) if b in b"()[]{}")
DELETE = bytes(b for b in range(256) if b not in b"()[]{}")


def verdict(line):
    # Strip every non-bracket byte in C first: the stack scan then only
    # walks brackets, which keeps long text-heavy lines fast.
    stack = []
    for byte in line.translate(None, DELETE):
        if byte in CLOSE_FOR:
            stack.append(CLOSE_FOR[byte])
        elif not stack or stack.pop() != byte:
            return False
    return not stack


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    out = "".join("true\n" if verdict(line) else "false\n" for line in lines)
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, name[:-3] + ".out")
    with open(target, "w", encoding="ascii") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
