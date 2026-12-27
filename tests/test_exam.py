"""python -m unittest discover -s tests      (under a minute, invented game, nothing to install)"""

import copy
import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import make_exam as M
from exam import armies as A, cards as C, demo as D, layouts as L, plan as P, score as S
from exam.hand import Hand


HAND = [(0, 1), (-1, 0), (0, -1), (0, 1), (0, -1), (0, -1)]      # the first six landings of the seed 12345


class Exam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        villages, cls.armies, cards = D.world(Path(cls.folder.name))
        cls.villages, _ = L.read_all(villages)
        cls.cards = C.Cards(cards)
        cls.exam, cls.aside = cls.draw("a word")

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    @classmethod
    def draw(cls, word, armies=None, **more):
        return M.make(cls.villages, armies or cls.armies, cls.cards, word, say=lambda *_: None, **more)

    def test_the_shape_is_exact(self):
        self.assertEqual(sum(sum(parts.values()) for parts in P.SHAPE.values()), 2048)
        rows = self.exam["attacks"]
        self.assertEqual([row["number"] for row in rows], list(range(2048)))
        self.assertEqual(Counter(row["army"]["kind"] for row in rows)["free"], P.ARMY["free"])
        self.assertGreater(Counter(row["army"]["kind"] for row in rows)["exact"], P.ARMY["exact"])      # some were changed armies, and became Standard
        self.assertEqual(Counter(row["part"] for row in rows), {"same": 1371, "above": 328, "below": 109, "legend_one": 48, "legend_two": 96, "legend_three": 96})
        self.assertEqual(Counter(row["village"]["mode"] for row in rows), {"max": 1024, "progress": 1024})
        for row in rows:
            self.assertEqual(row["village"]["town_hall"], row["army_hall"] + P.STEP.get(row["part"], 0))

    def test_a_free_army_resembles_none_of_yours(self):
        """« Unfamiliar » is a promise: no freely composed army shares more than 60 % of its camp with a known one."""
        near = lambda army, known: max(A.common(army["units"], other["units"], self.cards) for other in known)      # noqa: E731
        known = [army for army in self.armies if army["town_hall"] == 12][:1]
        plain = [near(A.free(12, self.cards, Random(f"plain:{n}")), known) for n in range(200)]
        kept = [near(A.unfamiliar(12, self.cards, Random(f"kept:{n}"), known), known) for n in range(200)]
        self.assertGreater(max(plain), .8)                              # chance alone draws near twins: this is what the rule is for
        self.assertLessEqual(max(kept), A.ALIKE)
        self.assertAlmostEqual(A.common(known[0]["units"], known[0]["units"], self.cards), 1)
        self.assertAlmostEqual(A.common({name: 3 * count for name, count in known[0]["units"].items()}, known[0]["units"], self.cards), 1)      # the size of the camp does not count

    def test_the_program_says_when_nothing_is_far_enough(self):
        said, closest = [], {}
        exam, _ = M.make(self.villages, self.armies, self.cards, "a word", 512, say=said.append)
        by_hall = {hall: [army for army in self.armies if army["town_hall"] == hall] for hall in range(4, 20)}
        for row in exam["attacks"]:
            if row["army"]["kind"] == "free":
                units = {unit["name"]: unit["count"] for unit in row["army"]["units"]}
                closest[row["number"]] = max(A.common(units, army["units"], self.cards) for army in by_hall[row["army_hall"]])
        far = sum(share > A.ALIKE + 1e-9 for share in closest.values())
        self.assertGreater(far, 0)                                      # the invented game has few troops
        self.assertTrue(any(line.startswith(f"WARNING: {far} of these {len(closest)} share more than 60 %") for line in said))

    def test_the_folders_of_the_manual_never_go_online(self):
        ignored = (Path(__file__).resolve().parents[1] / ".gitignore").read_text(encoding="utf-8").splitlines()
        for page in ("exam.md", "exam.fr.md"):
            for folder in set(re.findall(r"--villages ([\w-]+)/", (Path(__file__).resolve().parents[1] / "docs" / page).read_text(encoding="utf-8"))):
                self.assertIn(f"/{folder}/", ignored, page)

    def test_every_attack_has_one_level(self):
        rows = self.exam["attacks"]
        self.assertEqual(set(row["level"] for row in rows), set(P.LEVELS))
        self.assertEqual({row["part"] for row in rows if row["level"] == "Legend"}, set(P.LEGEND))
        self.assertTrue(all(row["part"] == "same" and row["army"]["kind"] == "exact" and row["own_castle"]["kind"] == "usual" for row in rows if row["level"] == "Standard"))
        self.assertEqual(list(S.parts(self.exam))[:5], list(P.LEVELS))

    def test_a_quarter_of_each_town_hall_is_standard(self):
        rows = self.exam["attacks"]
        self.assertEqual(Counter(row["level"] for row in rows)["Standard"], 512)
        whole, standard = Counter(row["army_hall"] for row in rows), Counter(row["army_hall"] for row in rows if row["level"] == "Standard")
        self.assertEqual({hall: 4 * standard[hall] for hall in whole}, dict(whole))

    def test_raising_the_standard_level_touches_nothing_else(self):
        """With and without it: the same villages and armies; only an army or a castle, never both, goes back to the usual one."""
        halls = {hall: sorted(name for name, one in self.villages.items() if one.town_hall == hall) for hall in P.SHAPE}
        armies = {hall: sorted(army["name"] for army in self.armies if army["town_hall"] == hall) for hall in P.SHAPE}
        after, usual = P.lay_out(2048, halls, armies, "a word"), P.raise_standard
        P.raise_standard = lambda *_: None
        try:
            before = P.lay_out(2048, halls, armies, "a word")
        finally:
            P.raise_standard = usual
        moved = [(one, two) for one, two in zip(before, after) if one != two]
        self.assertTrue(100 < len(moved) < 200)
        for one, two in moved:
            self.assertEqual(P.level_of(one["part"], one["army_kind"], one["own_castle"]), "Varied")
            self.assertEqual({key for key in one if one[key] != two[key]} & {"army_kind", "own_castle"}, {key for key in one if one[key] != two[key]})
            self.assertEqual(len([key for key in one if one[key] != two[key]]), 1)
        missing = Counter("army" if one["own_castle"] == "usual" else "castle" for one, _ in moved)
        self.assertGreater(min(missing.values()), 20)

    def test_every_part_gets_its_share(self):
        """The share of free armies, of empty castles... is the same in each part, as whole numbers allow."""
        for part, key, shares in (("above", lambda row: row["army"]["kind"], P.ARMY), ("above", lambda row: row["own_castle"]["kind"], P.OWN_CASTLE),
                                  ("legend", lambda row: row["army"]["kind"], P.ARMY), ("below", lambda row: row["hidden"]["enemy_castle"]["kind"], P.ENEMY_CASTLE)):
            rows = [row for row in self.exam["attacks"] if row["part"].startswith(part)]
            found, whole = Counter(map(key, rows)), sum(shares.values())
            for name, share in shares.items():
                self.assertLessEqual(abs(found[name] - len(rows) * share / whole), 2, f"{part}, {name}")

    def test_a_word_gives_one_examination(self):
        self.assertEqual(self.draw("a word")[0]["digest"], self.exam["digest"])
        self.assertNotEqual(self.draw("another word")[0]["digest"], self.exam["digest"])

    def test_every_computer_draws_the_same(self):
        """Python 3.11 and 3.14 once disagreed here, for the last digit of a sum. If this seal changes, examinations already drawn cannot be drawn again: raise VERSION."""
        self.assertEqual(self.exam["digest"], "47ed9ed83c72b6506c4fe94b4d81f12f0147dc1bc49676f9ad3564a36afbb681")

    def test_a_turned_copy_is_the_same_village(self):
        one = self.villages["th12-000"]
        self.assertGreater(L.likeness(one, self.villages["th12-011"]), L.ALIKE)
        self.assertLess(L.likeness(one, self.villages["th12-001"]), L.ALIKE)
        kin = L.groups(self.villages)
        self.assertEqual(kin["th12-000"], kin["th12-011"])

    def test_a_village_of_the_editor_is_read(self):
        """The same village in the two forms is the same village."""
        numbers = {"Town Hall": 1_000_001, "Clan Castle": 1_000_014, "Wall": 1_000_010, **{f"building {n}": 1_000_000 + n for n in range(2, 10)}, "Hero Hall": 1_000_071, **{f"trap {n}": 12_000_000 + n for n in range(4)}}
        name = {number: name for name, number in numbers.items()}
        source = json.loads((Path(self.folder.name) / "villages/th12-000.json").read_text(encoding="utf-8"))
        items = [{"key": name[one["data"]], "x": one["x"] - 3, "y": one["y"] - 3, "level": 12} for one in source["objects"]]
        path = Path(self.folder.name) / "drawn.json"
        path.write_text(json.dumps({"format": "any", "version": 1, "kind": "home", "boards": [{"id": "home", "items": items}]}), encoding="utf-8")
        drawn = L.read(path, numbers)
        self.assertEqual((drawn.town_hall, drawn.places), (12, self.villages["th12-000"].places))
        with self.assertRaises(ValueError):
            L.read(path)

    def test_what_was_learned_is_out_with_its_copies(self):
        exam, aside = self.draw("a word", attacks=512, learned={"th12-000", "th15-011"})
        for name in ("th12-000", "th12-011", "th15-000", "th15-011"):
            self.assertNotIn(name, exam["villages"])
            self.assertNotIn(name, aside)

    def test_a_learned_village_without_its_file_is_told(self):
        said = []
        M.make(self.villages, self.armies, self.cards, "a word", 64, learned={"th12-000", "somewhere else"}, say=said.append)
        self.assertTrue(any(line.startswith("WARNING: 1 of the 2") for line in said))

    def test_what_is_put_aside_stays_aside(self):
        kin = L.groups(self.villages)
        self.assertFalse({kin[name] for name in self.aside} & {kin[name] for name in self.exam["villages"]})

    def test_armies_are_legal_and_the_changes_are_told(self):
        for hall in P.SHAPE:
            for n in range(30):
                self.assertEqual(A.problems(A.free(hall, self.cards, Random(n)), self.cards), [])
        changed = [row["army"]["changes"] for row in self.exam["attacks"] if row["army"]["kind"] == "modified"]
        self.assertTrue(all(1 <= len(changes) <= 3 for changes in changed))
        self.assertFalse(any(row["army"]["changes"] for row in self.exam["attacks"] if row["army"]["kind"] != "modified"))

    def test_what_the_game_refuses_is_refused(self):
        army = next(one for one in (A.free(12, self.cards, Random(n)) for n in range(99)) if len(one["heroes"]) == 3 and any("mode" in hero for hero in one["heroes"]))
        sage = next(n for n, hero in enumerate(army["heroes"]) if "mode" in hero)
        other = (sage + 1) % 3
        self.assertEqual(A.problems(army, self.cards), [])

        def wrong(change):
            copied = copy.deepcopy(army)
            change(copied, copied["heroes"])
            return A.problems(copied, self.cards)
        for title, change in {
            "one hero too many": lambda one, heroes: heroes.append({"name": "Smith", "gear": [], "pet": None}),
            "the same hero twice": lambda one, heroes: heroes.__setitem__(other, copy.deepcopy(heroes[sage])),
            "a hero who may fly and does not say it": lambda one, heroes: heroes[sage].pop("mode"),
            "a hero who cannot fly": lambda one, heroes: heroes[other].update(mode="air"),
            "three pieces": lambda one, heroes: heroes[sage].update(gear=["Sage's Horn", "Sage's Ring", "Sage's Boots"]),
            "one piece": lambda one, heroes: heroes[sage].update(gear=["Sage's Horn"]),
            "the piece of another": lambda one, heroes: heroes[sage].update(gear=["Sage's Horn", "Captain's Ring"]),
            "a pet too early": lambda one, heroes: heroes[sage].update(pet="Mole"),
            "too many troops": lambda one, heroes: one["units"].update({"Slinger": 999}),
        }.items():
            self.assertTrue(wrong(change), title)
        late = {**copy.deepcopy(army), "town_hall": 14}
        late["heroes"][0]["pet"] = late["heroes"][1]["pet"] = "Mole"
        self.assertTrue(any("twice" in line for line in A.problems(late, self.cards)))
        deck = copy.deepcopy(D.cards())
        for card in deck["cards"]:
            card.update({"super": True} if card["kind"] == "troop" else {})
        many = {**army, "units": {"Slinger": 1, "Kite": 1, "Ram": 1}}
        self.assertTrue(any("super" in line for line in A.problems(many, C.Cards(deck))))

    def test_free_armies_fill_the_room_for_heroes_and_no_more(self):
        for hall, rooms in self.cards.halls.items():
            for n in range(20):
                heroes = A.free(hall, self.cards, Random(n))["heroes"]
                self.assertEqual(len(heroes), min(rooms["heroes"], len(self.cards.allowed("hero", hall))))
                self.assertTrue(all(len(hero["gear"]) == 2 for hero in heroes))

    def test_a_hero_flies_with_a_flying_army(self):
        self.assertEqual(A.mode_of({"Cloud Whale": 5, "Slinger": 20}, self.cards), "air")
        self.assertEqual(A.mode_of({"Cloud Whale": 1, "Slinger": 20}, self.cards), "ground")

    def test_a_complete_village_has_its_supercharges(self):
        for row in self.exam["attacks"]:
            village = row["village"]
            self.assertEqual(village.get("supercharge"), 2 if village["mode"] == "max" and village["town_hall"] >= 18 else None)

    def test_every_wrong_army_is_told_at_once(self):
        wrong = [{**copy.deepcopy(army), "units": {"Nobody": 1}} for army in self.armies[:2]]
        with self.assertRaises(SystemExit) as error:
            self.draw("a word", armies=[*wrong, *self.armies[2:]], attacks=64)
        self.assertEqual(str(error.exception).count("unknown troop Nobody"), 2)

    def test_a_flying_army_gets_no_jump(self):
        deck = D.cards()
        next(card for card in deck["cards"] if card["name"] == "Fury")["name"] = "Jump"
        cards = C.Cards(deck)
        got = {}
        for units in ({"Cloud Whale": 12}, {"Slinger": 240}):
            army = {"name": "one", "town_hall": 12, "units": units, "spells": {"Mend": 4}, "heroes": [], "castle": {"units": {}, "spells": {}, "siege": None}}
            got[next(iter(units))] = sum("Jump" in A.modified(army, cards, Random(n), 2, False)[0]["spells"] for n in range(80))
        self.assertEqual(got["Cloud Whale"], 0)
        self.assertGreater(got["Slinger"], 0)

    def test_the_levels_of_the_castles_are_written(self):
        around = Counter()
        for row in self.exam["attacks"]:
            ours, theirs = row["own_castle"], row["hidden"]["enemy_castle"]
            for kind, some, hall in (("troop", ours["units"], row["army_hall"]), ("spell", ours["spells"], row["army_hall"]), ("siege", [ours["siege"]] if ours["siege"] else [], row["army_hall"]),
                                     ("troop", theirs["castles"][0]["units"], row["village"]["town_hall"])):
                for one in some:
                    self.assertTrue(1 <= one["level"] <= self.cards.level(kind, one["name"], hall, given=True))
            for one in theirs["castles"][0]["units"]:
                if (top := self.cards.level("troop", one["name"], row["village"]["town_hall"])) > 2:
                    around[one["level"] - top] += 1
        self.assertAlmostEqual(around[0] / sum(around.values()), .6, delta=.05)
        self.assertEqual(set(around), {-2, -1, 0, 1})                       # two above is more than these castles receive

    def test_the_enemy_castle_fits_every_size_it_may_have(self):
        """Full means full, in a late village too, and with troops that this very castle receives."""
        late = 0
        for row in self.exam["attacks"]:
            village, enemy = row["village"], row["hidden"]["enemy_castle"]
            hall, first = village["town_hall"], village.get("progression_range", [village["town_hall"]])[0]
            self.assertEqual([one["level"] for one in enemy["castles"]], [here - 3 for here in range(hall, max(first, 4) - 1, -1)])      # in the invented game, the castle has a level more at each Town Hall
            late += len(enemy["castles"]) > 1
            for one in enemy["castles"]:
                used = self.cards.room("troop", {unit["name"]: unit["count"] for unit in one["units"]})
                self.assertEqual(one["room"], self.cards.halls[one["level"] + 3]["castle"]["units"])
                self.assertEqual(used, {"empty": 0, "half": one["room"] // 2}.get(enemy["kind"], one["room"]))
                self.assertTrue(all(1 <= unit["level"] <= self.cards.level("troop", unit["name"], one["level"] + 3, given=True) for unit in one["units"]))
        self.assertGreater(late, 900)

    def test_the_enemy_castle_is_always_full_in_legend(self):
        """And filling it touches nothing else: outside the league, a third stays empty."""
        halls = {hall: sorted(name for name, one in self.villages.items() if one.town_hall == hall) for hall in P.SHAPE}
        armies = {hall: sorted(army["name"] for army in self.armies if army["town_hall"] == hall) for hall in P.SHAPE}
        after, usual = P.lay_out(2048, halls, armies, "a word"), P.fill_legend
        P.fill_legend = lambda *_: None
        try:
            before = P.lay_out(2048, halls, armies, "a word")
        finally:
            P.fill_legend = usual
        for one, two in zip(before, after):
            self.assertEqual({**one, "enemy_castle": 0}, {**two, "enemy_castle": 0})
            self.assertIn(two["enemy_castle"], P.FULL if two["part"] in P.LEGEND else P.ENEMY_CASTLE)
            if two["part"] not in P.LEGEND or one["enemy_castle"] in P.FULL:
                self.assertEqual(one, two)
        found = Counter(row["enemy_castle"] for row in after if row["part"] in P.LEGEND)
        for name in P.FULL:
            self.assertLessEqual(abs(found[name] / 240 - P.ENEMY_CASTLE[name] / sum(P.ENEMY_CASTLE[one] for one in P.FULL)), .02)
        self.assertAlmostEqual(sum(row["enemy_castle"] == "empty" for row in after if row["part"] not in P.LEGEND) / 1808, 1 / 3, delta=.01)

    def test_the_server_settings_are_sealed_with_the_examination(self):
        path = Path(self.folder.name) / "settings.json"
        path.write_text(json.dumps({"one setting": 12, "another": True}), encoding="utf-8")
        with_them, without = (self.draw("a word", attacks=64, settings=settings)[0] for settings in (M.settings_of(path), None))
        self.assertEqual((with_them["server_settings"], without["server_settings"]), ({"one setting": 12, "another": True}, {}))
        self.assertEqual(with_them["attacks"], without["attacks"])          # the same attacks
        self.assertNotEqual(with_them["digest"], without["digest"])         # but not the same examination
        for wrong in ([1], {}, {"one setting": "twelve"}):
            path.write_text(json.dumps(wrong), encoding="utf-8")
            with self.assertRaises(SystemExit):
                M.settings_of(path)

    def test_the_castle_of_another_army_is_really_another(self):
        alone = [army for n, army in enumerate(self.armies) if n % 3 == 0]      # one army at each Town Hall: no other castle
        rows = self.draw("a word", armies=alone, attacks=512)[0]["attacks"]
        self.assertFalse([row for row in rows if row["own_castle"]["kind"] == "other" and row["army"]["kind"] != "free"])

    def test_the_hand_is_the_same_everywhere(self):
        attack = {"hidden": {"late_ticks": 7, "hand_seed": 12345}}
        free, shut = Hand(attack), Hand(attack)
        aims = [(20 + n, 30) for n in range(200)]
        falls = [free.lands(x, y, lambda x, y: True) for x, y in aims]
        self.assertEqual({(a - x, b - y) for (a, b), (x, y) in zip(falls, aims)}, {(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)})
        self.assertEqual([(a - x, b - y) for (a, b), (x, y) in zip(falls, aims)][:6], HAND)
        self.assertEqual([shut.lands(x, y, lambda x, y: False) for x, y in aims[:50]], aims[:50])
        self.assertEqual([shut.lands(x, y, lambda x, y: True) for x, y in aims[50:]], falls[50:])      # refused tiles moved nothing

    def test_only_one_place_holds_what_is_hidden(self):
        for row in self.exam["attacks"]:
            seen = json.dumps({key: value for key, value in row.items() if key != "hidden"})
            self.assertNotIn("enemy_castle", seen)
            self.assertNotIn("battle_seed", seen)

    def test_a_changed_file_is_refused(self):
        path = Path(self.folder.name) / "exam.json"
        path.write_text(json.dumps(self.exam), encoding="utf-8")
        M.read(path)
        path.write_text(json.dumps({**self.exam, "attacks": self.exam["attacks"][1:]}), encoding="utf-8")
        with self.assertRaises(SystemExit):
            M.read(path)

    def test_every_attack_must_be_in_the_results(self):
        path = Path(self.folder.name) / "one.jsonl"
        rows = [json.dumps(row) for row in D.play(self.exam, .6, "one")]
        from_one = [json.dumps({**json.loads(row), "number": json.loads(row)["number"] + 1}) for row in rows]
        for wrong in (rows[1:], [*rows, rows[0]], from_one, [*rows, json.dumps({"number": 5000, "stars": 0, "destruction": 0})]):
            path.write_text("\n".join(wrong), encoding="utf-8")
            with self.assertRaises(SystemExit):
                S.results(path, self.exam)

    def test_the_margin(self):
        rows = [{"village": {"group": str(n // 2)}} for n in range(736)]      # two attacks a village
        self.assertAlmostEqual(S.margin(rows, alike=.17), 1.96 * 52.5 / 736 ** .5 * 1.17 ** .5, 6)
        same = {row["number"]: (True, 3, 100) for row in self.exam["attacks"]}
        gap, low, high = S.difference(self.exam["attacks"], same, same, 50)
        villages = len({row["village"]["group"] for row in self.exam["attacks"]})
        self.assertEqual((gap, low, high), (0, -300 / villages, 300 / villages))      # never seen is not impossible
        self.assertEqual(S.rate(self.exam["attacks"], same, 50)[:3], (100, 100 - 300 / villages, 100))


if __name__ == "__main__":
    unittest.main()
