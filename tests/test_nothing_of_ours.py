"""The program holds nothing of our own examination, and cannot find it again.      python -m unittest discover -s tests

Our examination stays private, and the program that draws one is public. These tests show that the second says nothing about the first: everything it draws
comes from the files you give and from a word only you have.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "checks")]

import check_release as K
import make_exam as M
from exam import cards as C, demo as D, layouts as L

# Runs a command of the program and writes down every file it opens and every connection or program it starts.
WATCH = """
import json, os, runpy, sys
seen, out = [], sys.argv.pop(1)
sys.addaudithook(lambda event, args: seen.append([event, str(args[0]) if event == "open" else ""]) if event == "open" or event.startswith(("socket.", "urllib.", "subprocess.", "os.system", "os.exec", "os.spawn", "ctypes.dlopen")) else None)
sys.argv = sys.argv[1:]
sys.path[0] = os.path.dirname(sys.argv[0])
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    listed = list(seen)
    json.dump(listed, open(out, "w"))
"""


class NothingOfOurs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.here = Path(cls.folder.name).resolve()
        villages, cls.armies, cards = D.world(cls.here)
        cls.cards, cls.villages = C.Cards(cards), L.read_all(villages)[0]
        (cls.here / "cards.json").write_text(json.dumps(cards), encoding="utf-8")
        (cls.here / "armies.json").write_text(json.dumps({"armies": cls.armies}), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def run_make(self, name, *before):
        """``make`` as anybody types it, without a word."""
        done = subprocess.run([sys.executable, "-B", *before, str(ROOT / "make_exam.py"), "make", "--villages", str(self.here / "villages"), "--armies", str(self.here / "armies.json"),
                               "--cards", str(self.here / "cards.json"), "--attacks", "128", "--out", str(self.here / name)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("no list of villages learned from", done.stdout)      # a forgotten list is told, never guessed
        return json.loads((self.here / name).read_text(encoding="utf-8")), json.loads((self.here / name).with_suffix(".secret.json").read_text(encoding="utf-8"))

    def test_it_reads_only_what_you_give_and_calls_nobody(self):
        (self.here / "watch.py").write_text(WATCH, encoding="utf-8")
        self.run_make("watched.json", str(self.here / "watch.py"), str(self.here / "seen.json"))
        seen = json.loads((self.here / "seen.json").read_text(encoding="utf-8"))
        self.assertEqual([event for event, _ in seen if event != "open"], [], "a connection, or another program")
        python = {Path(place).resolve() for place in (sys.prefix, sys.base_prefix, sys.exec_prefix, Path(json.__file__).parents[1])}
        opened = {Path(name).resolve() for _, name in seen if not name.isdigit()}
        ours = {path.relative_to(ROOT).as_posix() for path in opened if ROOT in path.parents and "__pycache__" not in path.parts}
        self.assertLessEqual(ours, {"make_exam.py", "exam/families.json", *(f"exam/{name}.py" for name in ("__init__", "armies", "cards", "layouts", "plan", "score"))})
        self.assertIn("exam/families.json", ours)                       # the watch does see
        self.assertEqual([str(path) for path in opened if not {ROOT, self.here, *python} & {path, *path.parents}], [], "a file nobody gave")

    def test_the_word_is_new_each_time(self):
        """No word is written in the program: two people with the same files get two examinations."""
        (one, first), (two, second) = self.run_make("one.json"), self.run_make("two.json")
        self.assertNotEqual(first["word"], second["word"])
        self.assertRegex(first["word"], r"^[0-9a-f]{32}$")
        self.assertNotEqual(one["digest"], two["digest"])
        self.assertNotIn(first["word"], (self.here / "one.json").read_text(encoding="utf-8"))

    def test_without_the_word_the_rest_is_a_guess(self):
        """Somebody has all the villages, all the armies and all the cards of an examination, but not its word."""
        draw = lambda word: M.make(self.villages, self.armies, self.cards, word, 256, say=lambda *_: None)      # noqa: E731
        exam, aside = draw("the word nobody knows")
        guesses, found, same = 24, 0, 0
        for number in range(guesses):
            other, theirs = draw(f"guess number {number}")
            found += len(set(aside) & set(theirs)) / len(aside)
            same += sum(one == two for one, two in zip(exam["attacks"], other["attacks"]))
        self.assertEqual(same, 0, "an attack found again")
        self.assertAlmostEqual(found / guesses, len(aside) / len(self.villages), delta=.08)      # as many of the villages put aside as chance finds

    def test_every_village_and_army_comes_from_your_files(self):
        exam, secret = self.run_make("mine.json")
        given = {path.stem for path in (self.here / "villages").glob("*.json")}
        self.assertLessEqual({row["village"]["name"] for row in exam["attacks"]} | set(secret["put_aside"]), given)
        known = {(army["town_hall"], army["name"]) for army in self.armies}
        self.assertTrue(all((row["army_hall"], row["army"]["name"]) in known for row in exam["attacks"] if row["army"]["kind"] != "free"))

    def test_no_village_no_name_and_no_word_are_in_this_repository(self):
        files = [path for path in sorted(ROOT.rglob("*")) if path.is_file() and not K.SKIPPED & set(path.relative_to(ROOT).parts)]
        self.assertEqual([(path.name, *one) for path in files for one in K.look(path.name, path.read_bytes())], [])
        named = {name for path in files if path.suffix in (".py", ".md", ".json") for name in K.VILLAGE.findall(path.read_text(encoding="utf-8"))}
        self.assertEqual(named, set(K.PUBLIC_VILLAGES))                 # all the 15 of clash-battle-engine, already public: none is singled out
        words = {word for path in files if path.suffix == ".py" and path.parent.name != "tests" for word in re.findall(r"make\([^\n]*?\"([a-z ]{8,})\"", path.read_text(encoding="utf-8"))}
        self.assertLessEqual(words, {"demonstration"})                  # the only fixed word, for the invented game


if __name__ == "__main__":
    unittest.main()
