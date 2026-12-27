#!/usr/bin/env python3
"""Draw your own examination: 2,048 fixed attacks on villages your player never learned from.

    python make_exam.py demo                                              # everything, on an invented game, in a few seconds
    python make_exam.py demo --villages ../clash-battle-engine/examples/villages   # the same on real villages, already public
    python make_exam.py cards   --database <game_database> --out cards.json
    python make_exam.py make    --villages <folder> --armies armies.json --cards cards.json --out exam.json [--learned learned.txt] [--settings settings.json] [--word secret]
    python make_exam.py check   exam.json [--learned learned.txt --villages <folder> --cards cards.json]
    python make_exam.py margins exam.json                                 # how big a difference this examination can detect
    python make_exam.py score   exam.json one.jsonl                       # one player: the five levels, always together
    python make_exam.py compare exam.json one.jsonl two.jsonl             # two players on the same attacks

Between ``make`` and ``score``, play_exam.py plays it with your player.

The same word, villages, armies and cards give the same examination. Keep the word and the examination away from whoever trains the player: a player that
knows its examination has not passed it. docs/exam.md tells the rest.
"""

import argparse
import hashlib
import json
import random
import secrets
import sys
import tempfile
from collections import Counter
from pathlib import Path

from exam import VERSION, armies as A, cards as C, layouts as L, plan as P, score as S

WALL_ORDERS = {"center-out-compartments": .4, "junctions": .2, "perimeter": .2, "random": .2}      # the names clash-battle-engine gives them
BUILDING_ORDERS, TROOP_ORDERS = {"random": 2, "grouped": 1}, ("uniform", "random", "grouped")
HERO_HALL, HEROES_FROM = 1_000_071, 8                                   # layouts older than this building make an engine send no defending hero: villages too easy
CHARGED_FROM = 18                                                      # Town Hall where the defences can be supercharged
FEW = 10                                                                # villages of a Town Hall under which the program warns
DONE, WALLS = (75, 15), (70, 20)                                        # share of a level's upgrades already done, buildings and walls: mean, deviation
SHORT = 16                                                              # characters under which a word can be guessed, and the examination drawn again by anybody


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def within(rng, mean, deviation, low=0, high=100):
    """A normal draw, made again while it falls outside: no pile of villages exactly at 100 %."""
    while not low <= (value := rng.gauss(mean, deviation)) <= high:
        pass
    return round(value)


def village_of(row, group, rng):
    hall, out = row["village_hall"], {"name": row["village"], "group": group, "town_hall": row["village_hall"], "mode": "max"}
    if row["village_upgrades"] == "progress":
        done = rng.randint(40, 55) if row["pace"] == "behind" else within(rng, *DONE)
        walls = within(rng, WALLS[0] + .5 * WALLS[1] / DONE[1] * (done - DONE[0]), WALLS[1] * .75 ** .5)      # who is late on buildings is often late on walls
        out.update(mode="progress", progress=done, wall_progress=walls, building_order=A.pick(rng, BUILDING_ORDERS), wall_order=A.pick(rng, WALL_ORDERS),
                   progression_range=[hall - 2 if row["pace"] == "rushed" else hall - 1, hall], seed=rng.randrange(2**31))
    elif hall >= CHARGED_FROM:
        out["supercharge"] = 2                                          # a complete village has its Supercharges too
    return out


def castles_of(row, village, cards, word):
    """The enemy castle, written for each level it may have in this village: a village in progress may be late on it. Every size starts from the same draw. A castle made for the
    biggest one and cut down afterwards would keep holes, and troops it cannot receive."""
    hall, out = village["town_hall"], []
    for level, room, since in cards.castles(village.get("progression_range", [hall])[0], hall):
        rng = random.Random(f"{word}:castle:{row['number']}")
        counts = A.enemy_castle(row["enemy_castle"], hall, cards, rng, since)
        out.append({"level": level, "room": room, "units": [{"id": cards["troop", name]["id"], "name": name, "count": number, "level": A.enemy_level(name, hall, cards, rng, since)} for name, number in sorted(counts.items())]})
    return out


