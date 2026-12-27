"""An invented battle engine: to try your player and this program without the game. Nothing here is true, and a score made with it says nothing.

``Battle`` answers like the engine of clash-battle-engine: same calls, same fields. The rules inside are made up in a few lines: troops walk straight to the
nearest building and hit it, half of the buildings shoot back, traps wait, and the castle lets its troops out when somebody comes close.
"""

import json
from contextlib import contextmanager
from math import hypot
from pathlib import Path
from random import Random

from . import demo
from .referee import SIZE, open_tiles

STEP, UNIT = 20, 512                                                    # ticks between two moves of the invented world; engine units in a tile
PLACE, CAST, POWER, OPEN, CASTLE, AGAIN = "place", "cast", "power", "open", "castle", "again"
WALL, TOWN_HALL, CASTLE_BUILDING, CROSSBOW, HIDDEN, TRAPS = 1_000_010, 1_000_001, 1_000_014, 1_000_008, 1_000_009, 12_000_000
HEROES, CASTLE_CARD, RECALL = 28_000_000, 16_000_000, 26_000_053
SPACES = {4_000_000 + n: space for n, (_, space, _, _) in enumerate(demo.UNITS)}
FLYING = {4_000_000 + n for n, (_, _, _, flying) in enumerate(demo.UNITS) if flying}


def side_of(data):
    return {TOWN_HALL: 4, WALL: 1, HIDDEN: 2}.get(data, 1 if data >= TRAPS else 3)


