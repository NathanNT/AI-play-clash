"""What each Town Hall may bring: which troops, spells, siege machines, heroes, equipment and pets, and how much room they take.

This repository holds none of these numbers: they come from your own copy of the game. clash-battle-engine explains how to build its « game database »;
``from_database`` keeps the few numbers an examination needs, in one small file of yours (``make_exam.py cards``).
"""

import json
from pathlib import Path

KINDS = ("troop", "spell", "siege", "hero", "gear", "pet")
GIVES = 4                                                               # a castle of level n receives what a laboratory of level n + 4 allows: public knowledge, not in the tables


class Cards:
    def __init__(self, data):
        self.data, self.halls = data, {int(hall): rooms for hall, rooms in data["halls"].items()}
        self.cards = {(card["kind"], card["name"]): card for card in data["cards"]}
        self.sizes = {int(kind): size for kind, size in data.get("sizes", {}).items()}      # sides of the buildings, to recognise a turned village
        self.names = data.get("names", {})                              # numbers of the buildings and traps, for the villages of the editor

    def __getitem__(self, key):
        return self.cards[key]

    def __contains__(self, key):
        return key in self.cards

    def allowed(self, kind, hall, hero=None):
        """Names a Town Hall may bring, in a fixed order. ``hero``: the equipment of one hero. Squads are left out: only a known army brings one."""
        return sorted(card["name"] for card in self.cards.values() if card["kind"] == kind and card["hall"] <= hall and not card.get("squad") and (hero is None or card.get("hero") == hero))

    def level(self, kind, name, hall, given=False):
        """The highest level this Town Hall trains, or its castle may receive; 0 for none."""
        return self.cards[kind, name]["given" if given else "top"].get(str(hall), 0)

    def giveable(self, kind, names, hall):
        return [name for name in names if self.level(kind, name, hall, given=True)]

    def castles(self, first, hall):
        """[(level, room, Town Hall it comes with)] of the castles a village may have whose upgrades go from one Town Hall to another, the best first."""
        found = {}
        for one in range(max(first, min(self.halls)), hall + 1):
            castle = self.halls[one]["castle"]
            if castle["units"]:
                found.setdefault(castle["level"], (castle["level"], castle["units"], one))
        return sorted(found.values(), reverse=True)

    def room(self, kind, counts):
        return sum(self.cards[kind, name]["space"] * number for name, number in counts.items())


def load(path):
    return Cards(json.loads(Path(path).read_text(encoding="utf-8")))


