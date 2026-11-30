# epoch

[![CI](https://github.com/synt2x/epoch/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/epoch/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [Русский](README.ru.md)

⏱️ A tiny CLI that converts Unix epoch values to readable dates and back. Numbers above `10^12` are treated as milliseconds, local time is the default, and `--utc` / `--iso` make the output predictable. Zero dependencies, one file.

```
$ epoch 0 --utc
1970-01-01 00:00:00 +0000

$ epoch 2026-11-30 --utc
1795996800
```

## 🚀 Install

Python 3.10+, zero dependencies.

With pipx, from a clone of this repository:

```bash
git clone https://github.com/synt2x/epoch.git
cd epoch
pipx install .
epoch --version
```

Without pipx, copy the script into a directory on your `PATH`:

```bash
chmod +x epoch.py
mkdir -p ~/.local/bin
cp epoch.py ~/.local/bin/epoch
epoch --version
```

Or run it in place: `python3 epoch.py --help`.

## ✨ Examples

```bash
# 1. Now, as whole seconds (example value)
epoch
# 1795996800

# 2. An epoch value as UTC, then as ISO-8601
epoch 1700000000 --utc
# 2023-11-14 22:13:20 +0000
epoch 1700000000 --utc --iso
# 2023-11-14T22:13:20+00:00

# 3. A date string back to epoch, including piped input
epoch "2026-11-30 12:34:56" --utc
# 1796042096
printf '0\n1700000000123\n' | epoch --utc
# 1970-01-01 00:00:00 +0000
# 2023-11-14 22:13:20 +0000
```

## 🧰 Usage

```
epoch [VALUE] [--utc] [--iso]
```

| Option | Description |
| --- | --- |
| `VALUE` | An epoch number or a date string. Omit it to print the current epoch. |
| `--utc` | Interpret and print in UTC instead of the local timezone. |
| `--iso` | Print timestamps in ISO-8601 form with a `T` separator. |
| `--version` | Print the version. |

### 📌 How values are interpreted

- 🕒 **No `VALUE`**: prints the current epoch in whole seconds. If stdin is a pipe and contains values, each non-empty line is converted instead.
- 🔢 **A whole number**: treated as epoch seconds. Absolute values above `10^12` are treated as milliseconds. The result is `YYYY-MM-DD HH:MM:SS +ZZZZ`.
- 📅 **Anything else**: parsed as `YYYY-MM-DD`, `YYYY-MM-DD HH:MM:SS`, or ISO-8601 (including `Z` and explicit offsets). The result is the epoch in whole seconds.
- 🌍 Strings without an offset use the local timezone, or UTC with `--utc`. Strings with an offset keep it.

## 🚦 Exit codes

| Code | Meaning |
| --- | --- |
| `0` | success |
| `1` | I/O error or a broken pipe |
| `2` | invalid input or a value out of the supported date range |
| `130` | interrupted with Ctrl+C |

## 📌 Behaviour notes

- 🧭 Plain output always ends with the timezone offset, for example `+0300`.
- 🧾 `--iso` prints `2026-11-30T12:34:56+03:00`, which round-trips through `datetime.fromisoformat`.
- 🚫 An empty or whitespace-only argument is invalid and exits `2`.
- 📥 Reading from stdin stops at the first error; already printed lines stay printed.
- 🔒 No network, no temporary files, no root.

## 🧪 Development

```bash
make test
```

or:

```bash
python -m pytest tests -v
```

The suite covers the current time, epoch `0`, negative epochs, milliseconds, date-only and ISO strings, invalid input, `--utc`, `--iso`, piped stdin, `--version` and `--help`.

## 📄 License

MIT
