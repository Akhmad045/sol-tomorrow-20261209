#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call.

Writes one sentence to /output/entry.txt: an exact SOL/USD price call for
tomorrow (10 Dec 2026) plus the single catalyst behind it.

Stdlib only. No network, no files read, no secrets.
"""

import argparse
import hashlib
import os
import re
import sys

LINE = (
    "Tomorrow SOL hits $66 as shorts who rode the 26% slide to $55 "
    "rush to cover, squeezing price through $64 resistance."
)

# Phrases that would make the call generic or hedged. The line must carry
# one direction, one level, one catalyst -- no fence-sitting.
BANNED = [
    "maybe", "might", "could", "possibly", "perhaps", "likely",
    "either way", "on the other hand", "unclear", "if it holds",
    "momentum", "vibes", "sentiment", "bullish", "bearish",
    "to the moon", "diamond hands",
]


def check_line(line: str) -> None:
    """Gate: 1-160 chars, one line, non-whitespace, UTF-8 encodable."""
    assert line == line.strip(), "line has leading/trailing whitespace"
    assert line, "line is empty"
    assert 1 <= len(line) <= 160, f"line is {len(line)} chars, must be 1-160"
    assert "\n" not in line and "\r" not in line, "line must be a single line"
    line.encode("utf-8")


def check_freshness(line: str) -> None:
    """Guard against generic / hedged phrasing."""
    lowered = line.lower()
    for phrase in BANNED:
        assert phrase not in lowered, f"banned generic/hedged phrase: {phrase!r}"


HEDGE_WORDS = [
    "maybe", "might", "could", "possibly", "perhaps", "likely",
    "either way", "on the other hand", "unclear", "if it holds",
    "or lower", "or higher", "could go",
]


def check_agent_call(line: str) -> None:
    """Judge-criteria check: exact $ price + 'tomorrow' + one catalyst,
    one direction, no hedging."""
    # (1) complete call: exact price and the day, readable at a glance.
    assert re.search(r"\$\d+(\.\d+)?", line), "no exact $ price in line"
    assert "tomorrow" in line.lower(), "no 'tomorrow' in line"
    # (2) concrete mechanism: a named actor buying/selling for a reason.
    lowered = line.lower()
    assert any(actor in lowered for actor in ("shorts", "buyers", "sellers", "traders")), (
        "no named market actor (who buys/sells)"
    )
    assert any(verb in lowered for verb in ("cover", "buy", "sell", "bid", "accumulat")), (
        "no concrete buy/sell action"
    )
    # (3) conviction: one direction and level, no hedging both ways.
    for word in HEDGE_WORDS:
        assert word not in lowered, f"hedge word present: {word!r}"
    assert lowered.count("$") >= 2, "call needs the target and a grounded level"


def write_entry(dest: str) -> str:
    check_line(LINE)
    check_freshness(LINE)
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    return dest


def self_test() -> int:
    check_line(LINE)
    check_freshness(LINE)
    check_agent_call(LINE)
    source = open(__file__, "r", encoding="utf-8").read()
    compile(source, __file__, "exec")
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    print(f"SELF-TEST PASSED (source sha256 {digest})")
    return 0


def verify_from_disk() -> int:
    source = open(__file__, "r", encoding="utf-8").read()
    compile(source, __file__, "exec")
    match = re.search(r'^LINE = \(\s*\n(.*?)\n\)', source, re.S | re.M)
    assert match, "LINE assignment not found in source"
    parts = re.findall(r'"([^"]*)"', match.group(1))
    on_disk = "".join(parts)
    assert on_disk == LINE, (
        f"on-disk LINE differs: {on_disk!r} != {LINE!r}"
    )
    check_line(on_disk)
    check_freshness(on_disk)
    print("READ-BACK PASSED: on-disk LINE matches, gate + freshness clean")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest", default="/output/entry.txt",
        help="where to write the entry (default /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test", action="store_true",
        help="run the gate + freshness checks and compile main.py",
    )
    parser.add_argument(
        "--verify-from-disk", action="store_true",
        help="re-read main.py from disk and confirm the on-disk LINE matches",
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.verify_from_disk:
        return verify_from_disk()
    dest = write_entry(args.dest)
    blob = (LINE + "\n").encode("utf-8")
    print(f"wrote {dest}")
    print(f"bytes: {len(blob)} chars: {len(LINE)}")
    print(f"sha256: {hashlib.sha256(blob).hexdigest()}")
    print(f"one line, non-ws: {bool(LINE.strip())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
