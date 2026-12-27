"""What an examination can show before anybody plays it, and how two players compare on it.

Results of a player: a JSON Lines file, ``{"number": 0, "stars": 3, "destruction": 100}`` for each attack, the first one played, whatever it gave.
``play_exam.py`` writes such a file. Its first line, without a number, says which examination, which player and which engine it was.
"""

import json
import random
from collections import defaultdict
from math import sqrt
from pathlib import Path

from . import plan as P

# Measured where two of our players met: how much their difference varies from one attack to the next, in points, and how alike two differences on the same
# village are: 0.05 between different armies, the usual case here, 0.17 at worst. Your players may differ from ours: after ``compare``, trust its interval.
VARIES, ALIKE, AT_WORST = 52.5, .05, .17
SEEN = (1.96 + .84) / 1.96                                              # a true difference this many margins wide is seen eight times out of ten


def margin(rows, varies=VARIES, alike=ALIKE):
    """Half of the 95 % interval, in points of three-star rate, for the difference of two players on the same attacks."""
    groups = defaultdict(int)
    for row in rows:
        groups[row["village"]["group"]] += 1
    total = sum(groups.values())
    return 1.96 * varies / sqrt(total) * sqrt(1 + alike * (sum(number ** 2 for number in groups.values()) / total - 1)) if total else float("nan")


def parts(exam):
    """{title: attacks} for the tables, the whole last."""
    rows, out = exam["attacks"], {}
    for title, test in (*((level, lambda row, level=level: row["level"] == level) for level in P.LEVELS), ("village of the same Town Hall", lambda row: row["part"] == "same"), ("village one level above", lambda row: row["part"] == "above"),
                        ("village one level below", lambda row: row["part"] == "below"), ("Town Halls 4 to 9", lambda row: row["army_hall"] <= 9),
                        ("Town Halls 10 to 15", lambda row: 10 <= row["army_hall"] <= 15), ("Town Halls 16 to 19", lambda row: row["army_hall"] >= 16), ("all", lambda row: True)):
        if some := [row for row in rows if test(row)]:
            out[title] = some
    return out


def about(path):
    """What the first line of a file of results says of itself: examination, player, engine. Nothing for a file written by hand."""
    with open(path, encoding="utf-8") as lines:
        first = json.loads(next((line for line in lines if line.strip()), "{}"))
    return {} if "number" in first else first


def results(path, exam):
    """{number: (three stars or not, stars, destruction)}; every attack must be there, once."""
    out = {}
    if (told := about(path).get("examination")) not in (None, exam["digest"]):
        raise SystemExit(f"{path}: played on another examination ({told[:12]}, this one is {exam['digest'][:12]})")
    for line in Path(path).read_bytes().split(b"\n"):
        if line.strip() and "number" in (row := json.loads(line)):
            if row["number"] in out:
                raise SystemExit(f"{path}: attack {row['number']} is there twice; only the first one counts, and you must say which it was")
            out[row["number"]] = (row["stars"] == 3, row["stars"], row["destruction"])
    asked = {row["number"] for row in exam["attacks"]}
    if strange := sorted(set(out) - asked):
        raise SystemExit(f"{path}: this examination has no attack {', '.join(map(str, strange[:5]))}. Its numbers go from {min(asked)} to {max(asked)}")
    if missing := sorted(asked - set(out)):
        raise SystemExit(f"{path}: {len(missing)} attacks are missing, the first is {missing[0]}. An attack that failed to run is played again; it is never left out")
    return out


def difference(rows, one, two, draws=4000, seed=0):
    """(difference in points of three-star rate, lower end, upper end): whole groups of villages are drawn again, since attacks on one village go together."""
    groups = defaultdict(lambda: [0, 0])
    for row in rows:
        cell = groups[row["village"]["group"]]
        cell[0] += one[row["number"]][0] - two[row["number"]][0]
        cell[1] += 1
    cells, rng = list(groups.values()), random.Random(seed)
    means = []
    for _ in range(draws):
        some = rng.choices(cells, k=len(cells))
        means.append(sum(cell[0] for cell in some) / sum(cell[1] for cell in some))
    means.sort()
    gap, low, high = (100 * value for value in (sum(cell[0] for cell in cells) / sum(cell[1] for cell in cells), means[int(.025 * draws)], means[int(.975 * draws)]))
    unseen = min(100, 300 / len(cells))                                 # what never happened on n villages may still happen up to 3 times out of n
    return (gap, max(-100, gap - unseen), min(100, gap + unseen)) if low == high else (gap, low, high)


def rate(rows, found, draws=4000, seed=0):
    """(share of three stars, lower end, upper end, mean stars) of one player: the interval says how much another set of villages could change it."""
    share, low, high = difference(rows, found, {number: (0, 0, 0) for number in found}, draws, seed)
    return (share, max(0, low), high, sum(found[row["number"]][1] for row in rows) / len(rows))
