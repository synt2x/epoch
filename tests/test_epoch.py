"""Tests for epoch: conversion in both directions and CLI behaviour."""

from __future__ import annotations

import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "epoch.py"


def run_cli(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def utc_epoch(year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> int:
    moment = datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)
    return int(moment.timestamp())


def test_no_arguments_prints_current_epoch() -> None:
    before = int(time.time())
    result = run_cli()
    after = int(time.time())

    assert result.returncode == 0
    value = int(result.stdout.strip())
    assert before <= value <= after


def test_epoch_zero_in_utc() -> None:
    result = run_cli("0", "--utc")

    assert result.returncode == 0
    assert result.stdout == "1970-01-01 00:00:00 +0000\n"


def test_negative_epoch_in_utc() -> None:
    result = run_cli("-1", "--utc")

    assert result.returncode == 0
    assert result.stdout == "1969-12-31 23:59:59 +0000\n"


def test_milliseconds_are_detected() -> None:
    result = run_cli("1700000000123", "--utc")

    assert result.returncode == 0
    assert result.stdout == "2023-11-14 22:13:20 +0000\n"


def test_seconds_below_millisecond_threshold() -> None:
    result = run_cli("1000000000", "--utc")

    assert result.returncode == 0
    assert result.stdout == "2001-09-09 01:46:40 +0000\n"


def test_local_time_matches_the_local_timezone() -> None:
    result = run_cli("0")

    assert result.returncode == 0
    printed = result.stdout.strip()
    parsed = datetime.strptime(printed, "%Y-%m-%d %H:%M:%S %z")
    assert int(parsed.timestamp()) == 0


def test_date_only_string_becomes_epoch() -> None:
    result = run_cli("2026-11-30", "--utc")

    assert result.returncode == 0
    assert result.stdout.strip() == str(utc_epoch(2026, 11, 30))


def test_datetime_string_becomes_epoch() -> None:
    result = run_cli("2026-11-30 12:34:56", "--utc")

    assert result.returncode == 0
    assert result.stdout.strip() == str(utc_epoch(2026, 11, 30, 12, 34, 56))


def test_iso_string_with_zulu_offset() -> None:
    result = run_cli("2026-11-30T12:34:56Z", "--utc")

    assert result.returncode == 0
    assert result.stdout.strip() == str(utc_epoch(2026, 11, 30, 12, 34, 56))


def test_iso_string_with_explicit_offset() -> None:
    result = run_cli("2026-11-30T15:34:56+03:00")

    assert result.returncode == 0
    assert result.stdout.strip() == str(utc_epoch(2026, 11, 30, 12, 34, 56))


def test_invalid_string_exits_with_two() -> None:
    result = run_cli("not-a-date")

    assert result.returncode == 2
    assert result.stdout == ""
    assert "cannot parse date" in result.stderr


def test_invalid_calendar_date_exits_with_two() -> None:
    result = run_cli("2026-13-40")

    assert result.returncode == 2
    assert result.stderr.startswith("epoch:")


def test_iso_flag_uses_t_and_offset() -> None:
    result = run_cli("0", "--utc", "--iso")

    assert result.returncode == 0
    assert result.stdout == "1970-01-01T00:00:00+00:00\n"


def test_iso_flag_in_local_time_is_parseable() -> None:
    result = run_cli("0", "--iso")

    assert result.returncode == 0
    printed = result.stdout.strip()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", printed)
    assert int(datetime.fromisoformat(printed).timestamp()) == 0


def test_piped_stdin_value() -> None:
    result = run_cli("--utc", stdin="0\n")

    assert result.returncode == 0
    assert result.stdout == "1970-01-01 00:00:00 +0000\n"


def test_piped_stdin_multiple_values() -> None:
    result = run_cli("--utc", stdin="0\n1\n")

    assert result.returncode == 0
    assert result.stdout == (
        "1970-01-01 00:00:00 +0000\n"
        "1970-01-01 00:00:01 +0000\n"
    )


def test_empty_stdin_falls_back_to_current_epoch() -> None:
    result = run_cli(stdin="")

    assert result.returncode == 0
    int(result.stdout.strip())


def test_piped_invalid_value_exits_with_two() -> None:
    result = run_cli(stdin="nope\n")

    assert result.returncode == 2
    assert result.stdout == ""


def test_empty_argument_exits_with_two() -> None:
    result = run_cli("")

    assert result.returncode == 2
    assert "empty value" in result.stderr


def test_version() -> None:
    result = run_cli("--version")

    assert result.returncode == 0
    assert result.stdout.startswith("epoch ")


def test_help_mentions_options() -> None:
    result = run_cli("--help")

    assert result.returncode == 0
    assert "--utc" in result.stdout
    assert "--iso" in result.stdout
    assert "--version" in result.stdout
