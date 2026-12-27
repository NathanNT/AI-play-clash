<h1 align="center">AI play Clash</h1>

<p align="center"><strong>A neural network learns to attack in Clash of Clans: first by copying, then from its own battles.</strong><br>It attacks villages it never learned from, alone, without knowing where the traps are.</p>

<p align="center">There are no games by people to learn from here. So AI agents write attack scripts,<br>a simulator keeps the good attacks they play, and one small network learns them.</p>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="A simulated attack on a square, symmetrical Town Hall 14 village, seen from above. The army comes in from the left and crosses the whole village. Nothing is left standing after 64 seconds: three stars, 100 % destroyed, and the four heroes alive"></p>
<p align="center"><sub>A winning attack, chosen for its success among 138 that our scripts played for this picture. Played by a script, not by the network. Drawn by our own code.<br>Red: defences. Blue dots: the army. Yellow dots: heroes. Circles: spells. Letters: short names of buildings and heroes.</sub></p>

<p align="center"><a href="README.fr.md">Français</a> · <a href="paper/">The paper</a> · <a href="docs/exam.md">Draw your own examination</a> · <a href="docs/player.md">Write a player</a> · <a href="DISCLAIMER.md">Disclaimer</a></p>

> [!NOTE]
> **Training in progress.** These are the results of 27 December 2026. They will change.

## The score

<h3 align="center">The network: 56 % of three-star attacks. The scripts it learned from: 59 %</h3>

One examination of 2,048 attacks, one attempt each, read at five levels that are always shown together.

| Level | The attack | After copying | Then its own battles | Same, with smaller steps | The scripts |
|---|---|---:|---:|---:|---:|
| **Standard** | an army as players use it, a village of the same Town Hall | 72 %<br>(68–76) | 71 %<br>(67–75) | 76 %<br>(72–80) | 80 %<br>(77–84) |
| **Varied** | a changed army, another castle, or a village one Town Hall below | 70 %<br>(66–73) | 67 %<br>(64–71) | 70 %<br>(67–74) | 74 %<br>(70–77) |
| **Unfamiliar** | an army composed by a program | 56 %<br>(50–62) | 61 %<br>(56–67) | 60 %<br>(54–65) | 63 %<br>(58–69) |
| **Hard** | a village one Town Hall above | 13 %<br>(10–17) | 18 %<br>(13–22) | 19 %<br>(15–23) | 20 %<br>(16–24) |
| **Legend** | the rules of the Legend League | 18 %<br>(14–23) | 20 %<br>(15–25) | 20 %<br>(15–25) | 17 %<br>(13–21) |
| **All** | 2,048 attacks | **53 %**<br>(51–56) | **54 %**<br>(52–57) | **56 %**<br>(54–58) | **59 %**<br>(56–61) |

<sub>Share of three-star attacks, 95 % interval in brackets. The two trainings by its own battles are read after about 300,000 of them. The first is the main one. Nobody, scripts included, tries an attack in the simulator before playing it.</sub>

- **56 % is the better of two trainings: a sign of progress, not a proof.** It is 2.8 points above copying alone (0.8 to 4.9), but each training was run once. The main one is at 54 %: it also looked ahead halfway, then fell back.
- **It is still behind its scripts**, by 2.6 points (0.6 to 4.7).
- **Everything is simulated.** No battle here has been compared with a real one in the game.
- **Nobody outside can check these scores**, because our examination stays closed. [The paper](paper/) gives the other limits.

## How it learns

One network of 4 million parameters plays the 90 armies it learned, and new ones. It sees what a player sees, and decides what to place, where and when.

1. **AI agents write scripts, and the simulator sorts their attacks.** Each script plays one kind of army. An attack becomes an example only if its plan wins at least six new battles out of eight. *Done.*
2. **The network copies these examples.** *Done: the first column.*
3. **It plays, and learns from its own battles.** Four attacks on the same situation are compared, to judge a choice by what it changes. *In progress since 26 December 2026: the next two columns.*

<p align="center"><img src="docs/images/four-views.png" width="560" alt="The same simulated battle drawn four times from above: the paths of the heroes, the danger on each tile, the shots at second 16, and where the army lost its health"></p>
<p align="center"><sub>How a script's battle is read, to understand what went wrong and improve it: the paths of the heroes, the danger on each tile, who shoots at whom, and where the army took its losses.</sub></p>

## Try the tools in a minute

Python 3.11 or later, nothing to install. Under Linux, the command is often `python3`.

```sh
git clone https://github.com/NathanNT/AI-play-clash
git clone https://github.com/NathanNT/clash-battle-engine
cd AI-play-clash
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
python play_exam.py demo
```

The first command draws an examination of 128 attacks on 15 public villages. The second has two small players attack an invented game, and compares them.

**Then bring your own:**

- **Your player** is [one Python function](docs/player.md): it receives what a person sees, and returns its orders. `python play_exam.py demo --player mine.py` tries it on the invented game.
- **Your examination** of 2,048 attacks needs your armies, your copy of the game, and your own village files, 300 or more. [How to draw it](docs/exam.md). Gathering the villages is the hard part: we give none, and a share link of the game is not enough. Its scores will not compare with the table above, since the villages differ.

> [!IMPORTANT]
> **`play_exam.py` has only been tried on a small scale with the game's own engine**: 48 attacks on the 15 public villages, on 27 December 2026. No whole examination has been played with it yet. For a real examination, it needs [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine) of 27 December 2026 or later, prepared with your own copy of the game, version 19.32.4. Village files taken with a later version of the game are refused.

## What is here, and what is not

**Here:** [the paper](paper/), [the program that draws an examination](make_exam.py), [the one that has a player play it](play_exam.py), [two small players](players/) to start from, and their manuals.

**Not here:** the weights, the examples, the scripts, the training code, our own version of the engine and our own examination. A player that has seen its examination has not passed it. The programs hold none of our villages, armies or draws, and [a test](tests/test_nothing_of_ours.py) checks that the one that draws reads only your files.

## This is not a bot

Nothing here connects to the game, reads its screen or plays for anyone, and we will refuse contributions that do. Supercell forbids it. [Read the disclaimer](DISCLAIMER.md).

---

This material is unofficial and is not endorsed by Supercell. For more information, see [Supercell's Fan Content Policy](https://supercell.com/en/fan-content-policy/).

[MIT license](LICENSE) for the code and texts of this repository, [CC BY 4.0](paper/LICENSE) for the paper and its figures.