def from_database(folder):
    """The file ``load`` reads, from the game database that clash-battle-engine builds out of your copy of the game."""
    folder = Path(folder)

    def table(name):
        found = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((folder / name).glob("*.json")) if not path.name.startswith("_") or name == "townhall_levels"]
        if not found:
            raise SystemExit(f"{folder}: no table « {name} ». This must be the game_database folder of clash-battle-engine")
        return [(one["identity"], [row["raw_fields"] for row in one["rows"]]) for one in found if "identity" in one]

    number = lambda text: int(text) if str(text or "").lstrip("-").isdigit() else None      # noqa: E731
    buildings = {identity["name"]: rows for identity, rows in table("buildings")}

    def reached(building, level):
        """The first Town Hall where a building has this level."""
        return next((number(row["TownHallLevel"]) for row in buildings.get(building, ()) if number(row["BuildingLevel"]) == level), None)

    def at(building, hall, field, start=0):
        """A field of the best level of a building at a Town Hall; an empty cell repeats the one before."""
        value = start
        for row in buildings.get(building, ()):
            if number(row["TownHallLevel"]) <= hall and number(row.get(field)) is not None:
                value = number(row[field])
        return value

    rules = {identity["name"]: rows for identity, rows in table("globals")}
    slots = [(number(row["NumberArray"]), number(row["AltNumberArray"])) for row in rules["TAVERN_LEVEL_TO_HERO_SLOT_COUNT"]]
    boosts, boosts_from = (number(rules[name][0]["NumberValue"]) for name in ("MAX_ACTIVE_SUPER_LICENCES", "MIN_TH_LEVEL_FOR_SUPER_LICENCES"))
    levels, camps, halls = sorted(((int(identity["name"]), rows[0]) for identity, rows in table("townhall_levels") if str(identity["name"]).isdigit()), key=lambda one: one[0]), 0, {}
    for hall, row in levels:
        camps = number(row.get("Army Camp")) or camps
        halls[hall] = {"camp": camps * at("Army Camp", hall, "HousingSpace"), "spells": at("Spell Factory", hall, "HousingSpaceAlt") + at("Dark Spell Factory", hall, "HousingSpaceAlt"),
                       "heroes": max((number_of for level, number_of in slots if level <= at("Hero Hall", hall, "BuildingLevel")), default=0), "supers": boosts if hall >= boosts_from else 0,
                       "castle": {"level": at("Clan Castle", hall, "BuildingLevel"), "units": at("Clan Castle", hall, "HousingSpace"), "spells": at("Clan Castle", hall, "HousingSpaceAlt"), "siege": at("Clan Castle", hall, "HousingSpaceSiege")}}
    last = max(number(row["BuildingLevel"]) for row in buildings["Laboratory"])
    labs = {hall: (at("Laboratory", hall, "BuildingLevel"), min(at("Clan Castle", hall, "BuildingLevel") + GIVES, last)) for hall in halls}
    cards = []

    def best(rows, field, first=0):
        """[(level, laboratory it needs)]; an empty cell repeats the one before, and the first level comes with the building."""
        out, need = [], first
        for n, row in enumerate(rows):
            need = need if n == 0 else number(row.get("LaboratoryLevel")) or need
            out.append((number(row[field]), need))
        return out

    def highest(steps, since, given="units", low=0, own=None):
        """What each Town Hall trains, and what its castle may receive. ``given``: the room it takes there, None when no clan gives it. ``low`` and ``own``: a super troop needs a level of the usual one, and must have it itself."""
        top = lambda lab: max((level for level, need in steps if need <= lab and level >= low and (own is None or level in own)), default=0)      # noqa: E731
        return {"top": {str(hall): level for hall, (lab, _) in labs.items() if since is not None and hall >= since and (level := top(lab))},
                "given": {str(hall): level for hall, (_, lab) in labs.items() if given and halls[hall]["castle"][given] and (level := top(lab))}}

    def add(kind, identity, hall, **more):
        if hall is not None:
            cards.append({"kind": kind, "name": identity["name"], "id": identity.get("global_id"), "hall": hall, **more})

    out = lambda row: "TRUE" in (row.get("DisableProduction"), row.get("EnabledByCalendar"), row.get("Deprecated")) or row.get("VillageType") == "1"      # noqa: E731
    troops = {identity["name"]: rows for identity, rows in table("troops")}
    boosted_from = {rows[0]["Replacement"]: (rows[0]["Original"], number(rows[0]["MinOriginalLevel"])) for _, rows in table("super_licences")}
    for identity, rows in table("troops"):
        row = rows[0]
        if out(row) or not (level := number(row.get("BarrackLevel"))) or row.get("ProductionBuilding") not in ("Barracks", "Dark Barracks", "Siege Workshop", "Squad Barracks") or identity["name"].startswith("Unused"):
            continue
        hall, siege = reached(row["ProductionBuilding"], level), row["ProductionBuilding"] == "Siege Workshop"
        boosted, squad = row.get("EnabledBySuperLicence") == "TRUE", row["ProductionBuilding"] == "Squad Barracks"
        more = {} if siege else {"flying": row.get("IsFlying") == "TRUE", "super": boosted}
        if boosted:
            if identity["name"] not in boosted_from or hall is None:
                continue
            usual, low = boosted_from[identity["name"]]
            more.update(low=max(low, number(row["VisualLevel"])), **highest(best(troops[usual], "VisualLevel"), max(hall, boosts_from), "units" if row.get("DisableDonate") != "TRUE" else None, low, {number(one["VisualLevel"]) for one in rows}))
            hall = min(map(int, more["top"]), default=None)
        else:
            more.update(highest(best(rows, "VisualLevel", number(row.get("LaboratoryLevel")) or 0 if siege else 0), hall, None if squad or row.get("DisableDonate") == "TRUE" else "siege" if siege else "units"))
            if siege and hall is not None:                              # its first level comes with the workshop, whatever the laboratory
                more["top"] = {str(one): more["top"].get(str(one)) or number(row["VisualLevel"]) for one in halls if one >= hall}
        add("siege" if siege else "troop", identity, hall, space=number(row.get("HousingSpace")) or 1, **more, **({"squad": True} if squad else {}))
    for identity, rows in table("spells"):
        row = rows[0]
        if row.get("ProductionBuilding") in ("Spell Factory", "Dark Spell Factory") and not out(row) and (level := number(row.get("SpellForgeLevel"))):
            hall = reached(row["ProductionBuilding"], level)
            add("spell", identity, hall, space=number(row.get("HousingSpace")) or 1, **highest(best(rows, "Level"), hall, "spells" if row.get("DisableDonate") != "TRUE" else None))
    comes_with = {}                                                     # the two pieces a hero wears from the start, before there is a blacksmith
    for identity, rows in table("heroes"):
        if not out(rows[0]):
            hall = number(rows[0].get("RequiredTownHallLevel"))
            comes_with |= {gear.strip(): hall for gear in (rows[0].get("DefaultItems") or "").split(";") if gear.strip()}
            add("hero", identity, hall, **({"modes": ["ground", "air"]} if rows[0].get("HasAltMode") == "TRUE" else {}))
    for identity, rows in table("character_items"):
        if not out(rows[0]) and (owner := (rows[0].get("AllowedCharacters") or "").strip(";")):
            add("gear", identity, comes_with.get(identity["name"]) or reached("Blacksmith", number(rows[0].get("RequiredBlacksmithLevel")) or 1), hero=owner)
    for identity, rows in table("pets"):
        if rows[0].get("Deprecated") != "TRUE" and " Egg" not in identity["name"]:
            add("pet", identity, reached("Pet House", number(rows[0].get("LaboratoryLevel")) or 1))
    sizes = {str(identity["global_id"]): number(rows[0].get("Width")) for name in ("buildings", "traps") for identity, rows in table(name) if identity.get("global_id") and number(rows[0].get("Width"))}
    names = {identity["name"]: identity["global_id"] for name in ("traps", "buildings") for identity, rows in table(name) if identity.get("global_id") and rows[0].get("VillageType") in ("", "0", None)}
    return {"about": "made by make_exam.py cards, from your own copy of the game: keep it to yourself", "halls": halls, "cards": cards, "sizes": sizes, "names": names}