def attack_of(row, known, group, cards, word):
    """One attack, written whole: nothing is left to chance once this is on disk."""
    rng, hall = random.Random(f"{word}:attack:{row['number']}"), row["army_hall"]
    if row["army_kind"] == "free":
        army, changes = A.unfamiliar(hall, cards, rng, list(known[hall].values())), []
    else:
        army, changes = known[hall][row["army"]], []
        if row["army_kind"] == "modified":
            army, changes = A.modified(army, cards, rng, A.how_many_changes(rng), row["own_castle"] in ("usual", "half"))
    if found := A.problems(army, cards):
        raise SystemExit(f"attack {row['number']}, {army['name']}: {'; '.join(found)}")
    others = [one["castle"] for name, one in sorted(known[hall].items()) if name != army["name"] and one.get("castle")]
    percent = {"mode": "full"} if row["army_upgrades"] == "full" else {"mode": "progress", "method": rng.choice(TROOP_ORDERS), "percent": within(rng, *DONE), "seed": rng.randrange(2**31)}
    listed = lambda kind, counts, level=None: [{"id": cards[kind, name]["id"], "name": name, "count": number, **({"level": level(kind, name)} if level else {})}      # noqa: E731
                                               for name, number in sorted(counts.items()) if number]
    castle, castle_kind = A.own_castle(row["own_castle"], army, others, cards, rng)
    ours, machine, village = lambda kind, name: A.own_level(kind, name, hall, cards), castle.get("siege"), village_of(row, group, rng)
    return {
        "number": row["number"], "level": P.level_of(row["part"], row["army_kind"], row["own_castle"]), "part": row["part"], "army_hall": hall,
        "village": village,
        "battle_modifier": row["part"] if row["part"] in P.LEGEND else None,
        "army": {"kind": row["army_kind"], "name": army["name"], "changes": changes, "units": listed("troop", army["units"]), "spells": listed("spell", army.get("spells", {})),
                 "heroes": army.get("heroes", []), "upgrades": percent},
        "own_castle": {"kind": castle_kind, "units": listed("troop", castle["units"], ours), "spells": listed("spell", castle.get("spells", {}), ours),
                       "siege": {"id": cards["siege", machine]["id"], "name": machine, "level": ours("siege", machine)} if machine else None},
        # What the player must never read. The traps and hidden defences stand where the layout puts them.
        "hidden": {"enemy_castle": {"kind": row["enemy_castle"], "castles": castles_of(row, village, cards, word)},
                   "battle_seed": rng.randrange(1, 2**31), "late_ticks": rng.randrange(0, 40), "hand_seed": rng.randrange(2**31)}}


def learned_names(path):
    return {line.strip().removesuffix(".json") for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()} if path else set()


def settings_of(path):
    """The numbers the game's servers send with every battle, by the names your engine gives them. None is in this repository."""
    settings = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(settings, dict) or not settings or not all(isinstance(value, (bool, int, float)) for value in settings.values()):
        raise SystemExit(f"{path}: a name and a number for each setting, nothing else")
    return settings


