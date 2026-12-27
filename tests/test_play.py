"""How an examination is played: what the player sees, what its hand can do, and what happens when something breaks.      python -m unittest discover -s tests

Everything runs on an invented engine. With the real one's tools at hand (CLASH_BATTLE_ENGINE, a prepared copy of clash-battle-engine), the last tests also go
through them, with the same invented battles behind: still nothing of the game is played.
"""

import copy
import io
import json
import os
import random
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "players")]

import make_exam as M
import nothing
import play_exam as X
import simple
from exam import cards as C, demo as D, lanes, layouts as L, pretend, referee as R
from exam.hand import Hand

FLAT = pretend.TRAPS


def quiet(work, *args, **more):
    with redirect_stdout(io.StringIO()) as said:
        work(*args, **more)
    return said.getvalue()


class Play(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.here = Path(cls.folder.name)
        cls.villages, armies, cards = D.world(cls.here)
        cls.exam, _ = M.make(L.read_all(cls.villages)[0], armies, C.Cards(cards), "a word for the tests", 64, say=lambda *_: None)
        cls.engine, cls.options = pretend.Engine(cls.villages), {"pretend": True, "villages": str(cls.villages)}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def fight(self, attack, play):
        ready = self.engine.prepare(attack)
        with self.engine.battle(ready) as session:
            fight = R.Fight(ready, session, attack)
            return fight, fight.run(play)

    def attack(self, **asked):
        """An attack of the examination, with something changed in it."""
        attack = copy.deepcopy(next(row for row in self.exam["attacks"] if row["army_hall"] >= 14 and row["own_castle"]["siege"] and row["part"] == "same"))
        for path, value in asked.items():
            place, last = attack, path.split("__")
            for key in last[:-1]:
                place = place[key]
            place[last[-1]] = value
        return attack

    def file(self, name, player="simple.py", lanes_=1, exam=None, engine=None):
        out = self.here / name
        said = []
        X.play(exam or self.exam, ROOT / "players" / player, engine or self.options, out, lanes_, say=said.append)
        return out.read_text(encoding="utf-8").splitlines(), "\n".join(said)

    # ---- the two examples --------------------------------------------------------------------------------------------
    def test_doing_nothing_gives_nothing_and_the_simple_player_wins_sometimes(self):
        zero = [self.fight(attack, nothing.play)[1] for attack in self.exam["attacks"][:6]]
        self.assertEqual({(row["stars"], row["destruction"], row["placed"], row["seconds"]) for row in zero}, {(0, 0, 0, 180.0)})
        stars = [self.fight(attack, simple.play)[1]["stars"] for attack in self.exam["attacks"]]
        self.assertGreater(stars.count(3), 10)
        self.assertLess(stars.count(3), 60)

    # ---- what the player sees ----------------------------------------------------------------------------------------
    def test_the_player_never_sees_what_a_person_does_not(self):
        attack, looks = self.attack(), []
        objects = json.loads((self.villages / f"{attack['village']['name']}.json").read_text(encoding="utf-8"))["objects"]
        pits = {(one["x"], one["y"]) for one in objects if one["data"] == pretend.HIDDEN}
        self.assertTrue(pits and any(one["data"] >= FLAT for one in objects))

        def play(seen):
            looks.append(copy.deepcopy({key: value for key, value in seen.items() if key != "memory"}))
            return simple.play(seen)
        self.fight(attack, play)
        first = looks[0]
        self.assertEqual(len(first["buildings"]), sum(one["data"] < FLAT and one["data"] != pretend.HIDDEN for one in objects))
        self.assertFalse(pits & {(one["x"], one["y"]) for one in first["buildings"]})
        for look in looks:                                              # a pit is there once it was hit, never before
            for one in look["buildings"]:
                if (one["x"], one["y"]) in pits:
                    self.assertLess(one["hp"], one["max_hp"])
        numbers = sorted(one["id"] for one in first["buildings"])
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))     # no gap where something hides
        text = json.dumps(looks)
        for secret in (attack["village"]["name"], attack["village"]["group"], '"hidden"', '"trap', "enemy_castle", "hand_seed", str(attack["hidden"]["battle_seed"]), str(attack["hidden"]["hand_seed"]), '"number"'):
            self.assertNotIn(secret, text)
        self.assertEqual(set(first), {"time", "time_left", "stars", "destruction", "town_hall", "my_town_hall", "legend", "buildings", "open", "cards", "troops", "spells", "refused", "seed"})
        self.assertFalse(first["troops"])                               # the enemy castle keeps its troops until somebody comes close

    def test_the_manual_describes_everything_the_player_sees(self):
        seen = []
        attack = self.attack()
        self.assertTrue(any(hero["pet"] for hero in attack["army"]["heroes"]))
        self.fight(attack, lambda look: seen.append(look) or simple.play(look))
        hero = next(card for card in seen[0]["cards"] if card["kind"] == "hero" and card["pet"])
        self.assertEqual((len(hero["gear"]), set(hero["gear"][0])), (2, {"name", "level"}))
        self.assertLess({"ground", "air_ground"}, {one["mode"] for one in seen[0]["buildings"]})      # the invented game shows every word of the manual
        self.assertTrue(all("supercharge" in one for one in seen[0]["buildings"]))
        last = next(look for look in reversed(seen) if look["troops"] and look["cards"])
        words = {*last, *(key for part in ("buildings", "cards", "troops") for one in last[part] for key in one)}
        for page in ("player.md", "player.fr.md"):
            told = set(re.findall(r"`([a-z_]+)`", (ROOT / "docs" / page).read_text(encoding="utf-8")))
            self.assertLessEqual(words, told, page)

    def test_what_the_player_does_to_its_view_changes_nothing(self):
        def spoil(seen):
            orders = simple.play(seen)
            for part in ("buildings", "cards", "troops", "spells"):
                for one in seen[part]:
                    one.clear()
                seen[part].clear()
            return orders
        attack = self.attack()
        same = lambda row: {key: value for key, value in row.items() if key != "thinking"}      # noqa: E731
        self.assertEqual(same(self.fight(attack, spoil)[1]), same(self.fight(attack, simple.play)[1]))

    # ---- the hand ----------------------------------------------------------------------------------------------------
    def commands(self, attack, play):
        """[(tick, tile, command)] sent to the engine."""
        ready, sent = self.engine.prepare(attack), []
        with self.engine.battle(ready) as session:
            step = session.live_step

            def watched(target, commands=(), **more):
                sent.extend((session.tick, (one["c"]["x"] // 512, one["c"]["y"] // 512), one) for one in commands)
                return step(target, commands, **more)
            session.live_step = watched
            row = R.Fight(ready, session, attack).run(play)
        return sent, row, ready

    def test_one_finger_late_and_a_little_clumsy(self):
        attack = self.attack(hidden__late_ticks=37)
        two = [row["name"] for row in attack["army"]["units"] if row["count"] > 1][:2]
        aimed = []

        def play(seen):
            if seen["memory"].get("done"):
                return None
            seen["memory"]["done"] = True
            tiles = [(x, y) for y in range(1, 49) for x in range(1, 49) if all(seen["open"][b][a] for a in (x - 1, x, x + 1) for b in (y - 1, y, y + 1))]
            aimed.extend([(two[0], *tiles[0]), (two[0], *tiles[5]), (two[1], *tiles[50]), (two[1], *tiles[60])])
            return aimed
        sent, row, _ = self.commands(attack, play)
        ticks = [tick for tick, _, _ in sent]
        self.assertEqual(ticks[0], 37)                                  # not before the late start
        self.assertEqual([later - sooner for sooner, later in zip(ticks, ticks[1:])], [R.TAP, R.SWITCH, R.TAP])      # 0.16 s, or 0.24 s to take another card
        hand = Hand(attack)
        self.assertEqual([tile for _, tile, _ in sent], [hand.lands(x, y, lambda *_: True) for _, x, y in aimed])
        self.assertEqual(row["placed"], 4)

    def test_a_look_every_third_of_a_second(self):
        times = []
        self.fight(self.attack(), lambda seen: times.append(seen["time"]))
        self.assertLessEqual(len(times), 563)
        self.assertTrue(all(.31 < later - sooner < .33 for sooner, later in zip(times, times[1:-1])))

    def test_a_refused_order_is_told_and_costs_no_card(self):
        attack, told, left = self.attack(), [], []
        name, hero = attack["army"]["units"][0]["name"], attack["army"]["heroes"][0]["name"]

        def play(seen):
            told.extend(seen["refused"])
            left.append(next(card["left"] for card in seen["cards"] if card["name"] == name))
            if len(left) > 1:
                return None
            house = seen["buildings"][0]
            return [("No Such Card", 1, 1), (name, house["x"], house["y"]), (name, 60, 2), (name, -1, 2), (hero,), (name,)]
        _, row = self.fight(attack, play)
        self.assertEqual([one["why"] for one in told], ["no such card", "it cannot land there", "it cannot land there", "it cannot land there", "no power to use now", "no power to use now"])
        self.assertEqual((row["refused"], row["placed"], left[0]), (6, 0, left[-1]))
        self.assertEqual(row["refusals"][f"it cannot land there: {name}"], 3)
        self.assertLess(len(row["refusals"]), 4)

    def test_no_card_is_played_twice(self):
        attack = self.attack()
        spell = attack["army"]["spells"][0]
        given = sum(row["count"] for row in attack["own_castle"]["spells"] if row["name"] == spell["name"])
        _, row = self.fight(attack, lambda seen: [(spell["name"], 25, 25)] * 60 if not seen["memory"].setdefault("once", seen["time"]) < seen["time"] else None)
        self.assertEqual((row["placed"], row["refused"]), (spell["count"] + given, 60 - spell["count"] - given))      # the camp's and the castle's, one card

    def test_powers_machine_and_castle(self):
        attack = self.attack()
        machine, hero = attack["own_castle"]["siege"]["name"], attack["army"]["heroes"][0]["name"]
        carried = sum(row["count"] for row in attack["own_castle"]["units"])
        mine, powers = [], []

        def play(seen):
            here = [troop for troop in seen["troops"] if troop["mine"]]
            mine.append(len(here))
            powers.append({card["name"]: card["power"] for card in seen["cards"]})
            tile = next((x, y) for y, row in enumerate(seen["open"]) for x, free in enumerate(row) if free)
            return {0: [(machine, *tile), (hero, *tile)], 3: [(machine,), (hero,)], 4: [(machine,), (hero,)]}.get(len(mine) - 1)
        fight, row = self.fight(attack, play)
        self.assertEqual((powers[0][machine], powers[1][machine], powers[1][hero], powers[4][machine], powers[4][hero]), (False, True, True, False, False))
        self.assertEqual((mine[1], mine[4]), (2, 1 + carried))          # the machine is gone, its troops are there
        self.assertEqual((row["placed"], row["refused"]), (2, 2))       # a power is used once

        attack = self.attack(own_castle__siege=None)                    # without a machine, the castle is a card of its own
        cards = {card["name"]: card for card in self.engine.prepare(attack).cards}
        self.assertEqual(sum(row["count"] for row in cards["Clan Castle"]["carries"]), carried)
        count = []
        self.fight(attack, lambda seen: count.append(sum(troop["mine"] for troop in seen["troops"])) or ([("Clan Castle", 0, 0)] if len(count) == 1 else None))
        self.assertEqual(count[1], carried)

    def test_a_hero_is_there_even_when_the_engine_denies_it(self):
        """The engine of the game compares tiles: a hero that moved at once is denied. Seen on 27 of the 48 attacks of the first real trial."""
        attack, denied = self.attack(), []
        heroes = [hero["name"] for hero in attack["army"]["heroes"]]

        class Watched(pretend.Battle):
            def live_step(self, target, commands=(), **asked):
                out = super().live_step(target, commands, **asked)
                denied.extend(command["c"]["d"] for command, told in zip(commands, out.get("commandApplied", ())) if told is False)
                return out

        def play(seen):
            tile = next((x, y) for y, row in enumerate(seen["open"]) for x, free in enumerate(row) if free)
            return [(hero, *tile) for hero in heroes] if not seen["memory"].setdefault("once", seen["time"]) < seen["time"] else None
        ready = self.engine.prepare(attack)
        fight = R.Fight(ready, Watched(ready.document), attack)
        row = fight.run(play)
        self.assertTrue(denied)                                         # otherwise this test shows nothing
        self.assertEqual((row["placed"], row["refused"]), (len(heroes), 0))
        self.assertTrue(all(fight.cards[hero]["left"] == 0 for hero in heroes))

        class Empty(pretend.Battle):                                    # and one who really is not there stays refused, his card kept
            def order(self, command):
                return False if command["c"].get("d", 0) >= pretend.HEROES else super().order(command)
        row = R.Fight(ready, Empty(ready.document), attack).run(play)
        self.assertEqual((row["placed"], row["refused"]), (0, len(heroes)))

    def test_a_hero_that_fell_has_no_power_left(self):
        attack, powers, alive = self.attack(), [], []
        hero = attack["army"]["heroes"][0]["name"]

        def play(seen):
            alive.append(any(troop["mine"] and troop["name"] == hero for troop in seen["troops"]))
            powers.append(next(card["power"] for card in seen["cards"] if card["name"] == hero))
            if len(alive) == 1:
                return [(hero, *next((x, y) for y, row in enumerate(seen["open"]) for x, free in enumerate(row) if free))]
            return [(hero,)] if len(alive) > 2 and not alive[-1] else []
        fight, row = self.fight(attack, play)
        self.assertEqual(powers[1:], alive[1:])                         # as long as he stands
        self.assertFalse(alive[-1])
        self.assertGreater(row["refused"], 0)
        self.assertEqual(set(row["refusals"]), {f"no power to use now: {hero}"})

    def test_an_endless_answer_is_cut(self):
        import itertools
        attack = self.attack()
        name = attack["army"]["units"][0]["name"]
        looks = []
        _, row = self.fight(attack, lambda seen: looks.append(seen["refused"]) or (itertools.repeat((name, 60, 60)) if len(looks) == 1 else None))
        self.assertEqual((len(looks[1]), looks[1][-1]["why"]), (R.MOST + 1, "more than 100 orders in one answer"))

    def test_recalled_troops_come_back_as_a_card(self):
        attack = self.attack()
        attack["army"]["spells"] = [{"id": pretend.RECALL, "name": R.RECALL, "count": 1}]
        attack["own_castle"]["spells"] = []
        troop = attack["army"]["units"][0]
        seen_cards, mine = [], []

        def play(seen):
            seen_cards.append([card["name"] for card in seen["cards"] if card["kind"] == "recall"])
            here = [one for one in seen["troops"] if one["mine"]]
            mine.append(len(here))
            number = len(mine)
            if number == 1:
                return [(troop["name"], 0, 0)] * 2
            if number == 3:
                return (R.RECALL, here[0]["x"], here[0]["y"])           # one order alone, and tiles with decimals
            return (seen_cards[-1][0], 0, 49) if number == 6 else None
        _, row = self.fight(attack, play)
        self.assertEqual((mine[2], mine[3], mine[6]), (2, 0, 2))
        self.assertEqual((seen_cards[2], seen_cards[4], seen_cards[7]), ([], ["Recalled troops 1"], []))
        self.assertEqual(row["placed"], 4)

    # ---- when something breaks ---------------------------------------------------------------------------------------
    def test_a_player_that_breaks_down_keeps_what_it_had(self):
        attack = next(row for row in self.exam["attacks"] if self.fight(row, simple.play)[1]["stars"] == 3)

        def breaks(how):
            def play(seen):
                if seen["time"] > 30:
                    how()
                return simple.play(seen)
            return self.fight(attack, play)[1]
        import asyncio

        def cancelled():
            raise asyncio.CancelledError
        for how, said in ((lambda: 1 / 0, "ZeroDivisionError"), (sys.exit, "SystemExit"), (cancelled, "CancelledError")):
            row = breaks(how)
            self.assertIn(said, row["error"])
            self.assertRegex(row["error"], r"\(test_play\.py, line \d+\)$")      # where, in the player's own file
            self.assertGreater(row["destruction"], 0)
        for answer in ([5], [("Kite", 1)], [(3, 4, 5)], 7, [("Kite", "a", 2)], [("Kite", float("nan"), 2)], [None], {"card": "Kite"}, [("Kite", None, 2)]):
            self.assertRegex(self.fight(attack, lambda seen: answer)[1]["error"], "an order is|a list of orders", answer)

    def test_an_attack_the_engine_fails_is_played_again(self):
        class Dies(pretend.Battle):
            def live_step(self, *args, **more):
                if self.tick > 500:
                    raise OSError("the engine stopped")
                return super().live_step(*args, **more)
        with mock.patch.object(pretend, "Battle", Dies), self.assertRaises(R.EngineFailure):
            self.fight(self.attack(), simple.play)                      # never taken for a mistake of the player

    # ---- the file of results -----------------------------------------------------------------------------------------
    def test_the_same_scores_whatever_is_cut_and_however_many_at_once(self):
        plain = lambda lines: sorted((row["number"], row["stars"], row["destruction"], row["seconds"]) for row in map(json.loads, lines[1:]))      # noqa: E731
        whole, said = self.file("whole.jsonl")
        self.assertEqual(len(whole), 65)
        self.assertNotIn("star", said)                                  # nothing is told before the end
        cut = self.here / "cut.jsonl"
        cut.write_bytes(("\n".join(whole[:20]) + "\n" + whole[20][:9]).encode())      # stopped in the middle of a line
        again, said = self.file("cut.jsonl", lanes_=2)
        self.assertIn("19 attacks already played, 45 to play", said)
        self.assertEqual(again[:20], whole[:20])
        self.assertEqual(plain(again), plain(whole))
        self.assertIn("mean stars", M.score(self.exam, cut))
        self.assertIn("+0.0", M.compare(self.exam, cut, self.here / "whole.jsonl"))

    def test_nothing_is_mixed_in_one_file(self):
        self.file("mine.jsonl", "nothing.py")
        with self.assertRaisesRegex(SystemExit, "another player"):
            self.file("mine.jsonl", "simple.py")
        other = {**self.exam, "digest": "another one"}
        with self.assertRaisesRegex(SystemExit, "another examination"):
            self.file("mine.jsonl", "nothing.py", exam=other)
        with self.assertRaisesRegex(SystemExit, "another examination"):
            M.score(other, self.here / "mine.jsonl")
        with open(self.here / "mine.jsonl", "ab+") as held:
            X.alone(held)
            with self.assertRaisesRegex(SystemExit, "another program"):
                self.file("mine.jsonl", "nothing.py")
        lines = (self.here / "mine.jsonl").read_text(encoding="utf-8").splitlines()
        (self.here / "other.jsonl").write_text("\n".join([json.dumps({**json.loads(lines[0]), "version": "2"}), *lines[1:]]), encoding="utf-8")
        self.assertIn("not the same engine", M.compare(self.exam, self.here / "mine.jsonl", self.here / "other.jsonl"))

    def test_a_file_that_is_not_ours_is_never_touched(self):
        for name, text in (("exam-copy.json", json.dumps(self.exam)), ("mine.py", "def play(seen):\n    return []  # no line end"), ("notes.txt", "x"), ("byhand.jsonl", '{"number": 0, "stars": 3, "destruction": 100}\n')):
            file = self.here / name
            file.write_text(text, encoding="utf-8")
            before = file.read_bytes()
            with self.assertRaisesRegex(SystemExit, "Nothing was touched"):
                self.file(name)
            self.assertEqual(file.read_bytes(), before, name)
        whole, _ = self.file("first.jsonl", "nothing.py", exam={**self.exam, "attacks": self.exam["attacks"][:2]})
        (self.here / "first.jsonl").write_text(whole[0][:30], encoding="utf-8")      # cut in the very first line: begun again
        self.assertEqual(self.file("first.jsonl", "nothing.py", exam={**self.exam, "attacks": self.exam["attacks"][:2]})[0], whole)

    def test_strange_letters_break_nothing(self):
        (self.here / "strange.py").write_text("def play(seen):\n    if seen['time'] > 1:\n        raise ValueError('a\\u2028b\\ud800c\\n')\n    return [('\\u2028\\ud800', 1, 1)]\n", encoding="utf-8")
        some = {**self.exam, "attacks": self.exam["attacks"][:2]}
        said = []
        X.play(some, self.here / "strange.py", self.options, self.here / "strange.jsonl", say=said.append)
        self.assertEqual(len("\n".join(said).encode("utf-8").decode().splitlines()), len(said))      # each on its line, on any screen
        self.assertIn("ValueError", said[-1])
        self.assertIn("mean stars", M.score(some, self.here / "strange.jsonl"))

    def test_the_same_player_does_the_same_thing_in_every_program(self):
        """The order of a set changes from one Python program to the next, unless somebody sees to it."""
        (self.here / "sets.py").write_text("def play(seen):\n    names = {card['name'] for card in seen['cards'] if card['left'] and card['kind'] == 'troop'}\n    return [(name, 0, 0) for name in names][:3]\n", encoding="utf-8")
        some, seen = {**self.exam, "attacks": self.exam["attacks"][:6]}, []
        for number in range(3):
            X.play(some, self.here / "sets.py", self.options, self.here / f"sets{number}.jsonl", say=lambda *_: None)
            seen.append([(row["stars"], row["destruction"], row["seconds"]) for row in X.rows_of((self.here / f"sets{number}.jsonl").read_bytes())[1:]])
        self.assertTrue(seen[0] == seen[1] == seen[2])

    def test_a_player_that_ends_its_own_program_is_named(self):
        (self.here / "quits.py").write_text("import os\ndef play(seen):\n    os._exit(0)\n", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "failed 3 times.*your player did not come back"):
            X.play(self.exam, self.here / "quits.py", self.options, self.here / "quits.jsonl", say=lambda *_: None)

    def test_a_player_that_says_nothing_more_does_not_hold_everything(self):
        (self.here / "asleep.py").write_text("import time\ndef play(seen):\n    time.sleep(3600)\n", encoding="utf-8")
        with mock.patch.object(lanes, "SILENCE", 3), self.assertRaisesRegex(SystemExit, "failed 3 times.*your player did not come back, no sign of life"):
            X.play(self.exam, self.here / "asleep.py", self.options, self.here / "asleep.jsonl", say=lambda *_: None)

    def test_a_player_that_never_works_is_told_at_once(self):
        (self.here / "broken.py").write_text("def play(seen):\n    return seen['nothing like that']\n", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "first three attacks"):
            X.play(self.exam, self.here / "broken.py", self.options, self.here / "broken.jsonl", say=lambda *_: None)
        (self.here / "empty.py").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "function play"):
            X.play(self.exam, self.here / "empty.py", self.options, self.here / "empty.jsonl", say=lambda *_: None)

    def test_the_weights_are_part_of_the_player(self):
        (self.here / "net.py").write_text("FILES = ['weights.bin']\ndef play(seen):\n    return []\n", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "no such file"):
            lanes.fingerprint(self.here / "net.py")
        (self.here / "weights.bin").write_bytes(b"one")
        one = lanes.fingerprint(self.here / "net.py")
        (self.here / "weights.bin").write_bytes(b"two")
        self.assertNotEqual(one, lanes.fingerprint(self.here / "net.py"))
        folder = self.here / "several"                                  # the files it imports count too, without being named
        folder.mkdir()
        (folder / "main_player.py").write_text("from __future__ import annotations\nfrom dataclasses import dataclass\nimport main_helper\n@dataclass\nclass Two:\n    one: int = 1\ndef play(seen):\n    return []\n", encoding="utf-8")
        (folder / "main_helper.py").write_text("import main_table\n", encoding="utf-8")
        (folder / "main_table.py").write_text("A = 1\n", encoding="utf-8")
        self.assertEqual(set(lanes.parts(folder / "main_player.py")), {"main_player.py", "main_helper.py", "main_table.py"})
        one = lanes.fingerprint(folder / "main_player.py")
        (folder / "main_table.py").write_text("A = 2\n", encoding="utf-8")
        self.assertNotEqual(one, lanes.fingerprint(folder / "main_player.py"))

    def test_each_opening_is_written_down_once(self):
        path, out, book = self.here / "exam.json", self.here / "opened.jsonl", self.here / "exam.openings.txt"
        some = {**self.exam, "attacks": self.exam["attacks"][:2]}
        for again in (False, True):
            if again:                                                   # one attack is taken away: the program goes on, and opens nothing
                out.write_text("".join(out.read_text(encoding="utf-8").splitlines(True)[:2]), encoding="utf-8")
            quiet(X.play, some, ROOT / "players/nothing.py", self.options, out, say=lambda *_: None, opened=X.written_down(path, out))
            self.assertEqual(len(book.read_text(encoding="utf-8").splitlines()), 1)
        quiet(X.play, some, ROOT / "players/nothing.py", self.options, self.here / "opened2.jsonl", say=lambda *_: None, opened=X.written_down(path, self.here / "opened2.jsonl"))
        self.assertEqual(len(book.read_text(encoding="utf-8").splitlines()), 2)
        out.unlink()                                                    # results thrown away, and everything played again: that is another opening
        quiet(X.play, some, ROOT / "players/nothing.py", self.options, out, say=lambda *_: None, opened=X.written_down(path, out))
        self.assertEqual(len(book.read_text(encoding="utf-8").splitlines()), 3)

    def test_the_demonstration_runs(self):
        said = quiet(X.demo, attacks=24, lanes=2)
        for word in ("INVENTED GAME", "Standard", "Legend", "told apart", "simple", "nothing"):
            self.assertIn(word, said)

    def test_the_program_has_no_way_to_call_anybody(self):
        for path in [*ROOT.glob("*.py"), *(ROOT / "exam").glob("*.py"), *(ROOT / "players").glob("*.py")]:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?m)^\s*(import|from) (socket|urllib|http|ssl|requests|ftplib|smtplib)\b", path.name)


@unittest.skipUnless(os.environ.get("CLASH_BATTLE_ENGINE"), "CLASH_BATTLE_ENGINE: a prepared copy of clash-battle-engine")
class RealTools(unittest.TestCase):
    """The preparation, the client and the orders of clash-battle-engine. The battles behind are invented: no engine of the game is started."""

    @classmethod
    def setUpClass(cls):
        from exam.engine import Engine
        cls.engine_folder = Path(os.environ["CLASH_BATTLE_ENGINE"]).resolve()
        cls.folder = tempfile.TemporaryDirectory()
        cls.here, cls.villages = Path(cls.folder.name), cls.engine_folder / "examples/villages"
        cls.tools = Engine(cls.engine_folder, cls.villages, battles=False)
        cards = C.Cards(C.from_database(cls.tools.database))
        layouts, _ = L.read_all(cls.villages, cards.names)
        for path in cls.villages.glob("*.json"):
            if path.stem in layouts:
                layouts[path.stem].path = path
        from exam import armies as A
        armies = [dict(A.free(hall, cards, random.Random(f"tests:{hall}:{n}")), name=f"army {n}") for hall in range(4, 20) for n in range(3)]
        cls.cards, cls.exam = cards, M.make(layouts, armies, cards, "a word for the tests", 48, closed=0, say=lambda *_: None)[0]
        cls.worker = [sys.executable, "-B", str(ROOT / "tests/pretend_worker.py")]
        cls.options = {"folder": str(cls.engine_folder), "villages": str(cls.villages), "seals": cls.exam["villages"]}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_every_attack_becomes_the_battle_the_file_describes(self):
        for attack in self.exam["attacks"]:
            ready = self.tools.prepare(attack, {"SomeSetting": 3})
            document, cards = ready.document, {(card["kind"], card["name"]): card for card in ready.cards}
            self.assertEqual((document["timestamp"], document["end_tick"], document["globals"]["KillSwitches"]["SomeSetting"]), (attack["hidden"]["battle_seed"], 11_250, 3))
            self.assertEqual((ready.town_hall, document["defender"]["town_hall_lvl"] + 1, document["attacker"]["town_hall_lvl"] + 1), (attack["village"]["town_hall"], attack["village"]["town_hall"], attack["army_hall"]))
            self.assertEqual({name: card["left"] for (kind, name), card in cards.items() if kind == "troop"}, {row["name"]: row["count"] for row in attack["army"]["units"]})
            spells = {}
            for row in (*attack["army"]["spells"], *attack["own_castle"]["spells"]):
                spells[row["name"]] = spells.get(row["name"], 0) + row["count"]
            self.assertEqual({name: card["left"] for (kind, name), card in cards.items() if kind == "spell"}, spells)
            self.assertEqual({name for kind, name in cards if kind == "hero"}, {row["name"] for row in attack["army"]["heroes"]})
            machine, inside = attack["own_castle"]["siege"], sorted((row["name"], row["count"], row["level"]) for row in attack["own_castle"]["units"])
            carried = [card for card in ready.cards if card["kind"] in ("siege", "castle")]
            self.assertEqual([(card["kind"], sorted((row["name"], row["count"], row["level"]) for row in card["carries"])) for card in carried], [("siege", inside)] if machine else [("castle", inside)] if inside else [])
            if machine:
                self.assertEqual((carried[0]["name"], carried[0]["level"]), (machine["name"], machine["level"]))
            room = document["defender"]["castle_lvl"] + 1
            theirs = next(row for row in attack["hidden"]["enemy_castle"]["castles"] if row["level"] == room)
            self.assertEqual(sorted((row["id"], row["cnt"]) for row in document["defender"]["alliance_units"]), sorted((row["id"], row["count"]) for row in theirs["units"]))
            self.assertEqual("battleModifier" in document, attack["battle_modifier"] is not None)
            if warden := next((hero["mode"] for hero in attack["army"]["heroes"] if hero.get("mode")), None):
                self.assertEqual(bool(document["attacker"]["hero_modes"]), warden == "air")
            self.assertTrue(all("Tesla" in row["name"] for row in ready.board if row["hidden"]))
            self.assertFalse({"trap", "castle"} & {str(row["mode"]) for row in ready.board})
            scene = self.tools.village(attack["village"])[1]
            free = self.tools.t["attack_plan"].deployable
            self.assertTrue(all(ready.open[y][x] == free(scene, x + .5, y + .5) for x in range(50) for y in range(50)))      # the zone of clash-battle-engine

    def test_the_three_forms_of_a_village_give_the_same_battle(self):
        name = next(row["village"]["name"] for row in self.exam["attacks"] if row["village"]["town_hall"] == 12)
        attack = next(row for row in self.exam["attacks"] if row["village"]["name"] == name)
        objects = [(one["data"]["global_id"], one["x"], one["y"]) for one in json.loads((self.villages / f"{name}.json").read_text(encoding="utf-8"))["village"]["layout"]["objects"]]
        forms = {"plain": {"town_hall": 12, "objects": [{"data": number, "x": x, "y": y} for number, x, y in objects]},
                 "drawn": {"format": "clash-playground-village", "version": 1, "kind": "home", "boards": [{"id": "home", "items": [{"key": self.tools.standing[number], "x": x - 3, "y": y - 3, "level": 1} for number, x, y in objects]}]}}
        places = lambda engine: sorted((row["name"], row["level"], row["x"], row["y"]) for row in engine.prepare(attack).board)      # noqa: E731
        usual = places(self.tools)
        from exam.engine import Engine
        for form, data in forms.items():
            folder = self.here / form
            folder.mkdir()
            (folder / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(places(Engine(self.engine_folder, folder, battles=False)), usual, form)
            self.assertEqual(L.read(folder / f"{name}.json", self.cards.names).places[0], L.read(self.villages / f"{name}.json").places[0], form)

    def test_squads_small_town_halls_and_recalled_troops(self):
        """What the armies drawn above never hold."""
        from exam import armies as A
        big = copy.deepcopy(next(row for row in self.exam["attacks"] if row["army_hall"] >= 17))
        squad = next(card for card in self.cards.cards.values() if card.get("squad") and card["hall"] <= big["army_hall"])
        big["army"]["units"].append({"id": squad["id"], "name": squad["name"], "count": 2})
        for upgrades in ({"mode": "full"}, {"mode": "progress", "method": "uniform", "percent": 40, "seed": 5}):
            big["army"]["upgrades"] = upgrades
            ready = self.tools.prepare(big)
            card = next(card for card in ready.cards if card["name"] == squad["name"])
            self.assertEqual((card["kind"], card["left"], ready.place(card, 7, 3, 4)["c"]["d"]), ("troop", 2, squad["id"]))
        command = ready.redeploy({"index": 1, "donated": False}, 9, 2, 3)["c"]
        self.assertEqual((command["i"], command["x"] // 512, command["y"] // 512, command["base"]["t"]), (1, 2, 3, 9))
        small = copy.deepcopy(next(row for row in self.exam["attacks"] if row["village"]["town_hall"] == 7))
        for hall in range(4, 8):
            army = A.free(hall, self.cards, random.Random(hall))
            small.update(army_hall=hall, own_castle={"units": [], "spells": [], "siege": None})
            small["army"] = {"units": [{"id": self.cards["troop", name]["id"], "name": name, "count": count} for name, count in army["units"].items()],
                             "spells": [{"id": self.cards["spell", name]["id"], "name": name, "count": count} for name, count in army["spells"].items()],
                             "heroes": army["heroes"], "upgrades": {"mode": "progress", "method": "random", "percent": 60, "seed": 1}}
            heroes = [card for card in self.tools.prepare(small).cards if card["kind"] == "hero"]
            self.assertTrue(all(len(card["gear"]) == 2 and card["level"] >= 1 for card in heroes), hall)

    def test_everybody_on_the_field_has_a_name(self):
        names = self.tools.names
        self.assertEqual((names[73_000_004], names[73_000_005], names[28_000_004]), ("Phoenix", "Phoenix Egg", "Royal Champion"))
        pets = self.tools.library.groups["pets"].values()
        self.assertTrue(all(names[pet["nativeId"]] == pet["name"] for pet in pets))

    def test_names_that_clash_are_told(self):
        (self.here / "clashes.py").write_text("import armies\ndef play(seen):\n    return []\n", encoding="utf-8")
        (self.here / "armies.py").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "your player imports armies.py"):
            X.play(self.exam, self.here / "clashes.py", {**self.options, "worker_command": self.worker}, self.here / "clashes.jsonl", say=lambda *_: None)

    def test_ready_names_every_attack_that_cannot_be_prepared(self):
        bad = copy.deepcopy(self.exam)
        for number in (2, 5):
            bad["attacks"][number]["village"]["name"] = "nowhere"
        done, failed = [], []
        with lanes.Lanes(2, None, {**self.options, "battles": False}) as crew:
            crew.play(bad["attacks"][:8], lambda number, row: done.append(number), lambda number, why: failed.append((number, why)))
        self.assertEqual((sorted(done), sorted(number for number, _ in failed)), ([0, 1, 3, 4, 6, 7], [2, 5]))
        self.assertIn("not in the folder", failed[0][1])

    def test_line_ends_do_not_change_a_village(self):
        file, other = self.villages / f"{self.exam['attacks'][0]['village']['name']}.json", self.here / "other.json"
        lines = file.read_bytes().replace(b"\r\n", b"\n") + b"\n"
        file_seal = []
        for data in (lines, lines.replace(b"\n", b"\r\n")):
            other.write_bytes(data)
            file_seal.append(L.seal(other))
        self.assertEqual(*file_seal)

    def test_a_changed_village_is_refused(self):
        with mock.patch.dict(self.tools.seals, {name: "0" * 64 for name in self.exam["villages"]}), self.assertRaisesRegex(SystemExit, "is not the file"):
            self.tools.prepare(self.exam["attacks"][0])

    def test_the_whole_way_even_with_an_engine_that_dies(self):
        plain = lambda path: sorted((row["number"], row["stars"], row["destruction"], row["seconds"], row["refused"]) for row in map(json.loads, path.read_text(encoding="utf-8").splitlines()[1:]))      # noqa: E731
        exam = {**self.exam, "attacks": self.exam["attacks"][:12]}
        for name, more in (("whole", []), ("dying", ["900"])):
            X.play(exam, ROOT / "players/simple.py", {**self.options, "worker_command": [*self.worker, *more]}, self.here / f"{name}.jsonl", 2, say=lambda *_: None)
        self.assertEqual(plain(self.here / "whole.jsonl"), plain(self.here / "dying.jsonl"))
        self.assertTrue(any('"again"' in line for line in (self.here / "dying.jsonl").read_text(encoding="utf-8").splitlines()))
        self.assertFalse(any('"again"' in line for line in (self.here / "whole.jsonl").read_text(encoding="utf-8").splitlines()))


if __name__ == "__main__":
    unittest.main()
