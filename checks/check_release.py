#!/usr/bin/env python3
"""What must never be in this repository? Run it before every push. Standard library only; ends with 1 when something is wrong.

    python checks/check_release.py                          # this repository, and its git history when there is one
    python checks/check_release.py --private words.txt      # also: words of yours that must not appear (one a line), never printed. What only you must hide goes there, not here
    python checks/check_release.py --final                  # the day it goes out: no empty place either

It looks for: weights and learning states, the game's engine, packages, assets and tables, villages that are not already public (the ones kept for
exams would be among them), players, clans, accounts and devices, secrets, addresses of machines, personal folders, e-mails.
A list of what is allowed, not of what is forbidden, wherever that is possible: a new kind of file is refused until somebody allows it.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {".py", ".md", ".json", ".jsonl", ".png", ".svg", ".gif", ".txt", ".cff", ".bib", ".tex", ".pdf", ".yml", ".toml"}
NAMED = {"LICENSE", ".gitignore", ".gitattributes"}
SKIPPED = {".git", "__pycache__", "out", "data-local"}
MOST = 5_000_000                                                        # bytes of a file
HEADS = {b"\x7fELF": "a compiled library or program", b"MZ": "a Windows program", b"PK\x03\x04": "an archive (weights, a package)", b"\x1f\x8b": "a compressed file",
         b"SC\x00": "a game asset", b"\x28\xb5\x2f\xfd": "a compressed file", b"dex\n": "Android code", b"\x80\x02": "a pickle (weights)", b"\x80\x04": "a pickle", b"\x80\x05": "a pickle"}
# The villages of clash-battle-engine (examples/villages), by name, with a mark of where every object stands. No other village may be here, under any name:
# nobody can tell from here whether it serves in an examination.
PUBLIC_VILLAGES = {"th10-4d8daf4678d4b96e": "c067854342c9a0bd", "th11-8f301803481e60ab": "b3555ceef1a04489", "th12-65c05af0d922a7e2": "b6ee2aaf0fee4b17", "th13-def4c7ef190abb28": "b78ee905dc99dc7f",
                   "th14-d2eb43f21559b7dc": "66d524a526a95ba1", "th15-fe86a64fcc7bb93f": "0da9ca7e2aae4839", "th16-52fb465a38439851": "66c692705c7ce1a7", "th17-76f4e8ad7e7993e8": "76893e8916d7d88a",
                   "th18-9117ac9f11d4cb08": "bb1cacf892763008", "th18-f3b402dc5280b013": "4bd2a8a8ee88e890", "th19-2f03efe41b696c5f": "6306c2b5634307eb", "th19-7def0011b94c5d93": "8109a2e38efc5bfb",
                   "th7-0482fd0344714c78": "fe35f5c51f22acbd", "th8-61cdddf489ae48c2": "bf282163bf674053", "th9-a9092bc728688f3f": "ac455b361e2c9ebc"}
PLACED = 20                                                             # so many objects with a tile make a village layout
WORDS = {
    "a private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "an SSH key": r"ssh-(?:rsa|ed25519) AAAA[0-9A-Za-z+/]{20,}",
    "a token": r"\b(?:gh[opsru]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|(?:sk|rk|pk)-[A-Za-z0-9_-]{20,}|rpa_[A-Z0-9]{20,}|hf_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abpr]-[0-9A-Za-z-]{10,})",
    "a signed token": r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}",
    "a password or key": r"(?i)\b(?:api[_-]?key|secret|passw(?:or)?d|private[_-]?key|credential)[\w-]*[\"']?\s*[:=]\s*[\"'](?=[^\"']*[0-9])[^\"'\s]{12,}[\"']",
    "an address with a login": r"(?<![a-z])[a-z]{2,12}://[^\s/:@\"'`<>]{1,100}:[^\s/@\"'`<>]{3,200}@",
    "an e-mail": r"(?<![\w.%+-])[\w.%+-]{1,64}@(?!users\.noreply|example\.)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?!py\b|md\b|json\b)[A-Za-z]{2,}\b",
    "the way into a machine": r"\bssh\s+-p\s*\d+",
    "a personal folder": r"(?i)\b[A-Z]:[\\/]+Users[\\/]+(?!<|you\b|name\b)[^\\/\s\"']+|/(?:home|Users)/(?!<|you\b|runner\b)[a-z][\w.-]+/|/c/Users/",
    "a village's share link": r"OpenLayout|\bTH\d{1,2}(?::|%3A)(?:HV|WB)(?::|%3A)",
    "a player's or clan's tag": r"(?<![\w&/#])#[0289PYLQGRJCUV]{8,10}\b",
}
KEYS = {"avatar", "avatar_id", "account_id", "home_id", "clan", "clan_tag", "clan_name", "alliance_name", "alliance_id", "player_tag", "player_name", "device", "device_id", "wire_fields", "raw_fields", "replay"}
RULES = {name: re.compile(pattern) for name, pattern in WORDS.items()}
VILLAGE = re.compile(r"\bth\d{1,2}-[0-9a-f]{16}\b")
LONG, PIECE = 20, re.compile(r"[0-9a-z-]{20,}")                           # identifiers this long are compared whole: thousands of them cost nothing
ADDRESS = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")


def outside(address):
    """A machine anyone could reach, not this computer nor a local network."""
    a, b, c, d = map(int, address.split("."))
    return max(a, b, c, d) < 256 and not (a in (0, 10, 127) or a >= 224 or (a, b) in ((192, 168), (169, 254)) or a == 172 and 16 <= b < 32 or a == 100 and 64 <= b < 128)


def keys_of(value):
    if isinstance(value, dict):
        for key, one in value.items():
            yield key
            yield from keys_of(one)
    elif isinstance(value, list):
        for one in value:
            yield from keys_of(one)


def layouts_in(value):
    """Marks of the village layouts inside a JSON value, whatever the names of its fields."""
    if isinstance(value, dict):
        for one in value.values():
            yield from layouts_in(one)
    elif isinstance(value, list):
        placed = [one for one in value if isinstance(one, dict) and isinstance(one.get("x"), (int, float)) and "y" in one]
        if len(placed) >= PLACED:
            kind = lambda one: one["data"].get("global_id") if isinstance(one.get("data"), dict) else one.get("data", one.get("key"))      # noqa: E731
            yield hashlib.sha256(json.dumps(sorted([kind(one), one["x"], one["y"]] for one in placed), default=str).encode()).hexdigest()[:16] if len({type(kind(one)) for one in placed}) == 1 else "?"
        else:
            for one in value:
                yield from layouts_in(one)


def look(name, body, private=(), final=False):
    """[(what, line)] wrong in a file."""
    found, path = [], Path(name)
    if path.suffix.lower() not in ALLOWED and path.name not in NAMED:
        found.append((f"a kind of file nobody allowed ({path.suffix or path.name})", 0))
    if len(body) > MOST:
        return [*found, (f"a file of {len(body) / 1e6:.0f} MB", 0)]
    found += [(what, 0) for head, what in HEADS.items() if body.startswith(head)]
    if path.suffix.lower() in (".png", ".gif", ".pdf"):
        return found + [("a word of the private list", 0) for word in private if word.encode() in body]
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return [*found, ("not a text file", 0)]
    line = lambda at: text.count("\n", 0, at) + 1                       # noqa: E731
    if path.name != "check_release.py":
        found += [(what, line(one.start())) for what, rule in RULES.items() for one in rule.finditer(text)]
    found += [("a village that is not public", line(one.start())) for one in VILLAGE.finditer(text) if one[0] not in PUBLIC_VILLAGES]
    found += [("the address of a machine", line(one.start())) for one in ADDRESS.finditer(text) if outside(one[0])]
    if path.suffix in (".json", ".jsonl"):
        try:
            values = [json.loads(row) for row in text.splitlines() if row] if path.suffix == ".jsonl" else [json.loads(text)]
        except ValueError:
            return [*found, ("not valid JSON", 0)]
        found += [("a village layout that is not one of clash-battle-engine's", 0) for value in values for mark in layouts_in(value) if mark not in PUBLIC_VILLAGES.values()]
        found += [(f"a field of accounts, captures or game tables ({key})", 0) for key in sorted(KEYS & {key for value in values for key in keys_of(value)})]
    if final and path.name != "check_release.py":
        found += [("a place still empty", line(one.start())) for one in re.finditer("TO FILL", text)]
    low = text.casefold()
    found += [("a word of the private list", line(low.index(word))) for word in {word for word in private if len(word) < LONG and word in low} | set(private) & set(PIECE.findall(low))]
    return found


def git(*words):
    return subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True, check=True).stdout


def history(private):
    """Every version of every file ever committed here, and who signed: what a later commit removes stays readable for ever."""
    found, seen = [], set()
    for row in git("log", "--format=%h%x09%ae%x09%ce%x09%B%x00").decode("utf-8", "replace").split("\0"):
        if row.strip():
            commit, *who = row.strip().split("\t", 3)
            found += [(f"commit {commit}", "an e-mail other than GitHub's private address", 0) for mail in who[:2] if not mail.endswith("@users.noreply.github.com")]
            found += [(f"commit {commit}", what, 0) for what, _ in look("message.md", who[2].encode(), private)]
    for row in git("rev-list", "--objects", "--all").decode().splitlines():
        blob, _, name = row.partition(" ")
        if name and blob not in seen and git("cat-file", "-t", blob).strip() == b"blob":
            seen.add(blob)
            found += [(f"history, {name}", *one) for one in look(name, git("cat-file", "blob", blob), private)]
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", type=Path, default=ROOT)
    parser.add_argument("--private", type=Path, help="your own words, one a line: they are searched, never printed")
    parser.add_argument("--final", action="store_true", help="the day it goes out: no place marked TO FILL may be left")
    args = parser.parse_args()
    private = tuple({word.strip().casefold() for word in args.private.read_text(encoding="utf-8").splitlines() if len(word.strip()) > 3}) if args.private else ()
    files = [path for path in sorted(args.folder.rglob("*")) if path.is_file() and not SKIPPED & set(path.relative_to(args.folder).parts)]
    found = [(path.relative_to(args.folder).as_posix(), *one) for path in files for one in look(path.name, path.read_bytes(), private, args.final)]
    if (args.folder / ".git").exists() and args.folder.resolve() == ROOT:
        found += history(private)
    for name, what, line in found[:200]:
        print(f"{name}{f':{line}' if line else ''}: {what}")
    print(f"{len(files)} files, {sum(path.stat().st_size for path in files) / 1e6:.1f} MB, {len(private)} private words: " + (f"{len(found)} PROBLEMS" if found else "nothing wrong"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
