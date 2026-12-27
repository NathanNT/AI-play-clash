"""A simple player, to start from and to compare with. It is weak on purpose: it does the same thing with every army.

1. It looks for the side of the village where the fewest defences would reach it.
2. It puts its troops there in a line, the toughest first, then its machine, its castle and its heroes behind them.
3. It throws its spells on the biggest crowd of its own troops, one every four seconds.
4. It uses the power of a hero that has lost half of its health, and opens the machine once it has arrived.
"""

from math import hypot

EDGE, REACH, CROWD = 50, 13, 4                                          # tiles on a side of the map; how far a defence matters; radius of a crowd


def line_of(seen):
    """The tiles of the weakest side where troops may land, from its middle outwards."""
    defences = [(one["x"] + one["width"] / 2, one["y"] + one["height"] / 2, one["level"]) for one in seen["buildings"] if one["class"] == "Defense"]
    sides = []
    for across in (False, True):
        for back in (False, True):
            tiles = []
            for along in range(8, 42, 2):                               # come from the edge, and stop on the last free tile before the village
                way = [(along, far) if across else (far, along) for far in (range(EDGE - 1, -1, -1) if back else range(EDGE))]
                stop = next((n for n, (x, y) in enumerate(way) if not seen["open"][y][x]), None)
                if stop:
                    tiles.append(way[stop - 1])
            if tiles:
                danger = sum(level for x, y, level in defences for tx, ty in tiles if hypot(x - tx, y - ty) <= REACH) / len(tiles)
                sides.append((danger, len(sides), sorted(tiles, key=lambda tile: abs(tile[0 if across else 1] - EDGE / 2))))
    return min(sides)[2] if sides else [(0, 0)]                         # a village without a free side does not exist, but an example must not break down


def crowd(mine):
    """(number of friends around, x, y) of the troop that has the most."""
    return max(((sum(hypot(one["x"] - two["x"], one["y"] - two["y"]) <= CROWD for two in mine), one["x"], one["y"]) for one in mine), default=(0, 0, 0))


def play(seen):
    memory, cards = seen["memory"], {card["name"]: card for card in seen["cards"]}
    if "line" not in memory:
        memory.update(line=line_of(seen), next=0, spell=0)
    line, mine = memory["line"], [troop for troop in seen["troops"] if troop["mine"]]

    for troop in mine:                                                  # a power first: it cannot wait
        card = cards.get(troop["name"])
        if card and card["power"] and (card["kind"] == "siege" and seen["time"] > 25 or card["kind"] == "hero" and troop["hp"] < troop["max_hp"] / 2):
            return [(card["name"],)]

    troops = sorted((card for card in seen["cards"] if card["kind"] in ("troop", "recall") and card["left"]), key=lambda card: card["left"])      # few of them: big ones, in front
    behind = [card for kind in ("siege", "castle", "hero") for card in seen["cards"] if card["kind"] == kind and card["left"]]
    if waiting := troops[:1] or behind[:1]:
        orders = []
        for _ in range(min(5, waiting[0]["left"])):                     # five at most, then look again
            orders.append((waiting[0]["name"], *line[memory["next"] % len(line)]))
            memory["next"] += 1
        return orders

    spells = [card for card in seen["cards"] if card["kind"] == "spell" and card["left"]]
    if spells and seen["time"] >= memory["spell"]:
        friends, x, y = crowd(mine)
        if friends >= 4:
            memory["spell"] = seen["time"] + 4
            return [(spells[0]["name"], x, y)]
    return []