def make(villages, armies, cards, word, attacks=2048, learned=(), closed=P.CLOSED, say=print, settings=None):
    """(the examination, names of the villages put aside for a last confirmation)."""
    kin, by_hall = L.groups(villages, cards.sizes), {}
    lost = {kin[name] for name in learned if name in kin}
    if unknown := len(set(learned) - set(kin)):
        say(f"WARNING: {unknown} of the {len(set(learned))} villages learned from are not in the folder. Their near copies cannot be recognised: add their files")
    free = {name: group for name, group in kin.items() if group not in lost}
    say(f"{len(villages)} villages in {len(set(kin.values()))} groups of near copies; {len(villages) - len(free)} left out, learned from or too close to one that was")
    aside, halls = set(), {}
    for name, group in free.items():
        halls.setdefault(min(villages[one].town_hall for one in kin if kin[one] == group), set()).add(group)
    for hall, groups in sorted(halls.items()):
        order = sorted(groups)
        random.Random(f"{word}:closed:{hall}").shuffle(order)
        aside |= set(order[:round(closed * len(order))])
    for name, group in free.items():
        if group not in aside:
            by_hall.setdefault(villages[name].town_hall, []).append(name)
    known = {}
    if wrong := [f"{army['name']}, Town Hall {army['town_hall']}: {'; '.join(found)}" for army in armies if (found := A.problems(army, cards))]:
        raise SystemExit("armies this copy of the game would refuse. Names change from one version of the game to the next: take those of your card file\n  " + "\n  ".join(wrong))
    for army in armies:
        if army["name"] in known.setdefault(army["town_hall"], {}):
            raise SystemExit(f"two armies are called {army['name']} at Town Hall {army['town_hall']}")
        known[army["town_hall"]][army["name"]] = army
    if skipped := sorted(set(P.SHAPE) - {hall for hall in P.SHAPE if by_hall.get(hall) and known.get(hall)}):
        say(f"Town Halls {', '.join(map(str, skipped))}: no village or no army, their attacks go to the others. The examination no longer covers the whole game")
    if len(skipped) == len(P.SHAPE):
        raise SystemExit("no Town Hall has both a village and an army")
    if old := [name for name in free if villages[name].town_hall >= HEROES_FROM and not villages[name].places[0].get(HERO_HALL)]:
        say(f"WARNING: {len(old)} villages have no Hero Hall. clash-battle-engine gives them one since 27 December 2026. Another engine may send them no defending hero, which makes them too easy: then leave them out, or add the building ({', '.join(sorted(old)[:3])}...)")
    if few := [hall for hall in sorted(by_hall) if hall in known and len(by_hall[hall]) < FEW]:
        say(f"fewer than {FEW} villages at Town Halls {', '.join(map(str, few))}: each will come back many times, and the margins grow")
    if alone := [hall for hall in sorted(known) if hall in by_hall and len(known[hall]) == 1]:
        say(f"only one army at Town Halls {', '.join(map(str, alone))}: « the castle of another army » will be a changed castle there")
    rows = P.lay_out(attacks, by_hall, known, word)
    standard = Counter(row["army_hall"] for row in rows if P.level_of(row["part"], row["army_kind"], row["own_castle"]) == "Standard")
    if short := [f"{hall} ({standard[hall]} of {wanted})" for hall, wanted in P.standard_wanted(rows).items() if standard[hall] < wanted]:
        say(f"too few attacks could become Standard at Town Halls {', '.join(short)}: that level is smaller there")
    if not settings:
        say("no server settings given: every battle is played with those your engine starts with. Write it next to your scores")
    out = {"format": VERSION, "server_settings": settings or {}, "attacks": [attack_of(row, known, kin[row["village"]], cards, word) for row in rows]}
    if near := sorted((max(A.common({unit["name"]: unit["count"] for unit in row["army"]["units"]}, army["units"], cards) for army in known[row["army_hall"]].values()), row["army_hall"]) for row in out["attacks"] if row["army"]["kind"] == "free"):
        say(f"freely composed armies: the closest to one of yours shares {100 * near[-1][0]:.0f} % of its camp with it")
        if far := [hall for share, hall in near if share > A.ALIKE + 1e-9]:
            say(f"WARNING: {len(far)} of these {len(near)} share more than {100 * A.ALIKE:.0f} %, at Town Halls {', '.join(map(str, sorted(set(far))))}: your armies and cards leave nothing further. « Unfamiliar » says less there")
    out["villages"] = {name: L.seal(villages[name].path) if getattr(villages[name], "path", None) else None for name in sorted({row["village"] for row in rows})}
    out["digest"] = digest(out)
    return out, sorted(name for name, group in free.items() if group in aside)


def read(path):
    exam = json.loads(Path(path).read_text(encoding="utf-8"))
    if exam.get("format") != VERSION:
        raise SystemExit(f"{path}: made by another version ({exam.get('format')}, this is {VERSION}). Grades of two versions do not compare")
    if digest({key: value for key, value in exam.items() if key != "digest"}) != exam["digest"]:
        raise SystemExit(f"{path} was changed after it was made: its grades mean nothing")
    return exam


def table(exam):
    rows, lines = exam["attacks"], []
    for title, key in (("level", lambda row: row["level"]), ("village", lambda row: row["part"]), ("army", lambda row: row["army"]["kind"]), ("own castle", lambda row: row["own_castle"]["kind"]),
                       ("enemy castle", lambda row: row["hidden"]["enemy_castle"]["kind"]), ("village upgrades", lambda row: row["village"]["mode"]), ("army upgrades", lambda row: row["army"]["upgrades"]["mode"])):
        found = Counter(map(key, rows))
        lines.append(f"  {title:17}" + ", ".join(f"{name} {number} ({100 * number / len(rows):.0f} %)" for name, number in found.most_common()))
    lines.append(f"  {'server settings':17}" + (", ".join(f"{name} {value}" for name, value in sorted(exam["server_settings"].items())) or "none: those the engine starts with"))
    halls, villages = Counter(row["army_hall"] for row in rows), Counter(row["village"]["name"] for row in rows)
    lines.append(f"  {'Town Halls':17}" + ", ".join(f"{hall}: {number}" for hall, number in sorted(halls.items())))
    lines.append(f"  {'each village':17}{min(villages.values())} to {max(villages.values())} attacks, {len(villages)} villages")
    return "\n".join(lines)


