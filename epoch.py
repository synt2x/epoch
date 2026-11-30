#!/usr/bin/env python3
"""Convert between Unix epoch values and human-readable timestamps."""

from __future__ import annotations

import argparse
import calendar
import math
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import TextIO

__version__ = "1.0.0"

MILLISECOND_THRESHOLD = 10**12
NUMERIC_PATTERN = re.compile(r"[+-]?\d+")
NAIVE_FORMATS = ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S")


def is_epoch_number(value: str) -> bool:
    """Return True when the value looks like a whole epoch number."""
    return NUMERIC_PATTERN.fullmatch(value.strip()) is not None


def epoch_seconds(value: str) -> float:
    """Turn a possibly-millisecond epoch number into seconds."""
    number = int(value.strip())
    if abs(number) > MILLISECOND_THRESHOLD:
        return number / 1000.0
    return float(number)


def local_utc_offset(seconds: float) -> int:
    """Return the local UTC offset in seconds for an epoch value."""
    try:
        info = time.localtime(seconds)
    except (OSError, OverflowError, ValueError):
        # Some Windows builds cannot report time before the epoch.
        return -time.timezone
    if info.tm_isdst > 0:
        return -getattr(time, "altzone", time.timezone)
    return -time.timezone


def attach_local_timezone(moment: datetime) -> datetime:
    """Attach the local fixed offset without relying on astimezone()."""
    wall_seconds = calendar.timegm(moment.timetuple())
    offset = local_utc_offset(wall_seconds)
    return moment.replace(tzinfo=timezone(timedelta(seconds=offset)))


def epoch_to_datetime(value: str, utc: bool) -> datetime:
    """Convert an epoch number to an aware datetime."""
    seconds = epoch_seconds(value)
    if utc:
        return datetime.fromtimestamp(seconds, tz=timezone.utc)

    offset = local_utc_offset(seconds)
    try:
        moment = datetime.fromtimestamp(seconds)
    except (OSError, OverflowError, ValueError):
        # Negative local values are not supported by every Windows build.
        moment = datetime.fromtimestamp(seconds, tz=timezone.utc)
        moment = moment + timedelta(seconds=offset)
    return moment.replace(tzinfo=timezone(timedelta(seconds=offset)))


def human_to_datetime(value: str, utc: bool) -> datetime:
    """Parse a date or timestamp string into an aware datetime."""
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"

    moment: datetime | None = None
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        for fmt in NAIVE_FORMATS:
            try:
                moment = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue

    if moment is None:
        raise ValueError(f"cannot parse date: {value!r}")

    if moment.tzinfo is None:
        if utc:
            moment = moment.replace(tzinfo=timezone.utc)
        else:
            moment = attach_local_timezone(moment)
    return moment


def format_datetime(moment: datetime, iso: bool) -> str:
    """Render a datetime as a plain timestamp or as ISO-8601."""
    if iso:
        return moment.isoformat(timespec="seconds")
    return moment.strftime("%Y-%m-%d %H:%M:%S %z")


def convert(value: str, utc: bool, iso: bool) -> str:
    """Convert one CLI value and return the line to print."""
    text = value.strip()
    if not text:
        raise ValueError("empty value")

    if is_epoch_number(text):
        moment = epoch_to_datetime(text, utc)
        return format_datetime(moment, iso)

    moment = human_to_datetime(text, utc)
    return str(math.floor(moment.timestamp()))


def read_stdin_values(stream: TextIO) -> list[str]:
    """Read non-empty lines from a pipe, or nothing when attached to a terminal."""
    try:
        if stream.isatty():
            return []
        text = stream.read()
    except (OSError, ValueError):
        return []
    return [line.strip() for line in text.splitlines() if line.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="epoch",
        description="Convert between Unix epoch values and human-readable dates.",
        epilog=(
            "Numbers with an absolute value above 10^12 are treated as "
            "milliseconds. Without VALUE the current epoch is printed, "
            "unless values are piped through stdin."
        ),
    )
    parser.add_argument(
        "value",
        nargs="?",
        metavar="VALUE",
        help="epoch number or date string (default: current epoch)",
    )
    parser.add_argument(
        "--utc",
        action="store_true",
        help="use UTC instead of the local timezone",
    )
    parser.add_argument(
        "--iso",
        action="store_true",
        help="print timestamps in ISO-8601 form with a T separator",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.value is not None:
            print(convert(args.value, args.utc, args.iso))
            return 0

        values = read_stdin_values(sys.stdin)
        if not values:
            print(int(time.time()))
            return 0

        results = [convert(value, args.utc, args.iso) for value in values]
        for result in results:
            print(result)
    except BrokenPipeError:
        return 1
    except ValueError as exc:
        print(f"epoch: {exc}", file=sys.stderr)
        return 2
    except (OverflowError, OSError) as exc:
        print(f"epoch: value out of range: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
