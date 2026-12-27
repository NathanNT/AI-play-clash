"""The shape of an examination: how many attacks of each sort, and how the sorts are mixed. Everything here is a share; nothing is a village."""

import random
from fractions import Fraction

SAME, ABOVE, BELOW = "same", "above", "below"
LEGEND = ("legend_one", "legend_two", "legend_three")                   # the Legend League's settings, the hardest first
# Attacks by Town Hall of the army, 2,048 in all. Above and below: the village's Town Hall. At TH 4 nothing is attacked below, at TH 19 nothing is above.
SHAPE = {4: {SAME: 51, ABOVE: 13}, **{hall: {SAME: 48, ABOVE: 13, BELOW: 3} for hall in range(5, 9)}, **{hall: {SAME: 72, ABOVE: 19, BELOW: 5} for hall in range(9, 14)},
         **{hall: {SAME: 96, ABOVE: 26, BELOW: 6} for hall in range(14, 18)}, 18: {SAME: 144, ABOVE: 64, BELOW: 16, "legend_two": 48, "legend_three": 48},
         19: {SAME: 240, BELOW: 32, **{setting: 48 for setting in LEGEND}}}
STEP = {ABOVE: 1, BELOW: -1}
ARMY = {"exact": 922, "modified": 717, "free": 409}                     # as players use it; with one to three small changes; composed freely but sensibly. Before ``raise_standard``
OWN_CASTLE = {"usual": .6, "changed": .1, "other": .1, "half": .1, "empty": .1}
ENEMY_CASTLE = {"empty": .333, "known": .279, "variation": .169, "random": .119, "half": .1}
FULL = ("known", "variation", "random")                                 # the sorts that fill the whole castle, the only ones under the rules of the Legend League
UPGRADES = {"full": .5, "progress": .5}                                 # of the village, and of the army
PACE = {"usual": .8, "behind": .1, "rushed": .1}                        # of a village in progress: far behind, or gone up a level too fast
CHANGES = {1: .6, 2: .3, 3: .1}
LEVELS_AROUND = {0: .6, -1: .12, -2: .08, 1: .12, 2: .08}                # of a troop in the enemy castle: levels above or below the best its Town Hall trains
# One examination, read at five levels: every attack has one label, and all five are always told together.
LEVELS = {"Standard": "an army as players use it, a village of its own Town Hall", "Varied": "the army, its castle or the match-up is not the usual one", "Unfamiliar": "an army composed freely: at least 40 % of its camp differs from every known army of its Town Hall",
          "Hard": "a village one Town Hall above", "Legend": "the rules of the Legend League"}
STANDARD = 1 / 4                                                        # share of the attacks of each Town Hall at the Standard level, the one everybody reads first
CLOSED = 1 / 3                                                          # share of the groups of villages put aside for a last confirmation
TRIES = 80


def level_of(part, army_kind, own_castle):
    """The label of an attack. The first line that is true decides."""
    if part in LEGEND:
        return "Legend"
    if part == ABOVE:
        return "Hard"
    if army_kind == "free":
        return "Unfamiliar"
    return "Standard" if part == SAME and army_kind == "exact" and own_castle == "usual" else "Varied"


def counts(shares, total):
    """{name: whole number}: the shares of a total, largest remainders first. In fractions: Python 3.12 changed the last digit of a sum, and with it the examination."""
    shares = {name: Fraction(str(share)) for name, share in shares.items()}
    whole = sum(shares.values())
    exact = {name: total * share / whole for name, share in shares.items()}
    out = {name: int(value) for name, value in exact.items()}
    for name in sorted(shares, key=lambda name: (out[name] - exact[name], str(name)))[:total - sum(out.values())]:
        out[name] += 1
    return out


