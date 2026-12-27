"""Read village layouts, and tell which ones are near copies of each other.

A layout is a JSON file: the form of clash-battle-engine (``village.layout.objects``), or simply
``{"town_hall": 12, "objects": [{"data": 1000001, "x": 22, "y": 22}, ...]}``. ``data`` is the game's number of the object, ``x`` and ``y`` its tile. The Town Hall may also be in the file's name (``th12-....json``).
A Home Village drawn in the village editor of clash-battle-engine (« Export JSON ») is read too: it names its buildings, and the card file knows their numbers.
"""

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

WALL, FIRST_TRAP = 1_000_010, 12_000_000
ALIKE = 74                                                              # percent: from there on, two villages are the same one with small changes


class Layout:
    def __init__(self, name, town_hall, objects):
        self.name, self.town_hall, self.places = name, town_hall, [defaultdict(set), defaultdict(set), defaultdict(set)]      # buildings, traps, walls: {kind: tiles}
        for kind, x, y in objects:
            self.places[2 if kind == WALL else int(kind >= FIRST_TRAP)][kind].add((x, y))
        self.sizes = [sum(map(len, part.values())) for part in self.places]
        if not self.sizes[0]:
            raise ValueError(f"{name}: no building in it")


def seal(path):
    """The digest of a village file. Line ends do not count: the same file has others under Windows and under Linux."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _drawn(data, names, path):
    """An export of the village editor: names instead of numbers, and tiles counted from the edge of the buildable ground, three tiles in."""
    items = [one for board in data["boards"] if board.get("id") == "home" for one in board["items"]]
    if not names:
        raise ValueError("a village of the editor needs the card file, made by make_exam.py cards")
    hall = next((one["level"] for one in items if one["key"] == "Town Hall"), None)
    if not hall:
        raise ValueError("no Town Hall in it")
    return Layout(Path(path).stem, hall, [(names[one["key"]], one["x"] + 3, one["y"] + 3) for one in items if one["key"] in names])


def read(path, names=None):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("a list, not a village")
    if isinstance(data.get("boards"), list):
        return _drawn(data, names, path)
    village = data.get("village") or data
    objects = (village.get("layout") or village).get("objects")
    hall = village.get("town_hall_level") or village.get("town_hall")
    if hall is None and (found := re.search(r"th(\d{1,2})", Path(path).stem.lower())):
        hall = int(found[1])
    if not objects or not hall:
        raise ValueError("no list of objects, or no Town Hall level")
    kind = lambda one: int(one["data"]["global_id"] if isinstance(one["data"], dict) else one["data"])      # noqa: E731
    return Layout(Path(path).stem, int(hall), [(kind(one), int(one["x"]), int(one["y"])) for one in objects if one.get("x") is not None and kind(one) // 1_000_000 in (1, 12)])


def read_all(folder, names=None):
    """{name: layout} of the JSON files of a folder that are villages; the others are named, never guessed."""
    out, left = {}, []
    for path in sorted(Path(folder).rglob("*.json")):
        try:
            out[path.stem] = read(path, names)
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            left.append(f"{path.name} ({error})")
    return out, left


STEPS = {reach: [(dx, dy) for dx in range(-reach, reach + 1) for dy in range(-reach, reach + 1) if 0 < abs(dx) + abs(dy) <= reach] for reach in (1, 2)}
GRID = 50
USUAL = 3                                                               # tiles of a building whose size nobody told


def _size(kind, sizes):
    return sizes.get(kind, 1 if kind == WALL or kind >= FIRST_TRAP else USUAL)


def _turned(part, side, sizes):
    """The same objects after ``side`` (0 to 7): quarter turns, then a mirror. The size matters: a tile is the corner of its object."""
    out = {}
    for kind, tiles in part.items():
        size = _size(kind, sizes)
        for _ in range(side % 4):
            tiles = {(GRID - y - size, x) for x, y in tiles}
        out[kind] = {(GRID - x - size, y) for x, y in tiles} if side >= 4 else set(tiles)
    return out


def _moved(part, dx, dy):
    return {kind: {(x + dx, y + dy) for x, y in tiles} for kind, tiles in part.items()}


def _shared(one, two):
    """Same object at the same tile: 1. Same object one tile away, then at most two: a quarter each."""
    total = 0.0
    for kind, here in one.items():
        there = two.get(kind)
        if not there:
            continue
        same = here & there
        total += len(same)
        for reach in (1, 2):
            free = there - same
            for x, y in sorted(here - same):
                near = next(((x + dx, y + dy) for dx, dy in STEPS[reach] if (x + dx, y + dy) in free), None)
                if near:
                    free.discard(near)
                    total += .25
    return total


def likeness(one, two, sizes=None):
    """From 0 to 100, for the turn, mirror and shift that bring the two villages closest. Buildings count for most of it, then traps, then walls."""
    sizes, best = sizes or {}, 0.0
    dice = lambda part, a, b: 2 * _shared(a, b) / (one.sizes[part] + two.sizes[part]) if one.sizes[part] + two.sizes[part] else None      # noqa: E731
    for side in range(8):
        turned = _turned(one.places[0], side, sizes)
        votes = Counter((x - a, y - b) for kind, tiles in turned.items() for x, y in two.places[0].get(kind, ()) for a, b in tiles)
        for (dx, dy), number in votes.most_common(2):
            if number * 4 < min(one.sizes[0], two.sizes[0]):
                break
            buildings = dice(0, _moved(turned, dx, dy), two.places[0])
            traps, walls = (dice(part, _moved(_turned(one.places[part], side, sizes), dx, dy), two.places[part]) for part in (1, 2))
            best = max(best, 100 * (buildings if traps is None else .8 * buildings + .2 * traps) * (1 if walls is None else .8 + .2 * walls))
    return best


def _marks(layout, sizes):
    """{building that stands alone of its kind: where the others stand around it, whatever way the village is turned}. Near copies share many marks around
    at least one of them, even when some buildings moved."""
    middles = {kind: [(2 * x + _size(kind, sizes), 2 * y + _size(kind, sizes)) for x, y in tiles] for kind, tiles in layout.places[0].items()}
    return {anchor: {(kind, *sorted((abs(x - spots[0][0]), abs(y - spots[0][1])))) for kind, some in middles.items() for x, y in some} for anchor, spots in middles.items() if len(spots) == 1}


def _may_be_kin(one, two):
    return any(len(one[anchor] & two[anchor]) * 5 >= min(len(one[anchor]), len(two[anchor])) for anchor in one.keys() & two.keys())


def groups(layouts, sizes=None, alike=ALIKE):
    """{name: name of its group}: near copies of the same or the next Town Hall, and the near copies of these. ``sizes``: {kind: tiles of its side}."""
    head, sizes = {name: name for name in layouts}, sizes or {}

    def top(name):
        while head[name] != name:
            head[name] = head[head[name]]
            name = head[name]
        return name
    names = sorted(layouts, key=lambda name: (layouts[name].town_hall, name))
    marks = {name: _marks(layouts[name], sizes) for name in names}
    for number, one in enumerate(names):
        for two in names[number + 1:]:
            if layouts[two].town_hall - layouts[one].town_hall > 1:
                break
            if _may_be_kin(marks[one], marks[two]) and top(one) != top(two) and likeness(layouts[one], layouts[two], sizes) >= alike:
                head[max(top(one), top(two))] = min(top(one), top(two))
    return {name: top(name) for name in names}
