#!/usr/bin/env python3
"""Have your player play an examination drawn by make_exam.py, and read its score.

    python play_exam.py demo                                              # two example players, on an invented engine: nothing to install, half a minute
    python play_exam.py demo   --player mine.py                           # the same with yours: find its mistakes here, not on your examination
    python play_exam.py ready  exam.json --engine ../clash-battle-engine --villages villages/                    # prepare every attack, play none
    python play_exam.py play   exam.json --engine ../clash-battle-engine --villages villages/ --player mine.py --out mine.jsonl
    python make_exam.py compare exam.json mine.jsonl other.jsonl          # two players on the same attacks

A player is one file with one function, ``play(seen)``: it receives what a person sees and returns its orders. docs/player.md describes both.
Cut the program when you like: the same command goes on where it stopped, and never plays an attack twice.
"""

import argparse
import json
import os
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

import make_exam as M
from exam import cards as C, demo as D, layouts as L, score as S
from exam.lanes import Lanes, fingerprint

HERE = Path(__file__).resolve().parent
SAY = 30                                                                # seconds between two lines of progress


def alone(stream):
    """One program at a time writes a file of results. The system forgets the lock when the program dies."""
    try:
        if os.name == "nt":
            import msvcrt
            stream.seek(1 << 30)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit(f"{stream.name}: another program is writing it") from None


def rows_of(data):
    return [json.loads(line) for line in data.split(b"\n") if line.strip()]


def played(stream, about):
    """(numbers already in the file, whether it was empty), after making sure it is the same examination, player and engine. A line cut in the middle is taken away.
    A file that is not one of ours is refused before anything is touched."""
    stream.seek(0)
    data = stream.read()
    if data:
        try:
            first = json.loads(data.split(b"\n", 1)[0])
        except ValueError:                                              # cut in its very first line, or something else altogether
            first = {"examination": None} if b"\n" not in data and data.startswith(b'{"examination"') else None
        if not isinstance(first, dict) or "examination" not in first:
            raise SystemExit(f"{stream.name} exists, and it is not a file of results of this program. Nothing was touched: give another name with --out")
    whole = data[:data.rfind(b"\n") + 1]
    if len(whole) < len(data):
        stream.truncate(len(whole))
    if not whole:
        stream.write((json.dumps(about) + "\n").encode())
        return set(), True
    first, *rows = rows_of(whole)
    for key, what in (("examination", "examination"), ("player_version", "player"), ("version", "engine")):
        if first.get(key) != about[key]:
            raise SystemExit(f"{stream.name}: begun with another {what} ({str(first.get(key))[:12]}, now {about[key][:12]}). A score mixes nothing: give another name with --out")
    return {row["number"] for row in rows}, False


