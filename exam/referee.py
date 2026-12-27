"""One attack, by the rules: what the player sees, what its orders cost, and what the battle gives.

The player is one function. ``play(seen)`` receives what a person sees on the screen and returns its orders, or nothing to wait. docs/player.md describes both.
The battle runs in an engine this file knows nothing about: ``ready`` is an attack it prepared, ``session`` the battle itself (exam/engine.py, exam/pretend.py).
"""

import random
import time
import traceback
from collections import Counter
from itertools import islice
from math import floor
from pathlib import Path

from .hand import Hand

TICK = .016                                                             # seconds
SIZE = 50                                                               # tiles on a side of the map
LOOK = 20                                                               # ticks between two looks: a third of a second, 563 looks in a whole battle
TAP, SWITCH = 10, 15                                                    # ticks from one placement to the next: with the same card (0.16 s), with another card or for a power (0.24 s)
MOST = 100                                                              # orders read in one answer: sixteen seconds of a finger
ANYWHERE = ("spell",)                                                   # cards that may land on a building
RECALL = "Recall"                                                       # the spell that takes troops back: they return as a card, so the attack may go on without any other


class EngineFailure(Exception):
    """The engine failed, not the player: the attack is played again."""


def open_tiles(blocks):
    """The map, row by row: True where a troop may land. Nothing lands on a building one sees, nor on the tile around it. ``blocks``: (x, y, width, height)."""
    free = [[True] * SIZE for _ in range(SIZE)]
    for x, y, width, height in blocks:
        for row in free[max(0, y - 1):y + height + 1]:
            for tile in range(max(0, x - 1), min(SIZE, x + width + 1)):
                row[tile] = False
    return tuple(map(tuple, free))


def orders_of(answer):
    """([(card, x, y) or (card,)], was there more): what the player answered, in one form. One order may come without its list. Anything else is a mistake, told at once."""
    if answer is None:
        return [], False
    if isinstance(answer, str) or isinstance(answer, tuple) and answer and isinstance(answer[0], str):
        answer = [answer]
    if isinstance(answer, dict) or not hasattr(answer, "__iter__"):
        raise ValueError(f"play returns a list of orders, and this is not one: {answer!r:.80}")
    out = []
    for order in islice(answer, MOST + 1):
        try:
            name, *tile = (order,) if isinstance(order, str) else order
            if not isinstance(name, str) or len(tile) not in (0, 2):
                raise TypeError
            out.append((name, *(floor(value) for value in tile)))
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"an order is (card, x, y), or (card,) to use its power, and this is not one: {order!r:.80}") from None
    return out[:MOST], len(out) > MOST


def plain(text, most):
    """A text of the player, on one line, that any screen and any file can hold."""
    return " ".join(str(text).encode("utf-8", "backslashreplace").decode().split())[:most]


def told_by(error, play):
    """The error of a player, with the line of its own file where it happened."""
    file = Path(getattr(getattr(play, "__code__", None), "co_filename", "") or ".")
    lines = [frame for frame in traceback.extract_tb(error.__traceback__) if Path(frame.filename).parent == file.parent and file.name]
    return plain(f"{type(error).__name__}: {error}", 300) + (f" ({Path(lines[-1].filename).name}, line {lines[-1].lineno})" if lines else "")


