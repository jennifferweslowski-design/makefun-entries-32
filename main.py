"""Write the one-line song-on-repeat answer to /output/entry.txt."""

import os

LINE = ("\"Mr. Brightside\" by The Killers - four years of night buses home "
        "from the library, and I still whisper \"it started out with a "
        "kiss\" at the exact same red light, every single ride.")


def main():
    assert 1 <= len(LINE) <= 200, len(LINE)
    assert "\n" not in LINE
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(LINE + "\n")
    print(path, len(LINE))


if __name__ == "__main__":
    main()
