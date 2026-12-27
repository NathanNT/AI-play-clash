"""Play an examination with clash-battle-engine: turn each attack of the file into the battle it describes.

This file holds no engine and nothing of the game. It calls the tools of your copy of https://github.com/NathanNT/clash-battle-engine, which itself needs
your own copy of the game: its page says how to prepare it. Only documented functions of that project are used.
"""

import hashlib
import importlib
import inspect
import json
import re
import shutil
import sys
import warnings
from contextlib import contextmanager
from pathlib import Path

from . import layouts
from .referee import open_tiles

TOOLS = ("village-viewer", "clash-replay", "share-link-resolver")
PATIENCE = 120                                                          # seconds before a silent engine is given up: a busy computer is not a broken engine
HERO_FLAG, CLAN_CASTLE = 94_000_000, 1_000_014
VISIBLE = ("x_bow", "inferno", "air_sweeper", "firespitter", "spell_tower", "gear_tower", "crafting_station", "guardian")      # settings of a defence that one sees on the map
BORDER = 3                                                              # the village editor counts its tiles from the buildable ground, three tiles in


class Unready(SystemExit):
    """Something is missing before any battle: told in words, not as an error of the program."""


class Engine:
    def __init__(self, folder, villages, seals=None, runtime=None, bundle=None, adb=None, android_serial=None, worker_command=None, battles=True):
        """``folder``: your copy of clash-battle-engine. ``villages``: the folder the examination was drawn from, and ``seals`` the digest of each file it used.
        ``battles=False``: prepare attacks without starting the engine."""
        self.folder, self.villages, self.seals, self.pool = Path(folder).resolve(), {}, seals or {}, None
        if not (self.folder / "tools/village-viewer/live_battle.py").is_file():
            raise Unready(f"{folder}: this is not a copy of clash-battle-engine")
        sys.path[:0] = [str(self.folder / "tools" / name) for name in TOOLS if str(self.folder / "tools" / name) not in sys.path]
        try:
            self.t = {name: importlib.import_module(name) for name in ("armies", "attack_plan", "battle_modifiers", "clash_sim", "composition_library", "defense_profile", "game_version",
                                                                       "linux_runtime", "live_battle", "local_replay", "older_layouts", "prepare_game", "export_bionic", "serve", "synthetic_village", "troop_progression")}
        except ModuleNotFoundError as error:
            if error.name in ("jsonschema",):
                raise Unready("clash-battle-engine needs one package: python -m pip install jsonschema==4.25.1") from None
            raise Unready(f"{folder}: this copy of clash-battle-engine is too old, it has no {error.name}. Update it") from None
        if "server_settings" not in inspect.signature(self.t["local_replay"].build_replay).parameters or "warden" not in inspect.signature(self.t["live_battle"].LiveOrders.__init__).parameters:
            raise Unready(f"{folder}: this copy of clash-battle-engine is too old. It prepares some villages without their heroes and some troops at level 1: a score made with it would be wrong. Update it to its version of 27 December 2026, or a later one")
        self.database = self.t["armies"].DATABASE
        self.files = {path.stem for name in TOOLS for path in (self.folder / "tools" / name).glob("*.py")}      # names a player's own files cannot have
        if not (self.database / "manifest.json").is_file():
            raise Unready(f"{self.database}: no game data yet. clash-battle-engine explains how to prepare them from your own copy of the game (tools/clash-replay/README.md, « First combat »)")
        self.name, self.version = f"clash-battle-engine, game {self.t['game_version'].PROVENANCE['apk_version']}", self.fingerprint()
        for path in sorted(Path(villages).rglob("*.json")):
            self.villages[path.stem] = path
        self.sprites = self.t["serve"].Sprites(None, None)              # no picture is needed
        self.library = self.t["composition_library"].CompositionLibrary(self.folder / "no-saved-army", self.sprites)
        self.names, self.houses, self.pets = self.every_name(), None, {}
        self.standing = self.every_kind()
        if battles:
            self.start(runtime, bundle, adb, android_serial, worker_command)

    def fingerprint(self):
        """What the engine is made of, in twelve letters: two scores compare only when it is the same. Line ends do not count: git may change them."""
        digest = hashlib.sha256(json.dumps(self.t["game_version"].PROVENANCE, sort_keys=True).encode())
        for name in sorted(TOOLS):
            for path in sorted((self.folder / "tools" / name).glob("*")):
                if path.suffix in (".py", ".c", ".h", ".json") and not path.name.startswith("test"):
                    digest.update(f"{name}/{path.name}".encode() + path.read_bytes().replace(b"\r\n", b"\n"))
        return digest.hexdigest()[:12]

    def every_name(self):
        """{number the engine gives: name}, for whoever walks on the field."""
        groups = self.library.groups
        out = {}
        for path in (self.database / "troops").glob("[0-9]*.json"):     # two of them may have the same name: a troop, and the one a spell brings
            identity = json.loads(path.read_bytes())["identity"]
            out[identity["global_id"]] = identity["name"]
        pets = sorted((json.loads(path.read_bytes())["identity"] for path in (self.database / "pets").glob("[!_]*.json")), key=lambda pet: pet["record_start_csv_row"])
        out.update({self.t["composition_library"].NATIVE_TABLES["pets"] + number: pet["name"] for number, pet in enumerate(pets)})      # those that nobody chooses too, like the egg of the Phoenix
        out.update({row["nativeId"]: row["name"] for row in groups["heroes"].values() if "nativeId" in row})
        out.update({key: row["name"] for key, row in groups["spells"].items()})
        return out | {number: f"Guardian {name}" for name, number in self.t["defense_profile"].GUARDIAN_DATA.items()}

    # ---- the engine itself -------------------------------------------------------------------------------------------
    def start(self, runtime, bundle, adb, serial, command):
        """The same choices as the server of clash-battle-engine: Docker or an installed runtime under Linux, an offline Android machine elsewhere."""
        sim, linux, prepared = self.t["clash_sim"], self.t["linux_runtime"], self.t["prepare_game"].DEFAULT_BUNDLE
        sim.REQUEST_SECONDS = PATIENCE
        if bundle is None and command is None and self.t["prepare_game"].ready_bundle(prepared):
            bundle = prepared
        try:
            if command is not None:
                self.pool = sim.ReplayPool(1, worker_command=command)
            elif sys.platform == "linux" and not (adb or serial):
                bionic = self.t["export_bionic"].DEFAULT_BIONIC
                self.pool = sim.ReplayPool(1, worker_command=linux.linux_worker_command(archive=runtime or (bionic if bundle and bionic.is_file() else None), bundle=bundle))
            else:
                self.pool = sim.ReplayPool(1, adb=adb or shutil.which("adb") or sim.DEFAULT_ADB, bundle=bundle, android_serial=serial)
        except (OSError, ValueError, sim.SimulationError, sim.subprocess.SubprocessError) as error:
            raise Unready(f"the engine does not start: {error}\nTry its own check first: python tools/clash-replay/verify_reference.py, in clash-battle-engine") from None
        if missing := [name for name in ("live_available", "actor_visuals_available", "spell_frames_available", "recall_available") if not getattr(self.pool, name)]:
            self.close()
            raise Unready(f"the worker of this engine is too old ({', '.join(missing)}): rebuild it, as clash-battle-engine explains")

    @contextmanager
    def battle(self, ready):
        with self.pool.session(ready.document) as session:
            yield session

    def close(self):
        if self.pool is not None:
            self.pool.close()

    # ---- the village ---------------------------------------------------------------------------------------------------
    def record(self, path):
        """A village file, in the form of clash-battle-engine. The three forms of docs/exam.md are read."""
        data = json.loads(path.read_text(encoding="utf-8"))
        if "resolution" in data or data.get("format") in ("json-clash-layout", "json-clash-village"):
            return data
        if isinstance(data.get("boards"), list):                        # an export of the village editor: names, and tiles counted from the buildable ground
            items, numbers = next(board for board in data["boards"] if board.get("id") == "home")["items"], {name: number for number, name in self.standing.items()}
            objects = [(numbers.get(one["key"], one["key"]), one["x"] + BORDER, one["y"] + BORDER) for one in items]
        else:
            village = data.get("village") or data
            objects = [(one["data"]["global_id"] if isinstance(one["data"], dict) else one["data"], one["x"], one["y"]) for one in (village.get("layout") or village)["objects"]]
        if strange := sorted({number for number, _, _ in objects} - set(self.standing), key=str):
            raise ValueError(f"{path.name}: this version of the game has no building or trap {', '.join(map(str, strange[:5]))}")
        table = lambda number: "hero_flags" if number == HERO_FLAG else "traps" if number // 1_000_000 == 12 else "buildings"      # noqa: E731
        kind = lambda number: {"hero_flags": "village_object", "traps": "trap", "buildings": "building"}[table(number)]      # noqa: E731
        return {"schema_version": "0.2-static-draft", "provenance": dict(self.t["game_version"].PROVENANCE), "input": {"kind": "village_id", "raw": path.stem}, "resolution": {"status": "resolved"},
                "village": {"village_type": "home", "town_hall_level": None, "layout": {"width": None, "height": None, "objects": [
                    {"kind": kind(number), "data": {"global_id": number, "table": table(number), "name": self.standing[number]}, "x": x, "y": y, "level": None, "orientation": None, "state": {}, "wire_fields": {}}
                    for number, x, y in objects]}}}

    def every_kind(self):
        """{number: name} of what stands in a home village."""
        out = {HERO_FLAG: "EmptyHeroFlag"}
        for table in ("buildings", "traps"):
            for path in (self.database / table).glob("[0-9]*.json"):
                data = json.loads(path.read_bytes())
                if data["rows"][0]["raw_fields"].get("VillageType") in ("", "0", None):
                    out[data["identity"]["global_id"]] = data["identity"]["name"]
        return out

    def village(self, village):
        """(the village with a level for every building, the same as a map)."""
        name = village["name"]
        if name not in self.villages:
            raise Unready(f"{name}.json is not in the folder of villages. Give the folder the examination was drawn from")
        path, seal = self.villages[name], self.seals.get(name)
        if seal and layouts.seal(path) != seal:
            raise Unready(f"{path} is not the file the examination was drawn from")
        serve, options = self.t["serve"], {key: village[key] for key in ("wall_progress", "building_order", "wall_order", "supercharge") if key in village}
        if "progression_range" in village:
            options["progression_range"] = tuple(village["progression_range"])
        layout = self.t["older_layouts"].playable(serve.to_jcl(self.record(path)), village["town_hall"])
        plan = self.t["synthetic_village"].generate(layout, village["town_hall"], village["mode"], seed=village.get("seed"), progress=village.get("progress"), **options)
        return plan, self.t["defense_profile"].fill_defenses(serve.visual_scene(plan, self.sprites), self.library.groups)

    # ---- the army ------------------------------------------------------------------------------------------------------
    def army(self, attack):
        """The attacker's cards in the form of clash-battle-engine, each at the level the examination says."""
        groups, hall, given, castle = self.library.groups, attack["army_hall"], attack["army"], attack["own_castle"]
        steps = self.t["troop_progression"]
        gear_named, pet_named = ({row["name"]: key for key, row in groups[group].items()} for group in ("equipment", "pets"))

        def best(group, key, hero=1):
            levels = [level for _, level in steps.available_levels(key, hall)] if group in ("units", "squads") else steps.available_kit_levels(group, groups[group][key], hall, hero)
            if not levels:
                raise ValueError(f"{groups[group][key]['name']} cannot be brought at Town Hall {hall} in this version of the game")
            return levels[-1]

        rows = lambda group, some: [{"id": row["id"], "count": row["count"], "level": row.get("level") or best(group, row["id"])} for row in some if row["id"] in groups[group]]      # noqa: E731
        if unknown := [row["name"] for row in given["units"] if row["id"] not in groups["units"] and row["id"] not in groups["squads"]]:
            raise ValueError(f"this version of the game has no {', '.join(unknown)}")
        heroes = []
        for hero in given["heroes"]:
            level, smith = best("heroes", hero["name"]), steps.building_level("Blacksmith", hall)
            heroes.append({"id": hero["name"], "level": level, "pet": {"id": pet_named[hero["pet"]], "level": self.pet_level(pet_named[hero["pet"]], hall, given["upgrades"])} if hero.get("pet") else None,
                           "equipment": [{"id": gear_named[name], "level": best("equipment", gear_named[name], level)} for name in hero["gear"]] if smith else []})      # before the Blacksmith, the two pieces he comes with
        machine, inside, spells = castle["siege"], rows("units", castle["units"]), rows("spells", castle.get("spells", []))
        document = {"format_version": 2, "units": rows("units", given["units"]), "squads": rows("squads", given["units"]), "spells": rows("spells", given["spells"]), "heroes": heroes,
                    "sieges": [{"id": machine["id"], "count": 1, "level": machine["level"], "garrison": inside}] if machine else [], "castle": {"units": [] if machine else inside, "spells": spells}}
        army, upgrades = self.library.normalize(document), given["upgrades"]
        if upgrades["mode"] == "progress":
            army, _ = steps.apply_army_progression(army, {"townHall": hall, **{key: upgrades[key] for key in ("method", "percent", "seed")}}, self.library)
            for row in army["sieges"]:                                  # a machine comes with the castle: the examination gives its level
                row["level"] = machine["level"]
        return self.t["attack_plan"].merge_castle_spells(army)

    def pet_level(self, pet, hall, upgrades):
        """The best level the Pet House of this Town Hall allows; for an army in progress, the same share of the way from the Town Hall before."""
        if self.houses is None:
            rows = json.loads(next((self.database / "buildings").glob("*-pet-house-*.json")).read_bytes())["rows"]
            self.houses = [(int(row["raw_fields"]["TownHallLevel"]), int(row["raw_fields"]["BuildingLevel"])) for row in rows]
            known = {row["name"]: key for key, row in self.library.groups["pets"].items()}
            for data in (json.loads(path.read_bytes()) for path in (self.database / "pets").glob("*.json") if not path.name.startswith("_")):
                if (key := known.get(data["identity"]["name"])) is not None:
                    need, steps = 1, self.pets.setdefault(key, [])
                    for level, row in zip(self.library.groups["pets"][key]["levels"], data["rows"]):
                        need = int(row["raw_fields"].get("LaboratoryLevel") or need)      # an empty cell repeats the one before
                        steps.append((need, level))
        first, last = (max((level for need, level in self.pets[pet] if need <= max((level for at, level in self.houses if at <= one), default=0)), default=1) for one in (hall - 1, hall))
        return last if upgrades["mode"] != "progress" else first + round((last - first) * upgrades["percent"] / 100)

    # ---- the battle ----------------------------------------------------------------------------------------------------
    def prepare(self, attack, settings=None):
        """An attack of the examination, ready for the referee."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return Ready(self, attack, settings or {})


class Ready:
    def __init__(self, engine, attack, settings):
        t, library, hall = engine.t, engine.library, attack["army_hall"]
        plan, scene = engine.village(attack["village"])
        levels, placements = {row["record_index"]: row.get("level_index") for row in plan["village"]["layout"]["objects"]}, {}
        for one in scene["objects"]:
            if (one.get("defense") or {}).get("role") == "castle":      # the castle this village really has, and what the examination put in it at that level
                level = levels[one["id"]] + 1
                inside = next((castle for castle in attack["hidden"]["enemy_castle"]["castles"] if castle["level"] == level), None)
                if inside is None or inside["room"] != one["defense"]["capacity"]:
                    raise ValueError(f"the examination says nothing of a Clan Castle of level {level} here: was it drawn with the cards of another version of the game?")
                placements[str(one["id"])] = [{"id": unit["id"], "count": unit["count"], "level": unit["level"]} for unit in inside["units"]]
        defense = t["defense_profile"].defense_for_replay({"format_version": 1, "placements": placements}, scene, library.groups)
        army = engine.army(attack)
        warden = next((hero["mode"] for hero in attack["army"]["heroes"] if hero.get("mode")), None)
        orders = t["live_battle"].LiveOrders(army, library, None, equipment_town_hall=hall, castle=True, squads=True, warden=warden)
        self.document, _, _, placed = t["local_replay"].build_replay(plan, scene, army, defense=defense, library=library, live_orders=orders, battle_modifier=attack["battle_modifier"],
                                                                     army_town_hall=hall, server_settings=settings)
        self.document["timestamp"] = attack["hidden"]["battle_seed"]    # everything the game leaves to chance starts from there
        self.town_hall, self.my_town_hall, self.legend = attack["village"]["town_hall"], hall, attack["battle_modifier"]
        self.native, self.inventory, self.library, self.name_of = t["attack_plan"].native_order, orders.inventory, library, lambda number: engine.names.get(number, str(number))
        self.open = open_tiles((one["x"], one["y"], one["width"] or 1, one["height"] or 1) for one in scene["objects"] if one["blocksDeployment"])
        self.board, seen, fast = [], {one["id"]: one for one in scene["objects"]}, {row["id"] for row in self.document["level"]["buildings"] if row.get("attack_mode")}
        for number, (index, _, _) in placed.items():
            one = seen[index]
            mode = self.mode_of(one) or ("fast_attack" if number in fast else None)
            self.board.append({"id": number, "name": one["name"], "class": "Wall" if one["kind"] == "wall" else one["buildingClass"], "level": one["level"], "x": one["x"], "y": one["y"],
                               "width": one["width"] or 1, "height": one["height"] or 1, "mode": mode, "supercharge": one.get("supercharge", 0), "hidden": not one["blocksDeployment"]})
        self.source, self.cards = {}, []
        for (kind, source), row in orders.inventory.items():
            if kind == "hero" and not row["equipment"]:                 # before the Blacksmith, he fights with the two pieces he comes with
                row = {**row, "equipment": t["troop_progression"].default_equipment(row, library.groups, hall)}
            self.cards.append(self.card(kind, source, row, army, orders.remaining[kind, source]))
            self.source[self.cards[-1]["name"]] = kind, source

    @staticmethod
    def mode_of(one):
        """The setting of a defence, when one sees it on the map: its direction, its spell, ground or air. Never what a castle or a trap holds."""
        setting = one.get("defense") or {}
        value = setting.get("initial")
        if setting.get("role") not in VISIBLE or value is None:
            return None
        return value if isinstance(value, str) else value.get("mode") or value.get("id")

    def card(self, kind, source, row, army, left):
        groups = self.library.groups
        named = lambda some: [{"name": groups["units"][unit["id"]]["name"], "level": unit["level"], "count": unit["count"]} for unit in some]      # noqa: E731
        if kind == "castle":
            return {"name": "Clan Castle", "kind": kind, "level": 1, "left": left, "carries": named((army.get("castle") or {}).get("units", []))}
        group = {"troop": "units", "hero": "heroes", "spell": "spells", "siege": "sieges"}[kind]
        out = {"name": (groups[group].get(source) or groups["squads"][source])["name"], "kind": kind, "level": row["level"], "left": left}
        if kind == "siege":
            out["carries"] = named(row.get("garrison", []))
        if kind == "hero":
            out.update(gear=[{"name": groups["equipment"][gear["id"]]["name"], "level": gear["level"]} for gear in row["equipment"]], pet=row["pet"]["id"] if row.get("pet") else None)
        return out

    # ---- the orders, as the engine writes them -------------------------------------------------------------------------
    def place(self, card, tick, x, y):
        kind, source = self.source[card["name"]]
        return self.native(kind, source, tick, self.inventory[kind, source], self.library, x, y)[0]

    def power(self, card, tick):
        kind, source = self.source[card["name"]]
        return self.native({"hero": "hero_ability", "siege": "siege_release"}[kind], source, tick, self.inventory[kind, source], self.library)[0]

    def redeploy(self, group, tick, x, y):
        return self.native("recall", None, tick, group, None, x, y)[0]


def visible_error(error):
    """An error without the names of villages: it may end up on a screen the player's trainer reads."""
    return re.sub(r"\bth\d{1,2}-[0-9a-f]{8,}\b", "<village>", f"{type(error).__name__}: {error}")[:300]
