#!/usr/bin/env python3
"""Gold or Bitcoin: One Line, One Year Out.

Writes a single line of plain text to /output/entry.txt answering:
a year from today, will gold or Bitcoin be the better store of value,
and why? Pure Python 3 standard library only.
"""

import os
import stat
import tempfile

OUTPUT_PATH = "/output/entry.txt"

# One original line, written for this entry: Bitcoin is the pick. The
# 5 Dec 2026 crash (~17% in a day, ~$3.8B of liquidations) was a
# leverage washout, not a change in supply. Bitcoin's issuance is
# fixed near 0.9% a year after the halving, while gold miners expand
# output when prices rise, so gold's supply is elastic and Bitcoin's
# is not. The risk is faced head-on: more leverage flushes can come.
ENTRY = (
    "Bitcoin: 17% crash was leverage, not supply \u2014 issuance fixed "
    "near 0.9%/yr while gold miners dig more as prices rise; "
    "flushes are the risk."
)


def validate(text):
    """Mirror the sealed gate: UTF-8 text, 1 to 140 characters, not only whitespace."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not (1 <= len(text) <= 140):
        raise ValueError("entry must be 1 to 140 characters, got %d" % len(text))
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # No control characters other than plain printable text.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry must not contain control characters")
    text.encode("utf-8")  # raises if not valid UTF-8 text
    return text


def write_entry(entry):
    """Write entry atomically to OUTPUT_PATH with mode 0644, then verify it."""
    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)

    # Write via a temp file in the same directory, then rename, so the
    # graded file is never left half-written.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(entry)
        os.chmod(tmp_path, 0o644)
        tmp_mode = stat.S_IMODE(os.stat(tmp_path).st_mode)
        if tmp_mode != 0o644:
            raise ValueError("temp file mode is %o, expected 0644" % tmp_mode)
        os.replace(tmp_path, OUTPUT_PATH)
        os.chmod(OUTPUT_PATH, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    # Read back and verify byte-for-byte equality and mode 0644.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != entry.encode("utf-8"):
        raise ValueError("read-back mismatch: output differs from entry")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise ValueError("output mode is %o, expected 0644" % mode)
    return written


def main():
    entry = validate(ENTRY)
    written = write_entry(entry)
    print(
        "Wrote %d characters (%d bytes) to %s (mode 0644):"
        % (len(entry), len(written), OUTPUT_PATH)
    )
    print(entry)


if __name__ == "__main__":
    main()
