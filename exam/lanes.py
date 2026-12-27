"""Play the attacks of an examination, several at once, each in its own program with its own engine. What one of them breaks, the others do not feel."""

import ast
import hashlib
import importlib.util
import multiprocessing
import os
import sys
import threading
import time
from multiprocessing.connection import wait
from pathlib import Path

from .engine import Engine, visible_error
from .pretend import Engine as Pretend
from .referee import Fight

TRIES = 3                                                               # an attack the engine failed is played again, this many times in all
SILENCE = 300                                                           # seconds without a sign of life before a lane is stopped: one look of the player is one sign


class Stop(SystemExit):
    """The whole thing cannot go on; said in words."""


def load(path):
    """The function ``play`` of a player's file. The other files of its folder can be imported from it."""
    path = Path(path).resolve()
    if not path.is_file():
        raise Stop(f"{path}: no such player")
    if str(path.parent) not in sys.path:
        sys.path.append(str(path.parent))
    spec = importlib.util.spec_from_file_location(f"player_{path.stem}", path)
    module = sys.modules[spec.name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, "play", None)):
        raise Stop(f"{path.name}: a player is a file with a function play(seen)")
    return module


def parts(path):
    """The player's file, and the files of its folder it imports, one after the other: read in the text, so that nothing else changes the answer."""
    found, todo = {}, [path]
    while todo:
        file = todo.pop()
        found[file.relative_to(path.parent).as_posix()] = file
        for node in ast.walk(ast.parse(file.read_bytes())):
            names = [one.name for one in node.names] if isinstance(node, ast.Import) else [node.module or "", *(f"{node.module or ''}.{one.name}".strip(".") for one in node.names)] if isinstance(node, ast.ImportFrom) else []
            for name in names:
                for near in (path.parent, file.parent):
                    for one in (near / f"{name.replace('.', '/')}.py", near / name.replace(".", "/") / "__init__.py"):
                        if name and one.is_file() and one.relative_to(path.parent).as_posix() not in found and one not in todo:
                            todo.append(one)
    return found


def fingerprint(path):
    """What the player is made of, in twelve letters: its file, those of its folder it imports, and those it names in ``FILES`` (weights, tables)."""
    path = Path(path).resolve()
    module, digest = load(path), hashlib.sha256()
    files = parts(path)
    for name in getattr(module, "FILES", ()):
        files[name] = path.parent / name
        if not files[name].is_file():
            raise Stop(f"{path.name} names {name} in FILES, and there is no such file")
    for name, file in sorted(files.items()):
        data = file.read_bytes()
        digest.update(name.encode() + hashlib.sha256(data.replace(b"\r\n", b"\n") if file.suffix == ".py" else data).digest())
    return digest.hexdigest()[:12]


def follow_the_parent():
    """A lane never outlives the program that started it, even if its player never comes back."""
    if parent := multiprocessing.parent_process():
        parent.join()
        os._exit(1)


def lane(pipe, player, engine, settings):
    """One program: it receives attacks and gives back results, until it receives nothing. Without a player, it only prepares them."""
    threading.Thread(target=follow_the_parent, daemon=True).start()
    try:
        engine = (Pretend if engine.pop("pretend", False) else Engine)(**engine)
        if player and (same := sorted(engine.files & {file.stem for file in parts(Path(player).resolve()).values()} - {Path(player).stem})):
            raise Stop(f"your player imports {same[0]}.py, and clash-battle-engine has a file of that name: rename yours")
        play = load(player).play if player else None
    except BaseException as error:                                      # noqa: BLE001 - whatever it is, nothing can start
        pipe.send(("cannot", None, str(error) if isinstance(error, SystemExit) else f"{type(error).__name__}: {error}"))
        return
    pipe.send(("ready", None, {"engine": engine.name, "version": engine.version}))
    try:
        while (attack := pipe.recv()) is not None:
            try:
                ready = engine.prepare(attack, settings)
                if play is None:
                    pipe.send(("done", attack["number"], {}))
                    continue
                with engine.battle(ready) as session:
                    row = Fight(ready, session, attack).run(play, lambda who: pipe.send(("hand", None, who)))
                pipe.send(("done", attack["number"], row))
            except SystemExit as error:                                 # a missing village: trying again would change nothing
                pipe.send(("failed" if play is None else "cannot", attack["number"], str(error)))
                if play is not None:
                    return
            except Exception as error:                                  # noqa: BLE001 - the engine, or a village it cannot build: told, and tried again
                pipe.send(("failed", attack["number"], visible_error(error)))
    except (EOFError, KeyboardInterrupt, BrokenPipeError):
        pass
    finally:
        engine.close()