class Battle:
    """One battle. ``live_step`` goes to a tick, with commands or without, and tells what is asked: the call the referee uses."""

    def __init__(self, document):
        self.document, self.end = document, document["end_tick"]
        self.reset()

    def reset(self):
        level, self.luck = self.document["level"], Random(self.document["timestamp"])
        self.buildings = [{"id": row["id"], "data": row["data"], "lvl": row["lvl"], "x": row["x"] + side_of(row["data"]) / 2, "y": row["y"] + side_of(row["data"]) / 2,
                           "hp": (900 if row["data"] == WALL else 350) * (1 + .1 * row["lvl"]), "shoots": 75 * (1 + .1 * row["lvl"]) if row["data"] % 2 == 0 and row["data"] != WALL else 0}
                          for row in level["buildings"]]
        for row in self.buildings:
            row["most"] = row["hp"]
        self.traps = [{"x": row["x"] + .5, "y": row["y"] + .5, "hits": 60 * (1 + .1 * row["lvl"])} for row in level["traps"]]
        self.waiting = [(row["id"], row["lvl"]) for row in self.document["defender"].get("alliance_units", ()) for _ in range(row["cnt"])]
        self.left = {}
        for group in ("units", "sieges", "spells"):
            for row in self.document["attacker"].get(group, ()):
                self.left[row["id"]] = self.left.get(row["id"], 0) + row["cnt"]
        self.left.update({hero: 1 for hero in self.document["attacker"].get("home_village_hero_line_up", ())})
        self.levels = {row["id"]: row["cnt"] for group in ("unit_upgrades", "sieges_upgrades", "hero_upgrade", "spell_upgrades") for row in self.document["attacker"].get(group, ())}
        self.carried = [(row["id"], row["lvl"]) for row in self.document["attacker"].get("alliance_units", ()) for _ in range(row["cnt"])]
        self.actors, self.zones, self.taken, self.powered, self.count, self.tick, self.over = [], [], [], set(), 0, 0, False
        return self.live_step(0)

    # ---- the invented rules --------------------------------------------------------------------------------------------
    def enter(self, data, level, x, y, team, hp=None):
        self.count += 1
        size = SPACES.get(data, 25 if data >= HEROES else 20 if data in {row["id"] for row in self.document["attacker"].get("sieges", ())} else 5)
        most = 42 * size * (1 + .1 * level) * (1 if team == 0 else .5)
        self.actors.append({"id": self.count, "data": data, "lvl": level, "team": team, "x": x, "y": y, "hp": hp or most, "most": most, "hits": 5 * size * (1 + .1 * level) * (1 if team == 0 else .5), "mad": 0, "to": None})
        return self.actors[-1]

    def order(self, command):
        what, body = command["ct"], command["c"]
        data, x, y = body["d"], body.get("x", 0) / UNIT, body.get("y", 0) / UNIT
        level = self.levels.get(data, 0)
        if what == AGAIN:
            group = next((group for group in self.taken if group["ready"] and group["index"] == body["i"]), None)
            if group is None:
                return False
            self.taken.remove(group)
            for data, level, hp in group["who"]:
                self.enter(data, level, x, y, 0, hp)
            return True
        if what in (POWER, OPEN):
            who = next((actor for actor in self.actors if actor["data"] == data and actor["team"] == 0), None)
            if who is None or data in self.powered:
                return False
            self.powered.add(data)
            if what == POWER:
                who.update(hp=who["most"], mad=self.tick + 300)
            else:
                self.let_out(who)
            return True
        if what == CASTLE:
            carried, self.carried = self.carried, []
            for data, level in carried:
                self.enter(data, level, x, y, 0)
            return bool(carried)
        if self.left.get(data, 0) <= 0 or not (0 <= x < SIZE and 0 <= y < SIZE):
            return False
        self.left[data] -= 1
        if what == CAST:
            self.zones.append({"id": len(self.zones) + 1, "data": data, "x": x, "y": y, "until": self.tick + 400})
            if data == RECALL:
                near = [actor for actor in self.actors if actor["team"] == 0 and hypot(actor["x"] - x, actor["y"] - y) <= 4]
                self.actors = [actor for actor in self.actors if actor not in near]
                if near:
                    self.taken.append({"index": len(self.taken), "count": len(near), "donated": False, "ready": True, "who": [(actor["data"], actor["lvl"], actor["hp"]) for actor in near]})
        else:
            self.enter(data, level, x, y, 0)
        return data < HEROES or data % 2 == 1                           # like the engine of the game, which often denies a hero that is there: he left his tile at once

    def let_out(self, machine):
        machine["hp"] = 0
        carried, self.carried = self.carried, []
        for data, level in carried:
            self.enter(data, level, machine["x"], machine["y"], 0)

    def move(self):
        """A third of a second of the invented world."""
        ours, theirs = ([actor for actor in self.actors if actor["team"] == team] for team in (0, 1))
        targets = [row for row in self.buildings if row["hp"] > 0 and row["data"] != WALL]
        for actor in ours:
            if any(hypot(actor["x"] - zone["x"], actor["y"] - zone["y"]) <= 3 for zone in self.zones if zone["until"] > self.tick):
                actor["hp"] = min(actor["most"], actor["hp"] + .04 * actor["most"])
            if actor["to"] is None or actor["to"]["hp"] <= 0:
                actor["to"] = min(targets, key=lambda row: hypot(actor["x"] - row["x"], actor["y"] - row["y"]), default=None)
        for actor in theirs:
            actor["to"] = min(ours, key=lambda one: hypot(actor["x"] - one["x"], actor["y"] - one["y"]), default=None)
        for actor in self.actors:
            if to := actor["to"]:
                away = hypot(actor["x"] - to["x"], actor["y"] - to["y"])
                if away <= 2.5:
                    to["hp"] = max(0, to["hp"] - .32 * actor["hits"] * (2 if actor["mad"] > self.tick else 1) * self.luck.uniform(.9, 1.1))
                else:
                    step = min(.8, away - 2) / away
                    actor["x"], actor["y"] = actor["x"] + step * (to["x"] - actor["x"]), actor["y"] + step * (to["y"] - actor["y"])
        for row in targets:
            near = [actor for actor in ours if actor["hp"] > 0 and hypot(actor["x"] - row["x"], actor["y"] - row["y"]) <= 9]
            if near and row["shoots"]:
                near[0]["hp"] -= .32 * row["shoots"] * self.luck.uniform(.9, 1.1)
            if near and row["data"] == CASTLE_BUILDING and self.waiting:
                self.enter(*self.waiting.pop(), row["x"], row["y"] + 2, 1)
        for trap in list(self.traps):
            if hurt := [actor for actor in ours if hypot(actor["x"] - trap["x"], actor["y"] - trap["y"]) <= 1.5]:
                hurt[0]["hp"] -= trap["hits"]
                self.traps.remove(trap)
        machines = {row["id"] for row in self.document["attacker"].get("sieges", ())}
        for actor in [actor for actor in ours if actor["hp"] <= 0 and actor["data"] in machines]:
            self.let_out(actor)
        self.actors = [actor for actor in self.actors if actor["hp"] > 0]
        self.over = not [row for row in targets if row["hp"] > 0]

    # ---- what the referee asks -----------------------------------------------------------------------------------------
    def live_step(self, target, commands=(), *, buildings=True, actors=True, actor_health=True, projectiles=False, spells=False, defenses=False, recalls=False, actor_visuals=False):
        applied = [self.order(command) for command in commands]
        while self.tick < target and not self.over:
            self.tick += 1
            if self.tick % STEP == 0:
                self.move()
        counted = [row for row in self.buildings if row["data"] != WALL]
        fallen = [row for row in counted if row["hp"] <= 0]
        destruction = 100 * len(fallen) // len(counted)
        out = {"status": 0, "endTick": self.end, "finalTick": self.tick, "commandCount": 0, "destruction": destruction, "contextFinished": self.over, "scoreFinalized": self.over, "simulationMicroseconds": 0,
               "stars": (destruction >= 50) + (destruction == 100) + any(row["data"] == TOWN_HALL for row in fallen)}
        if commands:
            out["commandApplied"] = applied
        if buildings:
            out["frame"] = {"tick": self.tick, "buildings": [{"id": row["id"], "dataId": row["data"], "levelIndex": row["lvl"], "hp": round(row["hp"], 2), "maxHp": round(row["most"], 2)} for row in self.buildings]}
        if actors:
            out["actorFrame"] = [self.tick, [[row["id"], row["data"], round(row["x"] * UNIT), round(row["y"] * UNIT), round(100 * row["hp"]), round(100 * row["most"])] for row in self.actors]]      # in hundredths, as the real engine counts it
        if actor_visuals:
            out["actorVisualFrame"] = [self.tick, [[row["id"], row["team"], row["lvl"] + 1, 0, 0, -1, int(row["data"] in FLYING)] for row in self.actors]]
        if spells:
            out["spellFrames"] = [[self.tick, [[zone["id"], zone["data"], round(zone["x"] * UNIT), round(zone["y"] * UNIT), 3 * UNIT, 1] for zone in self.zones if zone["until"] > self.tick]]]
        if recalls:
            out["recalledGroups"] = [{key: group[key] for key in ("index", "count", "donated", "ready")} for group in self.taken]
        return out