class Fight:
    def __init__(self, ready, session, attack):
        self.ready, self.session = ready, session
        self.hand, self.end = Hand(attack), ready.document["end_tick"]
        self.seed = random.Random(f"player:{attack['hidden']['hand_seed']}").randrange(2**31)
        self.cards = {card["name"]: dict(card) for card in ready.cards}
        self.buildings = {row["id"]: {**row, "hp": None, "max_hp": None} for row in ready.board}
        self.shown = {row["id"]: number for number, row in enumerate((row for row in ready.board if not row["hidden"]), 1)}      # a number of ours: a gap in the engine's would betray what hides
        self.troops, self.spells, self.groups, self.numbers = [], [], {}, {}
        self.unused, self.here, self.met = set(), set(), set()          # heroes and machines whose power is still there; those on the field; those ever seen on it
        self.tick, self.stars, self.destruction, self.over = 0, 0, 0, False
        self.held, self.last = None, -SWITCH                            # the card under the finger, and the tick of the last gesture
        self.placed, self.refused, self.told, self.thinking, self.looks = 0, Counter(), [], 0.0, 0
        self.recalls = RECALL in self.cards

    # ---- the engine --------------------------------------------------------------------------------------------------
    def advance(self, tick, commands=(), look=True):
        """Go to this tick. ``look`` reads the whole field; the hand does not need it between two placements."""
        try:
            native = self.session.live_step(min(tick, self.end), commands, buildings=look, actors=look, actor_visuals=look, spells=True, recalls=True)
        except Exception as error:                                      # noqa: BLE001 - whatever stopped it, the battle is lost and nothing can be said of the player
            raise EngineFailure(f"{type(error).__name__}: {error}") from error
        self.tick, self.stars, self.destruction = native["finalTick"], native["stars"], native["destruction"]
        self.over = bool(native["contextFinished"]) or self.tick >= self.end
        for row in native["frame"]["buildings"] if "frame" in native else ():
            building = self.buildings.get(row["id"])
            if building is None or row["hp"] is None:
                continue
            if building["max_hp"] is None:
                building["max_hp"] = row["maxHp"]
            elif row["hp"] != building["hp"]:
                self.shown.setdefault(row["id"], len(self.shown) + 1)   # a hidden defence shows itself once it is hit
            building["hp"] = row["hp"]
        if "actorFrame" in native:
            sides = {row[0]: row for row in native["actorVisualFrame"][1]}
            self.troops = [{"id": self.numbers.setdefault(who, len(self.numbers) + 1), "name": self.ready.name_of(kind), "mine": sides[who][1] == 0, "x": x / 512, "y": y / 512, "hp": max(0, hp) / 100, "max_hp": max(0, most) / 100, "flying": bool(sides[who][6] & 1)}
                           for who, kind, x, y, hp, most in native["actorFrame"][1]]
            self.here = {troop["name"] for troop in self.troops if troop["mine"]}
            self.met |= self.here
        if native.get("spellFrames"):
            self.spells = [{"name": self.ready.name_of(kind), "x": x / 512, "y": y / 512, "radius": radius / 512} for _, kind, x, y, radius, _ in native["spellFrames"][-1][1]]
        if "recalledGroups" in native:
            self.groups = {f"Recalled troops {index}": group for index, group in enumerate(native["recalledGroups"], 1) if group["ready"]}
        return (native.get("commandApplied") or [None])[0]

    def open(self, x, y):
        """May a troop, a hero or a machine land there? The zone is the one of the beginning: a building that falls does not open it."""
        return 0 <= x < SIZE and 0 <= y < SIZE and self.ready.open[y][x]

    # ---- the player --------------------------------------------------------------------------------------------------
    def seen(self, memory):
        """What a person sees. No trap, no hidden defence before it is hit, nothing of what the enemy castle holds, and no name that would tell which village it is."""
        told, self.told = self.told, []
        cards = [*({**card, "power": self.power(name)} for name, card in self.cards.items()), *({"name": name, "kind": "recall", "level": 1, "left": 1, "power": False} for name in self.groups)]
        return {"time": round(self.tick * TICK, 2), "time_left": round((self.end - self.tick) * TICK, 2), "stars": self.stars, "destruction": self.destruction,
                "town_hall": self.ready.town_hall, "my_town_hall": self.ready.my_town_hall, "legend": self.ready.legend,
                "buildings": [{**{key: value for key, value in self.buildings[one].items() if key != "hidden"}, "id": number} for one, number in self.shown.items()],
                "open": self.ready.open, "cards": cards, "troops": [dict(troop) for troop in self.troops],
                "spells": [dict(spell) for spell in self.spells], "refused": told, "seed": self.seed, "memory": memory}

    def power(self, name):
        """Can this card be touched again? A hero or a machine that left the field cannot. One just placed was not met yet."""
        return name in self.unused and (name in self.here or name not in self.met)

    def refuse(self, order, why):
        self.refused[plain(f"{why}: {order[0]}", 80)] += 1
        self.told.append({"order": list(order), "why": why})

    def obey(self, order):
        """One gesture, with the time a finger needs. A refused order is told at the next look. It takes no time, unless the game itself refuses it: the finger has moved."""
        name, *tile = order
        group = self.groups.get(name)
        card = {"kind": "recall", "left": 1} if group else self.cards.get(name)
        if card is None:
            return self.refuse(order, "no such card")
        if not tile:
            if not self.power(name):
                return self.refuse(order, "no power to use now")
            self.wait(SWITCH)
            if not self.over:
                if self.advance(self.tick + 1, [self.ready.power(card, self.tick)], look=False) is False:
                    return self.refuse(order, "the game refused it")
                self.unused.discard(name)
                self.held = ""                                          # the finger was on the bar: whatever comes next must be taken again
            return None
        x, y = tile
        if card["left"] <= 0:
            return self.refuse(order, "none left")
        allowed = (lambda x, y: 0 <= x < SIZE and 0 <= y < SIZE) if card["kind"] in ANYWHERE else self.open
        if not allowed(x, y):
            return self.refuse(order, "it cannot land there")
        self.wait(TAP if name == self.held or self.held is None else SWITCH)
        self.held = name
        if self.over:
            return None
        x, y = self.hand.lands(x, y, allowed)
        command = self.ready.redeploy(group, self.tick, x, y) if group else self.ready.place(card, self.tick, x, y)
        hero = card["kind"] == "hero"
        if self.advance(self.tick + 1, [command], look=hero) is False and not (hero and name in self.here):
            return self.refuse(order, "the game refused it")            # the engine looks for a hero on the very tile: a quick one has already left it, so the field decides
        self.placed += 1
        if group:
            self.groups.pop(name, None)
        else:
            card["left"] -= 1
            if card["kind"] in ("hero", "siege"):
                self.unused.add(name)
        return None

    def wait(self, ticks):
        """The finger is one: it starts a gesture only when the one before is over."""
        if self.last + ticks > self.tick:
            self.advance(self.last + ticks, look=False)
        self.last = self.tick

    def busy(self):
        return self.recalls or any(card["left"] > 0 or self.power(name) for name, card in self.cards.items())

    def run(self, play, tell=lambda what: None):
        """The whole attack. A player that breaks down stops playing; its attack goes on to its end, and counts. ``tell`` says who has the hand: "player" or "referee"."""
        memory, error = {}, None
        random.seed(self.seed)                                          # a player that draws at random does the same thing again on the same attack
        self.advance(0)                                                 # the state of every building before anything moves
        self.advance(self.hand.late)
        while not self.over and self.busy() and error is None:
            looked = self.tick
            seen = self.seen(memory)
            tell("player")
            start, more = time.perf_counter(), False
            try:
                orders, more = orders_of(play(seen))
            except KeyboardInterrupt:
                raise
            except BaseException as broken:                             # noqa: BLE001 - whatever it is, it comes from the player
                orders, error = [], told_by(broken, play)
            self.thinking += time.perf_counter() - start
            self.looks += 1
            tell("referee")
            for order in orders:
                if not self.over:
                    self.obey(order)
            if more:
                self.refuse(("the rest",), f"more than {MOST} orders in one answer")
            if not self.over:
                self.advance(max(self.tick, looked + LOOK))
        while not self.over:                                            # nothing left to decide: the battle plays on, by pieces so that nobody believes it hangs
            self.advance(self.tick + 1250)
            tell("referee")
        out = {"stars": self.stars, "destruction": self.destruction, "seconds": round(self.tick * TICK, 1), "placed": self.placed, "refused": self.refused.total(),
               "left": sum(max(0, card["left"]) for card in self.cards.values()), "thinking": round(1000 * self.thinking / max(1, self.looks), 1)}
        if self.refused:
            out["refusals"] = dict(self.refused.most_common(3))
        return {**out, "error": error} if error else out
