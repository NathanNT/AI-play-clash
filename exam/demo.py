"""An invented game for the demonstration and the tests: made-up villages, cards, armies and players. No number here comes from a real game."""

import json
import random

UNITS = (("Rock Walker", 5, 1, False), ("Slinger", 1, 1, False), ("Kite", 4, 4, True), ("Ram", 8, 6, False), ("Cloud Whale", 20, 9, True), ("Mender", 14, 8, True), ("Bramble", 12, 11, False), ("Boulder Twin", 30, 13, False))
SPELLS = (("Mend", 2, 5), ("Fury", 2, 6), ("Fog", 1, 7), ("Spark", 1, 5), ("Roots", 2, 11))
HEROES = (("Captain", 4), ("Huntress", 8), ("Sage", 11), ("Smith", 13))


def levels(hall):
    """One level more at each Town Hall; a castle receives one more than its own trains."""
    return {"top": {str(one): one - hall + 1 for one in range(hall, 20)}, "given": {str(one): one - hall + 2 for one in range(hall - 1, 20)}}


def cards():
    out = [{"kind": "troop", "name": name, "id": 4_000_000 + n, "space": space, "hall": hall, "flying": flying, **levels(hall)} for n, (name, space, hall, flying) in enumerate(UNITS)]
    out += [{"kind": "spell", "name": name, "id": 26_000_000 + n, "space": space, "hall": hall, **levels(hall)} for n, (name, space, hall) in enumerate(SPELLS)]
    out += [{"kind": "siege", "name": name, "id": 4_900_000 + n, "space": 1, "hall": hall, **levels(hall)} for n, (name, hall) in enumerate((("Wagon", 12), ("Tower on Wheels", 13)))]
    out += [{"kind": "hero", "name": name, "id": None, "hall": hall, **({"modes": ["ground", "air"]} if name == "Sage" else {})} for name, hall in HEROES]
    out += [{"kind": "gear", "name": f"{hero}'s {thing}", "id": None, "hall": hall if thing in ("Horn", "Ring") else max(8, hall), "hero": hero} for hero, hall in HEROES for thing in ("Horn", "Ring", "Boots", "Banner")]
    out += [{"kind": "pet", "name": name, "id": None, "hall": 14} for name in ("Otter", "Heron", "Badger", "Lynx", "Mole")]
    halls = {hall: {"camp": 20 * hall, "spells": min(11, max(0, hall - 4)), "heroes": min(4, 1 + max(0, hall - 7) // 2), "supers": 2, "castle": {"level": hall - 3, "units": 10 + 2 * hall, "spells": int(hall >= 8) + int(hall >= 12), "siege": int(hall >= 12)}} for hall in range(4, 20)}
    return {"about": "invented", "halls": halls, "cards": out}


def village(hall, rng):
    """Buildings on a grid, a few walls, a few traps."""
    tiles = [(x, y) for x in range(4, 44, 4) for y in range(4, 44, 4)]
    rng.shuffle(tiles)
    kinds = [1_000_001, 1_000_014, 1_000_071] + [1_000_002 + n % 8 for n in range(10 + 3 * hall)]
    objects = [{"data": kind, "x": x + rng.randint(0, 1), "y": y + rng.randint(0, 1)} for kind, (x, y) in zip(kinds, tiles)]
    objects += [{"data": 1_000_010, "x": x, "y": 25} for x in range(5, 5 + 2 * hall)]
    return objects + [{"data": 12_000_000 + n % 4, "x": rng.randint(2, 45), "y": rng.randint(2, 45)} for n in range(hall)]


def near_copy(objects):
    """The same village turned by a quarter, a few buildings moved by a tile: what a player does to call it their own."""
    out = []
    for n, one in enumerate(objects):
        size = 1 if one["data"] == 1_000_010 or one["data"] >= 12_000_000 else 3
        out.append({"data": one["data"], "x": 50 - one["y"] - size + (n % 9 == 5), "y": one["x"]})
    return out


def world(folder):
    """(folder of villages, armies, cards): twelve villages at each Town Hall, one of them a near copy of another."""
    from . import armies as A
    from .cards import Cards
    deck, places = cards(), folder / "villages"
    places.mkdir()
    for hall in range(4, 20):
        plans = [village(hall, random.Random(f"demo:{hall}:{n}")) for n in range(11)]
        plans.append(near_copy(plans[0]))
        for n, objects in enumerate(plans):
            (places / f"th{hall}-{n:03d}.json").write_text(json.dumps({"town_hall": hall, "objects": objects}), encoding="utf-8")
    known = [dict(A.free(hall, Cards(deck), random.Random(f"army:{hall}:{n}")), name=f"army {n + 1}") for hall in range(4, 20) for n in range(3)]
    return places, known, deck


def play(exam, strength, name):
    """Results of an invented player: some villages are harder than others, for everybody."""
    for row in exam["attacks"]:
        hard, luck = random.Random(f"village:{row['village']['group']}").gauss(0, .18), random.Random(f"{name}:{row['number']}").random()
        won = luck < strength - hard - .25 * (row["part"] == "above") - .3 * row["part"].startswith("legend")
        yield {"number": row["number"], "stars": 3 if won else 2, "destruction": 100 if won else 80}