class Ready:
    """An attack of an examination, ready to be played in this invented world."""

    def __init__(self, attack, objects):
        village, army, castle = attack["village"], attack["army"], attack["own_castle"]
        self.town_hall, self.my_town_hall, self.legend = village["town_hall"], attack["army_hall"], attack["battle_modifier"]
        rank, ours = round(self.town_hall * village.get("progress", 100) / 100), self.my_town_hall
        kinds = {1_000_002 + n: name for n, name in enumerate(("Tower", "Mill", "Catapult", "Barn", "Lookout", "Well", "Crossbow", "Smithy"))} | {TOWN_HALL: "Town Hall", CASTLE_BUILDING: "Clan Castle", WALL: "Wall", HIDDEN: "Hidden Pit"}
        self.board, self.names = [], {**{4_000_000 + n: one[0] for n, one in enumerate(demo.UNITS)}, **{26_000_000 + n: one[0] for n, one in enumerate(demo.SPELLS)}, **{HEROES + n: one[0] for n, one in enumerate(demo.HEROES)}, RECALL: "Recall"}
        built, traps = [], []
        for number, one in enumerate(objects):
            row = {"data": one["data"], "id": 500_000_000 + number, "lvl": rank, "x": one["x"], "y": one["y"]}
            (traps if one["data"] >= TRAPS else built).append(row)
            if one["data"] < TRAPS:
                side, wall = side_of(one["data"]), one["data"] == WALL
                self.board.append({"id": row["id"], "name": kinds.get(one["data"], "House"), "class": "Wall" if wall else "Town Hall" if one["data"] == TOWN_HALL else "Defense" if one["data"] % 2 == 0 else "Resource",
                                   "level": rank, "x": one["x"], "y": one["y"], "width": side, "height": side, "mode": ("ground", "air_ground")[number // 8 % 2] if one["data"] == CROSSBOW else None,
                                   "supercharge": int(self.town_hall >= 18 and one["data"] % 2 == 0 and not wall and number % 3 == 0), "hidden": one["data"] == HIDDEN})
        self.open = open_tiles((row["x"], row["y"], row["width"], row["height"]) for row in self.board if not row["hidden"])
        machine, hall = castle["siege"], attack["hidden"]["enemy_castle"]["castles"]
        self.cards = [{"name": row["name"], "kind": kind, "level": row.get("level", ours), "left": row["count"], "source": row["id"]} for kind, rows in (("troop", army["units"]), ("spell", self.together(army["spells"], castle["spells"]))) for row in rows]
        number = {one[0]: HEROES + n for n, one in enumerate(demo.HEROES)}
        self.cards += [{"name": hero["name"], "kind": "hero", "level": ours, "left": 1, "gear": [{"name": gear, "level": ours} for gear in hero["gear"]], "pet": hero["pet"], "source": number[hero["name"]]} for hero in army["heroes"]]
        carries = [{"name": row["name"], "level": row["level"], "count": row["count"]} for row in castle["units"]]
        if machine:
            self.names[machine["id"]] = machine["name"]
            self.cards.append({"name": machine["name"], "kind": "siege", "level": machine["level"], "left": 1, "carries": carries, "source": machine["id"]})
        elif carries:
            self.cards.append({"name": "Clan Castle", "kind": "castle", "level": 1, "left": 1, "carries": carries, "source": CASTLE_CARD})
        self.source = {card["name"]: (card["kind"], card.pop("source")) for card in self.cards}
        entry = lambda rows: [{"id": row["id"], "cnt": row["count"], "lvl": row["level"]} for row in rows]      # noqa: E731
        listed = lambda kind: [{"id": source, "cnt": card["left"]} for card in self.cards for what, source in [self.source[card["name"]]] if what == kind]      # noqa: E731
        everybody = {row["id"] for row in castle["units"]} | {source for _, source in self.source.values()}
        self.document = {"level": {"buildings": built, "traps": traps}, "timestamp": attack["hidden"]["battle_seed"], "end_tick": 11_250,
                         "defender": {"alliance_units": entry(hall[0]["units"]) if hall else []},
                         "attacker": {"units": listed("troop"), "spells": listed("spell"), "sieges": listed("siege"), "home_village_hero_line_up": [row["id"] for row in listed("hero")],
                                      "alliance_units": entry(castle["units"]), "unit_upgrades": [{"id": one, "cnt": ours} for one in sorted(everybody)]}}

    @staticmethod
    def together(camp, given):
        """The spells of the camp and those of the castle, one card for each kind."""
        out = {row["id"]: dict(row) for row in camp}
        for row in given:
            out[row["id"]] = {**out[row["id"]], "count": out[row["id"]]["count"] + row["count"]} if row["id"] in out else dict(row)
        return list(out.values())

    def name_of(self, data):
        return self.names.get(data, str(data))

    def _native(self, what, source, tick, x=0, y=0):
        return {"ct": what, "c": {"base": {"t": tick}, "d": source, "x": x * UNIT + UNIT // 2, "y": y * UNIT + UNIT // 2}}

    def place(self, card, tick, x, y):
        kind, source = self.source[card["name"]]
        return self._native({"spell": CAST, "castle": CASTLE}.get(kind, PLACE), source, tick, x, y)

    def power(self, card, tick):
        kind, source = self.source[card["name"]]
        return self._native(POWER if kind == "hero" else OPEN, source, tick)

    def redeploy(self, group, tick, x, y):
        command = self._native(AGAIN, 0, tick, x, y)
        command["c"]["i"] = group["index"]
        return command


class Engine:
    name, version, files = "invented engine", "1", frozenset()

    def __init__(self, villages):
        self.villages = Path(villages)

    def prepare(self, attack, settings=None):
        return Ready(attack, json.loads((self.villages / f"{attack['village']['name']}.json").read_text(encoding="utf-8"))["objects"])

    @contextmanager
    def battle(self, ready):
        yield Battle(ready.document)

    def close(self):
        pass