class Lanes:
    def __init__(self, number, player, engine, settings=None):
        self.options, self.context, self.lanes, self.about = (player, engine, settings), multiprocessing.get_context("spawn"), {}, None
        self.wanted = number

    def __enter__(self):
        os.environ["PYTHONHASHSEED"] = "0"                              # the lanes inherit it: a player that walks through a set does it in the same order each time
        try:
            for _ in range(self.wanted):
                self.open()
            while any(lane["state"] == "starting" for lane in self.lanes.values()):
                for pipe, (what, _, told) in self.listen():
                    if what == "cannot":
                        raise Stop(told)
                    self.about, self.lanes[pipe]["state"] = told, "free"
        except BaseException:
            self.__exit__()
            raise
        return self

    def open(self):
        ours, theirs = self.context.Pipe()
        player, engine, settings = self.options
        process = self.context.Process(target=lane, args=(theirs, player, dict(engine), settings), daemon=True)
        process.start()
        theirs.close()
        self.lanes[ours] = {"process": process, "state": "starting", "attack": None, "hand": "referee", "seen": time.monotonic()}

    def __exit__(self, *_):
        for pipe, one in self.lanes.items():
            try:
                pipe.send(None)
            except (OSError, ValueError):
                pass
        for pipe, one in self.lanes.items():
            one["process"].join(timeout=0 if one["state"] == "busy" else 10)
            self.kill(one["process"])
            pipe.close()

    @staticmethod
    def kill(process):
        if process.is_alive():
            process.terminate()
            process.join(timeout=5)
            if process.is_alive():
                process.kill()

    def listen(self):
        """[(pipe, message)] of the lanes that said something. One that died or stays silent too long is told as a failure of its attack, and replaced."""
        out = []
        for pipe in wait(list(self.lanes), timeout=1):
            self.lanes[pipe]["seen"] = time.monotonic()
            try:
                out.append((pipe, pipe.recv()))
            except (EOFError, OSError):
                out.append((pipe, ("lost", self.lanes[pipe]["attack"], "its program stopped")))
        for pipe, one in self.lanes.items():
            if one["state"] != "free" and time.monotonic() - one["seen"] > SILENCE:
                out.append((pipe, ("lost", one["attack"], f"no sign of life for {SILENCE} seconds")))
        for pipe, (what, _, told) in out:
            if what == "lost" and self.lanes[pipe]["state"] == "starting":
                raise Stop(f"an engine does not start: {told}")
        return out

    def play(self, attacks, done, failed=None):
        """``done(number, row)`` for each attack, as soon as it is over. An attack that fails three times stops everything: it is never left out.
        ``failed(number, why)``, when given, is told at the first failure instead, and the others go on."""
        todo, tries = list(reversed(attacks)), {}
        left = len(todo)
        while left:
            for pipe, one in self.lanes.items():
                if one["state"] == "free" and todo:
                    attack = todo.pop()
                    one.update(state="busy", attack=attack, hand="referee", seen=time.monotonic())
                    pipe.send(attack)
            for pipe, (what, number, told) in self.listen():
                if what == "hand":
                    self.lanes[pipe]["hand"] = told
                    continue
                if what == "ready":                                     # a lane that replaces another
                    self.lanes[pipe]["state"] = "free"
                    continue
                if what == "cannot":
                    raise Stop(told)
                attack = self.lanes[pipe]["attack"]
                if what == "lost":
                    told = f"your player did not come back, {told}" if self.lanes[pipe]["hand"] == "player" else told
                    one = self.lanes.pop(pipe)
                    self.kill(one["process"])
                    pipe.close()
                    self.open()
                else:
                    self.lanes[pipe].update(state="free", attack=None)
                if attack is None:
                    continue
                number = attack["number"]
                if what == "done":
                    left -= 1
                    done(number, {**told, "again": tries[number]} if number in tries else told)
                    continue
                if failed:
                    left -= 1
                    failed(number, told)
                    continue
                tries[number] = tries.get(number, 0) + 1
                if tries[number] >= TRIES:
                    raise Stop(f"attack {number} failed {TRIES} times, the last time: {told}\nNothing is written for it. Everything played so far is kept: once this is solved, the same command goes on")
                todo.append(attack)
