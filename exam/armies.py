"""Armies and clan castles: read the known ones, change them a little, compose free ones, fill the castles of both sides.

An army: ``{"name", "town_hall", "units": {"Yeti": 8}, "spells": {"Rage": 4}, "heroes": [{"name", "gear": [two], "pet", "mode"}], "castle": {"units", "spells", "siege"}}``.
The siege machine travels with the castle: an empty castle means no machine. ``mode``, "ground" or "air", only for a hero who can do both.
"""

import copy
import json
from functools import lru_cache
from pathlib import Path

from .plan import CHANGES, LEVELS_AROUND

ALIKE, TRIES = .6, 200                                                  # the most a freely composed army shares with a known one; draws before the least alike is taken


@lru_cache(maxsize=1)
def grammar():
    return json.loads(Path(__file__).with_name("families.json").read_text(encoding="utf-8"))


def pick(rng, weights):
    return rng.choices(list(weights), list(weights.values()))[0]


def problems(army, cards):
    """What the game would refuse in an army; an empty list when all is well."""
    hall, out = army["town_hall"], []
    if hall not in cards.halls:
        return [f"no Town Hall {hall} in the cards"]
    room, castle = cards.halls[hall], army.get("castle") or {}
    parts = [("troop", army["units"], room["camp"]), ("spell", army.get("spells", {}), room["spells"]), ("troop", castle.get("units", {}), room["castle"]["units"]),
             ("spell", castle.get("spells", {}), room["castle"]["spells"])]
    for number, (kind, counts, most) in enumerate(parts):
        unknown = [name for name in counts if (kind, name) not in cards]
        early = [name for name in counts if (kind, name) in cards and number < 2 and cards[kind, name]["hall"] > hall]      # a clan may give what a player cannot train yet
        out += [f"unknown {kind} {name}" for name in unknown] + [f"{name} is not there at Town Hall {hall}" for name in early]
        if not unknown and cards.room(kind, counts) > most:
            out.append(f"{'castle ' * (number > 1)}{kind}s take {cards.room(kind, counts)} places of {most}")
        if number > 1:
            out += [f"no clan can give {name} at Town Hall {hall}" for name in counts if name not in unknown and not cards.level(kind, name, hall, given=True)]
    boosted = [name for name in army["units"] if ("troop", name) in cards and cards["troop", name].get("super")]
    if len(boosted) > room["supers"]:
        out.append(f"{len(boosted)} kinds of super troops, {room['supers']} at most")
    heroes = army.get("heroes", ())
    if len(heroes) > room["heroes"]:
        out.append(f"{len(heroes)} heroes, Town Hall {hall} has room for {room['heroes']}")
    for title, names in (("hero", [hero["name"] for hero in heroes]), ("pet", [hero["pet"] for hero in heroes if hero.get("pet")])):
        out += [f"{name} is there twice" for name in sorted({name for name in names if names.count(name) > 1})]
        out += [f"unknown {title} {name}" if (title, name) not in cards else f"{name} is not there at Town Hall {hall}" for name in names if (title, name) not in cards or cards[title, name]["hall"] > hall]
    for hero in heroes:
        name, gear, own = hero["name"], hero.get("gear", ()), cards.allowed("gear", hall, hero["name"])
        out += [f"unknown equipment {one} ({name} may wear {', '.join(own) or 'nothing yet'})" if ("gear", one) not in cards else f"{name} cannot wear {one} at Town Hall {hall}" for one in gear if one not in own]
        if len(set(gear)) != len(gear) or len(gear) != min(2, len(own)):
            out.append(f"{name} wears {len(gear)} pieces of equipment, it must be {min(2, len(own))} different ones")
        modes = cards["hero", name].get("modes") if ("hero", name) in cards else None
        if hero.get("mode") not in (modes or (None,)):
            out.append(f"{name}: « mode » must be {' or '.join(modes)}" if modes else f"{name} has no « mode »")
    if machine := castle.get("siege"):
        if ("siege", machine) not in cards:
            out.append(f"unknown siege machine {machine}")
        elif not room["castle"]["siege"] or not cards.level("siege", machine, hall, given=True):
            out.append(f"no clan can give {machine} at Town Hall {hall}")
    return out


def mode_of(units, cards):
    """How a hero who can walk or fly goes with these troops: in the air when more than half of the camp flies, healers apart. Left unsaid, an engine makes him walk under a flying army."""
    counted = {name: number for name, number in units.items() if name not in grammar()["healers"]}
    return "air" if 2 * cards.room("troop", {name: number for name, number in counted.items() if cards["troop", name].get("flying")}) > cards.room("troop", counted) else "ground"


