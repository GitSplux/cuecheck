"""Check an SRT subtitle track before exporting a video. Python 3.9+."""
import argparse
import json
import re
import sys
from pathlib import Path

STAMP = r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})"
TIMING = re.compile(STAMP + r"\s*-->\s*" + STAMP)


def milliseconds(parts):
    hours, minutes, seconds, ms = map(int, parts)
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + ms


def check(source, duration_ms=None, max_cps=20):
    """Return findings indexed by 1-based block position, ignoring SRT labels."""
    issues = []
    latest_end = -1
    previous_start = -1

    def report(code, message):
        issues.append(dict(block=number, code=code, message=message))

    source = source.lstrip("\ufeff").replace("\r\n", "\n").strip()
    if not source:
        return [dict(block=0, code="empty", message="No captions found")]
    for number, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", source), 1):
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines.pop(0)
        match = TIMING.fullmatch(lines[0].strip()) if lines else None
        if not match:
            report("timing", "Expected HH:MM:SS,mmm --> HH:MM:SS,mmm")
            continue
        start = milliseconds(match.groups()[:4])
        end = milliseconds(match.groups()[4:])
        if end <= start:
            report("interval", "End must be later than start")
            continue
        if start < previous_start:
            report("order", "Start time moves backwards")
        elif start < latest_end:
            report("overlap", f"Still on screen at {start} ms: block {longest}")
        previous_start = start
        if end > latest_end:
            latest_end, longest = end, number
        if duration_ms is not None and end > duration_ms:
            report("overrun", f"Ends {end - duration_ms} ms past video")
        text = " ".join(line.strip() for line in lines[1:]).strip()
        speed = len(text) * 1000 / (end - start)
        if not text:
            report("text", "Missing caption text")
        elif speed > max_cps:
            report("speed", f"{speed:.1f} characters/sec exceeds {max_cps}")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--duration-ms", type=int, help="Video length in milliseconds")
    parser.add_argument("--max-cps", type=int, default=20, help="Reading speed limit")
    parser.add_argument("--json", action="store_true", help="Print a JSON array")
    args = parser.parse_args()
    if args.max_cps <= 0 or (args.duration_ms is not None and args.duration_ms <= 0):
        parser.error("Limits must be positive integers")
    try:
        source = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    issues = check(source, args.duration_ms, args.max_cps)
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for item in issues:
            print("Block {block} [{code}] {message}".format(**item))
        print(f"{len(issues)} issue(s)")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