def spread(values, groups, rng, tries=TRIES):
    """Put ``values`` on the places so that every group gets its share of each, as closely as whole numbers allow. It starts from chance, then two places
    exchange their values whenever this moves no group away from its share. ``groups``: lists of one label per place. The totals never move."""
    values, size = list(values), len(values)
    rng.shuffle(values)
    names = sorted(set(values), key=str)
    if len(names) < 2:
        return values
    number, total = {name: n for n, name in enumerate(names)}, [0] * len(names)
    held = [number[value] for value in values]
    for value in held:
        total[value] += 1
    tables = []
    for labels in groups:
        place = {label: n for n, label in enumerate(sorted(set(labels), key=str))}
        if len(place) < 2:
            continue
        rows, sizes = [[0] * len(names) for _ in place], [0] * len(place)
        for label, value in zip(labels, held):
            rows[place[label]][value] += 1
            sizes[place[label]] += 1
        wanted = [[count * part / size for part in total] for count in sizes]
        tables.append(([place[label] for label in labels], rows, wanted, [[1 / (cell + .5) for cell in row] for row in wanted]))
    draw = rng.random
    for _ in range(tries * size):
        i, j = int(draw() * size), int(draw() * size)
        a, b = held[i], held[j]
        if a == b:
            continue
        worse = 0.0
        for where, rows, wanted, weight in tables:
            p, q = where[i], where[j]
            if p != q:                                                  # (n + 1 - w)^2 - (n - w)^2 = 2 (n - w) + 1, and the same for one less
                rp, wp, kp, rq, wq, kq = rows[p], wanted[p], weight[p], rows[q], wanted[q], weight[q]
                worse += (1 - 2 * (rp[a] - wp[a])) * kp[a] + (1 + 2 * (rp[b] - wp[b])) * kp[b] + (1 - 2 * (rq[b] - wq[b])) * kq[b] + (1 + 2 * (rq[a] - wq[a])) * kq[a]
        if worse <= 1e-12:
            for where, rows, _, _ in tables:
                p, q = where[i], where[j]
                rows[p][a] -= 1
                rows[p][b] += 1
                rows[q][b] -= 1
                rows[q][a] += 1
            held[i], held[j] = b, a
    return [names[value] for value in held]


def shape(attacks, halls, villages):
    """{Town Hall: {part: attacks}} for this number of attacks and these Town Halls. A part whose villages are missing goes to the same Town Hall."""
    wanted = {(hall, part): number for hall in halls for part, number in SHAPE[hall].items()}
    out = {}
    for (hall, part), number in counts(wanted, attacks).items():
        there = part if part == SAME or villages.get(hall + STEP.get(part, 0)) else SAME
        out.setdefault(hall, {}).setdefault(there, 0)
        out[hall][there] += number
    return out


def standard_wanted(rows):
    """{Town Hall of the army: Standard attacks it should have}."""
    halls = {hall: sum(row["army_hall"] == hall for row in rows) for hall in sorted({row["army_hall"] for row in rows})}
    return counts(halls, round(STANDARD * len(rows)))


def raise_standard(places, give):
    """Bring each Town Hall to its quarter of Standard attacks. They come from the Varied ones that miss a single thing, the exact army or its usual castle, from both
    groups in proportion to their size, as close as possible to the other shares. They get it back; their village and their army stay the same."""
    for hall, wanted in standard_wanted(places).items():
        here = [row for row in places if row["army_hall"] == hall]
        may = [row for row in here if row["part"] == SAME and row["army_kind"] != "free" and (row["army_kind"] == "exact") != (row["own_castle"] == "usual")]
        need = min(len(may), wanted - sum(level_of(row["part"], row["army_kind"], row["own_castle"]) == "Standard" for row in here))
        if need > 0:
            for row in may:
                row["misses"] = "army" if row["own_castle"] == "usual" else "castle"
            give("raised", {True: need, False: len(may) - need}, ("misses",), ("own_castle",), ("enemy_castle",), ("village_upgrades",), ("army_upgrades",), ("army",), rows=may)
            for row in may:
                del row["misses"]
                if row.pop("raised"):
                    row.update(army_kind="exact", own_castle="usual")