def fill(rng, counts, names, room, cards, kind="troop"):
    """Fill what is left of a room with the first of ``names`` that fit, one after the other."""
    left = room - cards.room(kind, counts)
    for name in [*names, *sorted(cards_small(cards, kind, names), key=lambda name: (-cards[kind, name]["space"], name))]:
        number = left // cards[kind, name]["space"]
        if number:
            counts[name] = counts.get(name, 0) + number
            left -= number * cards[kind, name]["space"]
    return counts


def cards_small(cards, kind, names):
    """What fills the last places: archers and barbarians, or the smallest troop of another game."""
    if kind != "troop":
        return []
    small = [name for name in ("Archer", "Barbarian") if (kind, name) in cards] or [min((card["space"], name) for (one, name), card in cards.cards.items() if one == kind)[1]]
    return [name for name in small if name not in names]


# ---- the attacker's army -------------------------------------------------------------------------------------------


def modified(army, cards, rng, many, castle_too):
    """(a copy with one to three small changes of different kinds, what changed). ``castle_too``: the castle is the usual one and may lend its machine."""
    army, hall, told = copy.deepcopy(army), army["town_hall"], []

    def troops():
        """A tenth of the camp goes from one troop to another of the same army, or to one that cleans behind."""
        names = [name for name, number in army["units"].items() if number > 1]
        if not names:
            return None
        old = rng.choice(sorted(names))
        space, others = cards["troop", old]["space"], [name for name in ("Baby Dragon", "Wizard", "Minion", "Archer", *sorted(army["units"])) if name != old and name in cards.allowed("troop", hall)]
        number = max(1, min(army["units"][old] - 1, cards.halls[hall]["camp"] // 10 // space))
        fitting = [name for name in others if cards["troop", name]["space"] <= number * space]
        if not fitting:
            return None
        new = rng.choice(fitting)
        army["units"][old] -= number
        fill(rng, army["units"], [new], min(cards.halls[hall]["camp"], cards.room("troop", army["units"]) + number * space), cards)
        return f"{number} {old} for {new}"

    def spell():
        old = [name for name in sorted(army.get("spells", {}))]
        useless = grammar()["useless_in_the_air"] if mode_of(army["units"], cards) == "air" else ()
        pairs = [(one, two) for one in old for two in cards.allowed("spell", hall) if two != one and two not in useless and cards["spell", one]["space"] == cards["spell", two]["space"]]
        if not pairs:
            return None
        one, two = rng.choice(pairs)
        army["spells"][one] -= 1
        army["spells"][two] = army["spells"].get(two, 0) + 1
        army["spells"] = {name: number for name, number in army["spells"].items() if number}
        return f"one {one} for {two}"

    def gear():
        worn = {gear for hero in army.get("heroes", ()) for gear in hero.get("gear", ())}
        pairs = [(hero, old, new) for hero in army.get("heroes", ()) for old in hero.get("gear", ()) for new in cards.allowed("gear", hall, hero["name"]) if new not in worn]
        if not pairs:
            return None
        hero, old, new = rng.choice(pairs)
        hero["gear"] = [new if gear == old else gear for gear in hero["gear"]]
        return f"{hero['name']}: {old} for {new}"

    def pet():
        taken = {hero.get("pet") for hero in army.get("heroes", ())}
        pairs = [(hero, new) for hero in army.get("heroes", ()) if hero.get("pet") for new in cards.allowed("pet", hall) if new not in taken]
        if not pairs:
            return None
        hero, new = rng.choice(pairs)
        old, hero["pet"] = hero["pet"], new
        return f"{hero['name']}: {old} for {new}"

    def siege():
        old = (army.get("castle") or {}).get("siege")
        others = [name for name in cards.giveable("siege", cards.allowed("siege", hall), hall) if name != old]
        if not old or not others or not castle_too:
            return None
        army["castle"]["siege"] = rng.choice(others)
        return f"{old} for {army['castle']['siege']}"

    ways = [troops, troops, spell, gear, pet, siege]
    rng.shuffle(ways)
    done = set()
    for way in ways:
        if len(told) < many and way not in done and (change := way()):
            told.append(change)
            done.add(way)
    return army, told


def free(hall, cards, rng):
    """An army nobody published: a family that suits the Town Hall, its helpers, its spells, heroes with equipment that goes together."""
    troops, spells, rules = cards.allowed("troop", hall), cards.allowed("spell", hall), grammar()
    families = [one for one in rules["families"] if one["halls"][0] <= hall <= one["halls"][1] and one["main"][0] in troops]
    if not families:                                                    # other cards than the game's (the demonstration): the biggest troop leads, the smallest cleans
        big = sorted(troops, key=lambda name: (-cards["troop", name]["space"], name))
        families = [{"name": f"mostly {name}", "main": [name], "help": big[:3], "open": [], "clean": big[-1:], "spells": spells} for name in big[:3]]
    family = rng.choice(families)
    camp, units = cards.halls[hall]["camp"], {}
    here = lambda names: [name for name in names if name in troops]     # noqa: E731

    def bring(names, share):
        for name in names:
            if number := round(share * camp / len(names) / cards["troop", name]["space"]):
                units[name] = units.get(name, 0) + number
    main = here(family["main"])
    bring(main, rng.uniform(.55, .7))
    helpers = [name for name in here(family["help"]) if name not in main]
    bring(rng.sample(helpers, min(len(helpers), rng.choice((1, 2)))), rng.uniform(.14, .22))
    if opening := here(family["open"]):
        units[opening[0]] = rng.randint(3, 6) if camp >= 150 else 2
    while cards.room("troop", units) > camp:
        most = max(units, key=lambda name: (units[name] * cards["troop", name]["space"], name))
        units[most] -= 1
    if cleaners := here(family["clean"]):                               # a tenth of the camp at most cleans behind; what is left makes the main force stronger
        fill(rng, units, rng.sample(cleaners, 1), min(camp, cards.room("troop", units) + camp // 10), cards)
    fill(rng, units, main[:1], camp, cards)
    boosted = [name for name in units if cards["troop", name].get("super")]
    if len(boosted) > cards.halls[hall]["supers"]:
        return free(hall, cards, rng)
    known = [name for name in family["spells"] if name in spells]
    bag, left = {}, cards.halls[hall]["spells"]
    while left and known:
        fitting = {name: 1 / (place + 1) for place, name in enumerate(known) if cards["spell", name]["space"] <= left}
        if not fitting:
            break
        name = pick(rng, fitting)
        bag[name] = bag.get(name, 0) + 1
        left -= cards["spell", name]["space"]
    heroes, pets = [], cards.allowed("pet", hall)
    rng.shuffle(pets)
    for name in rng.sample(names := cards.allowed("hero", hall), min(cards.halls[hall]["heroes"], len(names))):
        own = cards.allowed("gear", hall, name)
        usual = [gear for gear in rules["gear"].get(name, ()) if gear in own] or own
        gear = rng.sample(usual[:4], 2) if len(usual) > 1 and rng.random() < .85 else rng.sample(own, min(2, len(own)))      # a small share of surprises stays
        heroes.append({"name": name, "gear": sorted(gear), "pet": pets.pop() if pets else None, **({"mode": mode_of(units, cards)} if cards["hero", name].get("modes") else {})})
    castle = {"units": {}, "spells": {}, "siege": None}
    room = cards.halls[hall]["castle"]
    fill(rng, castle["units"], [name for name in cards.giveable("troop", [*main, *helpers], hall) if cards["troop", name]["space"] <= room["units"]][:2], room["units"], cards)
    small = [name for name in cards.giveable("spell", known, hall) if cards["spell", name]["space"] <= room["spells"]]
    if small:
        fill(rng, castle["spells"], rng.sample(small, len(small)), room["spells"], cards, "spell")
    machines = cards.giveable("siege", cards.allowed("siege", hall), hall)
    if room["siege"] and machines:
        castle["siege"] = rng.choice(machines)
    return {"name": family["name"], "town_hall": hall, "units": {name: number for name, number in units.items() if number}, "spells": bag, "heroes": sorted(heroes, key=lambda hero: hero["name"]), "castle": castle}


def common(units, other, cards):
    """The share of the camp two armies have in common, troop by troop, whatever the size of each camp: 1 for the same army."""
    places = [{name: number * cards["troop", name]["space"] for name, number in one.items()} for one in (units, other)]
    whole = [sum(one.values()) or 1 for one in places]
    return sum(min(place / whole[0], places[1].get(name, 0) / whole[1]) for name, place in places[0].items())


def unfamiliar(hall, cards, rng, known):
    """A free army the game accepts, and that no army of ``known`` resembles: it shares at most ``ALIKE`` of its camp with each. When the cards leave no such army, the least alike of the tries."""
    best = None
    for _ in range(TRIES):
        army = free(hall, cards, rng)
        if problems(army, cards):
            continue
        near = max((common(army["units"], other["units"], cards) for other in known), default=0)
        if best is None or near < best[0]:
            best = near, army
        if near <= ALIKE:
            break
    if best is None:
        raise SystemExit(f"Town Hall {hall}: no free army that this copy of the game accepts")
    return best[1]


# ---- castles -----------------------------------------------------------------------------------------------------------


def halved(castle, cards, room):
    """The same castle, half given. One big gift cannot be cut: archers then take half of the room."""
    castle = copy.deepcopy(castle)
    whole = cards.room("troop", castle["units"])
    castle["units"] = {name: number // 2 for name, number in castle["units"].items() if number > 1}
    castle["spells"] = {name: number // 2 for name, number in castle.get("spells", {}).items() if number > 1}
    if whole and cards.room("troop", castle["units"]) < .2 * whole:
        small = min((card for (kind, _), card in cards.cards.items() if kind == "troop"), key=lambda card: (card["space"], card["name"] != "Archer", card["name"]))
        castle["units"] = {small["name"]: max(1, min(whole, room) // 2 // small["space"])}
    return castle


def own_castle(kind, army, others, cards, rng):
    """(the attacker's castle, siege machine included, its kind). ``others``: the castles of the other known armies of this Town Hall; when none differs,
    « other » becomes « changed », and says so."""
    usual, room = copy.deepcopy(army.get("castle") or {"units": {}, "spells": {}, "siege": None}), cards.halls[army["town_hall"]]["castle"]
    if kind == "empty":
        return {"units": {}, "spells": {}, "siege": None}, kind
    if kind == "half":
        return halved(usual, cards, room["units"]), kind
    if kind == "other":
        if some := [one for one in others if one != usual]:
            return copy.deepcopy(rng.choice(some)), kind
        kind = "changed"
    if kind == "changed" and usual["units"]:
        old = min(usual["units"], key=lambda name: (cards["troop", name]["space"], name))
        space = cards["troop", old]["space"]
        usual["units"][old] -= 1
        new = [name for name in cards.giveable("troop", cards.allowed("troop", army["town_hall"]), army["town_hall"]) if name != old and cards["troop", name]["space"] <= space]
        fill(rng, usual["units"], [rng.choice(new)] if new else [old], cards.room("troop", usual["units"]) + space, cards)
        usual["units"] = {name: number for name, number in usual["units"].items() if number}
    return usual, kind


def own_level(kind, name, hall, cards):
    """The best this Town Hall trains. What it cannot train yet comes from the clan, as high as its castle may receive."""
    top, given = cards.level(kind, name, hall), cards.level(kind, name, hall, given=True)
    return min(top, given) if top else given


def enemy_level(name, hall, cards, rng, castle=None):
    """Six times out of ten the best the village's Town Hall trains, otherwise one or two levels around, never above what its castle may receive.
    ``castle``: the Town Hall its castle comes with, when the village is late."""
    given, low = cards.level("troop", name, castle or hall, given=True), cards["troop", name].get("low")
    return max(min(low + 1, given) if low else 1, min(cards.level("troop", name, hall) + pick(rng, LEVELS_AROUND), given))      # engines play a super troop given at its first level one higher


def enemy_castle(kind, hall, cards, rng, castle=None):
    """The troops hidden in the village's castle: the player must never read this. Every sort but « empty » and « half » fills it to the last place.
    ``castle``: the Town Hall its castle comes with, when the village is late."""
    castle = castle or hall
    room, rules = cards.halls[castle]["castle"]["units"], grammar()
    may = [name for name in cards.giveable("troop", cards.allowed("troop", hall), castle) if name not in rules["never_defending"] and cards["troop", name]["space"] <= room]
    if kind == "empty" or not room or not may:
        return {}
    known = [one["units"] for one in rules["defending"] if one["halls"][0] <= hall <= one["halls"][1] and all(name in may for name in one["units"])] or [{name: 1} for name in may]
    counts = {}
    if kind == "random":
        for name in rng.sample(may, min(len(may), rng.randint(2, 3))):
            counts[name] = rng.randint(1, max(1, room // 2 // cards["troop", name]["space"]))
            if cards.room("troop", counts) > room:
                del counts[name]
        return fill(rng, counts, [rng.choice(may)], room, cards)
    shares = dict(rng.choice(known))
    if kind == "variation":
        shares = {name: share * .75 for name, share in shares.items()}
        shares[rng.choice([name for name in may if name not in shares] or may)] = .25
    most = room // 2 if kind == "half" else room
    for name, share in shares.items():
        if number := int(share * most / cards["troop", name]["space"]):
            counts[name] = number
    return fill(rng, counts, [min(shares, key=lambda name: cards["troop", name]["space"])], most, cards)


def how_many_changes(rng):
    return pick(rng, CHANGES)
