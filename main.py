"""Write the one-line password excuse to /output/entry.txt."""

import os

LINE = ("In my defence, I reset it at 2 a.m. in my daughter's teething week; "
        "the new one is filed in my brain next to my wedding anniversary.")


def main():
    assert 1 <= len(LINE) <= 140, len(LINE)
    assert "\n" not in LINE
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(LINE + "\n")
    print(path, len(LINE))


if __name__ == "__main__":
    main()