def margins(exam):
    lines = [f"  {'':32}{'attacks':>8}{'villages':>10}{'margin':>9}{'at worst':>10}{'seen 8 times of 10':>20}"]
    for title, some in S.parts(exam).items():
        usual, worst = S.margin(some), S.margin(some, alike=S.AT_WORST)
        lines.append(f"  {title:32}{len(some):>8}{len({row['village']['group'] for row in some}):>10}{usual:>9.1f}{worst:>10.1f}{f'{usual * S.SEEN:.1f} to {worst * S.SEEN:.1f}':>20}")
    return "\n".join([*lines, "  In points of three-star rate. Two players closer than the margin are not told apart."])


def score(exam, one):
    """One player, the five levels first and all of them, whatever they say."""
    found, lines = S.results(one, exam), [f"  {'':32}{'attacks':>8}{'three stars':>13}{'interval':>18}{'mean stars':>12}"]
    for title, rows in S.parts(exam).items():
        share, low, high, stars = S.rate(rows, found)
        lines.append(f"  {title:32}{len(rows):>8}{share:>11.1f} %{f'[{low:.1f} ; {high:.1f}]':>18}{stars:>12.2f}")
    return "\n".join([*lines, "  The five levels go together: never one without the others."])


def compare(exam, one, two):
    a, b, lines = S.results(one, exam), S.results(two, exam), [f"  {'':32}{'attacks':>8}{'first':>9}{'second':>9}{'difference':>14}"]
    told = [S.about(path) for path in (one, two)]
    if len(engines := {f"{row['engine']} {row['version']}" for row in told if row}) > 1:
        lines.insert(0, f"  WARNING: not the same engine ({', '.join(sorted(engines))}). A part of the difference may come from there")
    if all(told):
        lines.insert(0, "  " + "    ".join(f"{place}: {row['player']} {row['player_version']}" for place, row in zip(("first", "second"), told)))
    rate = lambda rows, found: 100 * sum(found[row["number"]][0] for row in rows) / len(rows)      # noqa: E731
    for title, rows in S.parts(exam).items():
        gap, low, high = S.difference(rows, a, b)
        lines.append(f"  {title:32}{len(rows):>8}{rate(rows, a):>7.1f} %{rate(rows, b):>7.1f} %{gap:>+9.1f}  [{low:+.1f} ; {high:+.1f}]" + ("" if low <= 0 <= high else "  told apart"))
    stars = lambda found: sum(row[1] for row in found.values()) / len(found)      # noqa: E731
    return "\n".join([*lines, f"  mean stars: {stars(a):.3f} and {stars(b):.3f}", "  Read the line « all » first: among so many lines, chance alone may mark one « told apart »."])


