"""Fastest run-length encoder.

Reads one line of lowercase letters from $MAKEFUN_INPUT_DIR/<id>.in (default
/input) and writes its run-length encoding to $MAKEFUN_OUTPUT_DIR/<id>.out
(default /output).  Every maximal run of one letter becomes that letter
followed by the run's length in decimal, with no separators.

The work is pushed into C wherever possible.  A Python loop over the runs
costs far more than any number of whole-line bytes/int operations, so the run
boundaries, the run letters and the run lengths are each produced by one
bulk operation instead of by stepping over the line element by element.
"""

import os

# 0x00 stays 0x00, every other byte becomes 0xff
TO_MASK = b"\x00" + b"\xff" * 255


def encode(data):
    n = len(data)
    if not n:
        return b""

    # The whole line as one run: no boundary scan is needed.  rstrip stops at
    # the first letter that differs, so this costs nothing on other lines.
    if not data.rstrip(data[:1]):
        return (chr(data[0]) + str(n)).encode()

    # mark the last byte of every run with 0xff, every other byte with 0x00.
    # x ^ (x >> 8) xors each byte with the one after it, so a zero byte means
    # "same letter continues"; the final byte always ends a run.
    x = int.from_bytes(data, "big")
    mask = (x ^ (x >> 8)).to_bytes(n, "big")[1:].translate(TO_MASK) + b"\xff"

    # A run's last letter is the run's letter, so masking the line down to the
    # marked bytes and dropping the holes leaves exactly one letter per run.
    letters = (x & int.from_bytes(mask, "big")).to_bytes(n, "big").replace(b"\x00", b"")

    if b"\x00" * 9 not in mask:
        # No run reaches 10 letters, so every count is a single digit and the
        # answer is just the letters interleaved with their counts.  Rewriting
        # each run's marker into its digit, longest run first, is safe because
        # a digit is neither 0x00 nor 0xff and so cannot be matched again.
        digits = mask
        for length in range(9, 0, -1):
            digits = digits.replace(b"\x00" * (length - 1) + b"\xff", b"0123456789"[length:length + 1])
        out = bytearray(2 * len(letters))
        out[0::2] = letters
        out[1::2] = digits
        return bytes(out)

    # General case.  Splitting the marker on the run ends leaves one piece per
    # run holding that run's letters bar the last, so a run of L letters gives
    # a piece of length L - 1; SMALL turns that straight into "L".
    SMALL = [str(i + 1) for i in range(256)]
    pieces = map(len, mask.split(b"\xff"))
    out = []
    ap = out.append
    for letter, gap in zip(letters.decode(), pieces):
        ap(letter)
        ap(SMALL[gap] if gap < 256 else str(gap + 1))
    return "".join(out).encode()


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(idir)
    name = names[0]
    if len(names) > 1:            # the case's file is the only one, but do not
        for other in names:       # be thrown by a stray file beside it
            if other.endswith(".in"):
                name = other
                break
    with open(os.path.join(idir, name), "rb") as f:
        data = f.read()

    # strip whatever line end is there (LF, CR LF or none), so that it is
    # never counted as a run
    end = len(data)
    while end and data[end - 1] in (10, 13):
        end -= 1

    res = encode(data[:end])

    cid = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(odir, cid + ".out"), "wb") as f:
        f.write(res)


main()