def play(exam, player, engine, out, lanes=1, name=None, say=print, opened=lambda about: None):
    """Play what is missing of the examination. One line of the file for each attack, written as soon as it is over; nothing is said of the stars before the end.
    ``opened`` is told just before the first attack of a new file."""
    player, out = Path(player), Path(out)
    print_of_player = fingerprint(player)
    with Lanes(lanes, str(player), engine, exam["server_settings"]) as crew, open(out, "ab+") as stream:
        alone(stream)
        about = {"examination": exam["digest"], "attacks": len(exam["attacks"]), "player": name or player.stem, "player_version": print_of_player, **crew.about}
        done, new = played(stream, about)
        missing = [attack for attack in exam["attacks"] if attack["number"] not in done]
        say(f"{about['player']} {print_of_player}, {about['engine']} {about['version']}: {len(done)} attacks already played, {len(missing)} to play")
        start = told = time.monotonic()
        count, broken = 0, []

        def over(number, row):
            nonlocal count, told
            stream.write((json.dumps({"number": number, **row}) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
            count += 1
            if row.get("error"):
                broken.append((number, row["error"]))
                if len(broken) == count == 3:
                    raise SystemExit(f"your player broke down in its first three attacks: {row['error']}\nThey count. Solve it on « play_exam.py demo --player {player} », then start again with another --out: a player that changed is another player")
            if time.monotonic() - told > SAY:
                told = time.monotonic()
                say(f"  {len(done) + count} of {len(exam['attacks'])}, about {(told - start) / count * (len(missing) - count) / 60:.0f} minutes left")
        if new:
            opened(about)
        if missing:
            crew.play(missing, over)
    rows = rows_of(out.read_bytes())[1:]
    wrong = [row for row in rows if row.get("error")]
    say(f"{sum(row['placed'] for row in rows) / len(rows):.0f} cards placed in an attack, {sum(row['refused'] for row in rows) / len(rows):.1f} orders refused, "
        f"{sum(row['thinking'] for row in rows) / len(rows):.1f} thousandths of a second to decide")
    reasons = Counter()
    for row in rows:
        reasons.update(row.get("refusals", {}))
    if reasons:
        say("the most frequent refusals: " + "; ".join(f"{why} ({number} times)" for why, number in reasons.most_common(4)))
    if wrong:
        say(f"WARNING: your player broke down in {len(wrong)} attacks. They count as they ended. The first: attack {wrong[0]['number']}, {wrong[0]['error']}")


def written_down(path, out):
    """The rule of docs/exam.md: every opening of an examination is counted, one line each in a file next to it. Going on after a cut is not another opening."""
    def opened(about):
        book = path.with_suffix(".openings.txt")
        with open(book, "a", encoding="utf-8", newline="\n") as stream:
            stream.write(f"{time.strftime('%Y-%m-%d %H:%M')}  {about['examination'][:12]}  {about['player']} {about['player_version']}  {about['engine']} {about['version']}  {out.name}\n")
        print(f"opening number {len(book.read_text(encoding='utf-8').splitlines())} of this examination, written in {book.name}", flush=True)
    return opened


def demo(player=None, attacks=96, lanes=2):
    """An invented game and an invented engine: the whole chain, without anything to install."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        villages, armies, cards = D.world(folder)
        exam, _ = M.make(L.read_all(villages)[0], armies, C.Cards(cards), "demonstration", attacks, say=lambda *_: None)
        players = [Path(player) if player else HERE / "players/simple.py", HERE / "players/nothing.py"]
        files = [folder / f"{n}.jsonl" for n in range(2)]
        print("AN INVENTED GAME: these scores say nothing about the real one.\n")
        for one, out in zip(players, files):
            play(exam, one, {"pretend": True, "villages": str(villages)}, out, lanes)
        print(f"\n{players[0].stem}:\n{M.score(exam, files[0])}\n\nThe two together:\n{M.compare(exam, *files)}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("demo", "ready", "play"))
    parser.add_argument("exam", nargs="?", type=Path)
    parser.add_argument("--player", type=Path, help="a file with a function play(seen)")
    parser.add_argument("--name", help="the name of your player in the results; its file otherwise")
    parser.add_argument("--villages", type=Path, help="the folder the examination was drawn from")
    parser.add_argument("--out", type=Path, help="the file of results; give the same one to go on after a cut")
    parser.add_argument("--engine", type=Path, help="your copy of clash-battle-engine, with its game data and its engine prepared")
    parser.add_argument("--engines", type=int, help="how many battles at once, each with its own engine; one if you say nothing")
    parser.add_argument("--runtime", type=Path, help="Linux: the Android userland archive, if it is not where clash-battle-engine puts it")
    parser.add_argument("--bundle", type=Path, help="a prepared bundle of the engine, if it is not where clash-battle-engine puts it")
    parser.add_argument("--android-serial", help="run the battles in this offline Android machine")
    parser.add_argument("--adb", type=Path)
    args = parser.parse_args()
    if args.engines is not None and args.engines < 1:
        parser.error("--engines: one at least")
    if args.command == "demo":
        if given := [name for name in ("exam", "name", "villages", "out", "engine", "runtime", "bundle", "android_serial", "adb") if getattr(args, name) is not None]:
            parser.error(f"demo takes --player and --engines, not {', '.join(given)}: it invents the rest, and keeps nothing")
        return demo(args.player, lanes=args.engines or 2)
    need = [name for name in ("exam", "villages", "engine", *(("player", "out") if args.command == "play" else ())) if getattr(args, name) is None]
    if need:
        parser.error(f"{args.command} needs {', '.join(name if name == 'exam' else f'--{name}' for name in need)}")
    exam = M.read(args.exam)
    engine = {"folder": str(args.engine), "villages": str(args.villages), "seals": exam["villages"], "runtime": args.runtime, "bundle": args.bundle, "adb": args.adb, "android_serial": args.android_serial}
    if args.command == "ready":
        with Lanes(args.engines or 1, None, {**engine, "battles": False}, exam["server_settings"]) as crew:
            told, count, wrong = time.monotonic(), 0, []

            def over(number, row):
                nonlocal told, count
                count += 1
                if time.monotonic() - told > SAY:
                    told = time.monotonic()
                    print(f"  {count} of {len(exam['attacks'])}", flush=True)
            crew.play(exam["attacks"], over, lambda number, why: wrong.append((number, why)) or over(number, None))
        if wrong:
            wrong.sort()
            raise SystemExit("\n".join([*(f"attack {number}: {why}" for number, why in wrong[:20]), f"{len(wrong)} attacks of {len(exam['attacks'])} cannot be prepared" + (", the first 20 are above" if len(wrong) > 20 else "") + ". None was played"]))
        return print(f"{len(exam['attacks'])} attacks ready for {crew.about['engine']} {crew.about['version']}. None was played")
    play(exam, args.player, engine, args.out, args.engines or 1, args.name, say=lambda text: print(text, flush=True), opened=written_down(args.exam, args.out))
    return print(f"\n{args.out}\n{M.score(exam, args.out)}")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        sys.exit(f"{error.filename}: no such file")
    except json.JSONDecodeError as error:
        sys.exit(f"one of these files is not JSON: {error}")
    except KeyboardInterrupt:
        sys.exit("cut. What is played is kept: the same command goes on")