def demo(real=None):
    """``real``: a folder of real villages. The cards and armies stay invented: nothing of the game is needed."""
    from exam import demo as D
    with tempfile.TemporaryDirectory() as folder:
        villages, armies, cards = D.world(Path(folder))
        layouts, _ = L.read_all(real or villages)
        if not layouts:
            raise SystemExit(f"{real}: no village there")
        exam, aside = make(layouts, armies, C.Cards(cards), "demonstration", 128 if real else 512, learned=() if real else {"th10-000"}, closed=0 if real else P.CLOSED)
        if real:
            print("\nTHIS IS NOT A SERIOUS EXAMINATION: far too few villages, all of them public, with invented armies. It shows the program at work.\n")
            for row in exam["attacks"][:6]:
                army, village = row["army"], row["village"]
                print(f"  attack {row['number']}, {row['level']}: Town Hall {row['army_hall']}, {army['name']} ({army['kind']}), against {village['name']}, "
                      + ("complete" if village["mode"] == "max" else f"{village['progress']} % of its upgrades"))
            print()
        else:
            print("\nOne attack of the examination:\n" + json.dumps(exam["attacks"][0], ensure_ascii=False, indent=1) + "\n\nThe whole examination:\n")
        print(table(exam), f"\n  {len(aside)} villages put aside for a last confirmation\n")
        print(margins(exam))
        for name, strength in (("one", .62), ("two", .55)):
            (Path(folder) / f"{name}.jsonl").write_text("\n".join(json.dumps(row) for row in D.play(exam, strength, name)), encoding="utf-8")
        print("\nAn invented player:\n" + score(exam, Path(folder) / "one.jsonl"))
        print("\nThe same against another invented player, a little weaker:\n" + compare(exam, Path(folder) / "one.jsonl", Path(folder) / "two.jsonl")
              + "\n  With so few attacks, chance may even put the weaker one ahead.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("demo", "cards", "make", "check", "margins", "score", "compare"))
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--villages", type=Path)
    parser.add_argument("--armies", type=Path)
    parser.add_argument("--cards", type=Path)
    parser.add_argument("--learned", type=Path, help="names of the villages your player learned from, one per line")
    parser.add_argument("--word", help="the secret every draw starts from; a random one is made when you give none")
    parser.add_argument("--settings", type=Path, help="the settings of the game's servers, one number for each name; written in the examination, the same for every attack")
    parser.add_argument("--attacks", type=int, default=2048)
    parser.add_argument("--closed", type=float, default=P.CLOSED, help="share of the villages put aside for a last confirmation; 0 to draw from villages already put aside")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    need = lambda *names: [parser.error(f"{args.command} needs --{name}") for name in names if getattr(args, name) is None]      # noqa: E731
    if args.command == "demo":
        return demo(args.villages)
    if args.command == "cards":
        need("database", "out")
        args.out.write_text(json.dumps(C.from_database(args.database), ensure_ascii=False, indent=1), encoding="utf-8")
        return print(f"{args.out}: made from your copy of the game. Do not publish it")
    if args.command == "make":
        need("villages", "armies", "cards", "out")
        if args.out.exists():
            raise SystemExit(f"{args.out} exists. An examination is drawn once: give another name")
        if args.word and len(args.word) < SHORT:
            raise SystemExit(f"--word: at least {SHORT} characters that nobody can guess. Whoever finds the word and has the same villages draws your examination again. Without --word, one is made for you")
        if not args.villages.is_dir():
            raise SystemExit(f"{args.villages}: no such folder")
        cards = C.load(args.cards)
        villages, left = L.read_all(args.villages, cards.names)
        for path in args.villages.rglob("*.json"):
            if path.stem in villages:
                villages[path.stem].path = path
        if left:
            print(f"left aside, not villages: {'; '.join(left[:3])}{f' and {len(left) - 3} more' * (len(left) > 3)}")
        if not args.learned:
            print("WARNING: no list of villages learned from (--learned). Nothing here can tell whether your player has already seen some of them")
        word = args.word or secrets.token_hex(16)
        exam, aside = make(villages, json.loads(args.armies.read_text(encoding="utf-8"))["armies"], cards, word, args.attacks, learned_names(args.learned), args.closed,
                           settings=settings_of(args.settings) if args.settings else None)
        args.out.write_text(json.dumps(exam, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        args.out.with_suffix(".secret.json").write_text(json.dumps({"word": word, "put_aside": aside}, indent=1), encoding="utf-8")
        return print(f"{table(exam)}\n{args.out}: {len(exam['attacks'])} attacks, {exam['digest'][:12]}. The word and the {len(aside)} villages put aside are in {args.out.with_suffix('.secret.json').name}: "
                     "keep that file away from the player")
    if not args.files:
        parser.error(f"{args.command} needs an examination")
    exam = read(args.files[0])
    if args.command == "check":
        print(f"{args.files[0]}: whole, {len(exam['attacks'])} attacks, {exam['digest'][:12]}\n{table(exam)}")
        if learned := learned_names(args.learned):
            need("villages", "cards")
            cards = C.load(args.cards)
            kin = L.groups(L.read_all(args.villages, cards.names)[0], cards.sizes)
            if wrong := {kin.get(name, name) for name in learned} & {kin.get(name, name) for name in exam["villages"]}:
                raise SystemExit(f"VOID: this player learned from villages of the examination, or from near copies of them. Found: {len(wrong)}")
            if unknown := learned - set(kin):
                raise SystemExit(f"NOT PROVEN: no village of the examination has the name of one learned from, but {len(unknown)} of these {len(learned)} are not in the folder, so their near copies "
                                 "could not be looked for. Add their files")
            print("no village of the examination, nor a near copy at the same or an adjacent Town Hall, among those learned from")
        return None
    if args.command == "margins":
        return print(margins(exam))
    if args.command == "score":
        if len(args.files) != 2:
            parser.error("score needs an examination and one file of results")
        return print(score(exam, args.files[1]))
    if len(args.files) != 3:
        parser.error("compare needs an examination and two files of results")
    return print(compare(exam, args.files[1], args.files[2]))


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        sys.exit(f"{error.filename}: no such file")
    except json.JSONDecodeError as error:
        sys.exit(f"one of these files is not JSON: {error}")