def fill_legend(places, give):
    """In the Legend League the enemy castle is always full: a defender chooses its troops apart, and they stay from one defence to the next. The attacks drawn with an empty
    or a half-full castle take one of the full sorts, in their usual proportions. Nothing else of them moves, and nothing moves outside the league."""
    may = [row for row in places if row["part"] in LEGEND and row["enemy_castle"] not in FULL]
    give("enemy_castle", {name: ENEMY_CASTLE[name] for name in FULL}, ("army_hall", "part"), ("army_kind",), ("own_castle",), ("village_upgrades",), ("army_upgrades",), rows=may)


def lay_out(attacks, villages, armies, word):
    """One row for each attack, with its sorts, its village and its army's name. ``villages``: {Town Hall: names}; ``armies``: {Town Hall: names}."""
    halls = sorted(hall for hall in SHAPE if villages.get(hall) and armies.get(hall))
    places = [{"army_hall": hall, "part": part, "family": "legend" if part in LEGEND else part, "village_hall": hall + STEP.get(part, 0)}
              for hall, parts in shape(attacks, halls, villages).items() for part, number in parts.items() for _ in range(number)]
    chance = lambda *what: random.Random(":".join(map(str, (word, *what))))      # noqa: E731

    def give(name, shares, *groups, rows=places):
        if rows:
            whole = shares if sum(shares.values()) == len(rows) and all(isinstance(share, int) for share in shares.values()) else counts(shares, len(rows))
            labels = [[tuple(row[key] for key in keys) for row in rows] for keys in groups]
            for row, value in zip(rows, spread([value for value, number in whole.items() for _ in range(number)], labels, chance("spread", name, rows[0]["army_hall"], len(rows)))):
                row[name] = value

    give("army_kind", ARMY, ("family",), ("army_hall",), ("army_hall", "part"))
    give("own_castle", OWN_CASTLE, ("family",), ("army_hall",), ("army_kind",), ("army_kind", "family"))
    give("enemy_castle", ENEMY_CASTLE, ("family",), ("army_hall",), ("army_kind",), ("own_castle",), ("army_kind", "family"))
    give("village_upgrades", UPGRADES, ("family",), ("army_hall",), ("army_kind",), ("own_castle",), ("enemy_castle",))
    give("army_upgrades", UPGRADES, ("family",), ("army_hall",), ("army_kind",), ("own_castle",), ("enemy_castle",), ("village_upgrades", "family"))
    give("pace", PACE, ("family",), ("army_hall",), ("army_kind",), rows=[row for row in places if row["village_upgrades"] == "progress"])
    for hall in halls:                                                  # each army as often as the others of its level
        rows = [row for row in places if row["army_hall"] == hall and row["army_kind"] != "free"]
        turn = chance("armies", hall).sample(sorted(armies[hall]), len(armies[hall]))
        give("army", {name: len(rows) // len(turn) + (n < len(rows) % len(turn)) for n, name in enumerate(turn)}, ("army_kind",), ("part",), ("own_castle",), ("village_upgrades",), rows=rows)
    for hall in sorted({row["village_hall"] for row in places}):        # and each village as often as the others of its own
        rows = [row for row in places if row["village_hall"] == hall]
        turn = chance("villages", hall).sample(sorted(villages[hall]), len(villages[hall]))
        give("village", {name: len(rows) // len(turn) + (n < len(rows) % len(turn)) for n, name in enumerate(turn)}, ("army_hall", "part"), ("army_kind",), ("village_upgrades",), ("enemy_castle",), rows=rows)
    raise_standard(places, give)
    fill_legend(places, give)
    chance("order").shuffle(places)                                     # a number says nothing, and any first part of the examination looks like the whole
    return [{"number": number, **{key: value for key, value in row.items() if key != "family"}} for number, row in enumerate(places)]
