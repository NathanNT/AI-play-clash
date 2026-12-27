<h1 align="center">AI play Clash</h1>

<p align="center"><strong>One small neural network learns to attack in Clash of Clans: first by copying, then from its own battles.</strong><br>It attacks villages it never learned from, alone, without knowing where the traps are.</p>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="A simulated attack played by the network on a square, symmetrical Town Hall 14 village, seen from above. The army comes in from the bottom, takes the centre, then the rest. Nothing is left standing after 81 seconds: three stars, 100 % destroyed, and the four heroes alive"></p>
<p align="center"><sub><strong>Played by the network itself, on a village it never learned from.</strong> Chosen among 83 attacks it played on this village for this picture, 56 of them with three stars. Simulated, and drawn by our own code.<br>Red: defences. Blue dots: the army. Yellow dots: heroes. Circles: spells. Letters: short names of buildings and heroes.</sub></p>

<p align="center"><a href="README.fr.md">Français</a> · <a href="paper/">The paper</a> · <a href="docs/exam.md">Draw your own examination</a> · <a href="docs/player.md">Write a player</a> · <a href="DISCLAIMER.md">Disclaimer</a></p>

## How well does it play?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/numbers-dark.svg"><img src="docs/images/numbers-light.svg" width="760" alt="Standard level, an ordinary attack: 76 % three stars, 95 % two stars or more, 2.70 stars on average out of 3"></picture></p>

<p align="center"><strong>Over the whole examination, hard levels included: 56 % of three stars. The scripts it learned from: 59 %.</strong></p>

<p align="center">At the Standard level, an army as players use it attacks a village of the same Town Hall that the network never learned from.<br>One attempt, no rehearsal, traps hidden. On average, 96.5 % of the village is destroyed.</p>

<p align="center"><sub>512 simulated attacks. Standard is one of the five levels of the examination below, and the easiest. 95 % intervals: 72 to 80 % for three stars, 93 to 97 % for two stars or more.</sub></p>

**A single network does all of this.** It has 4 million parameters, and plays the 90 armies it learned, from Town Hall 4 to 19. With new armies, composed by a program, it still gets 60 % of three stars.

> [!NOTE]
> **Training in progress.** These are the results of 27 December 2026. They will change.

## The whole examination

<h3 align="center">Five levels, from ordinary to very hard: 56 % of three-star attacks. The scripts: 59 %</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/progress-dark.svg"><img src="docs/images/progress-light.svg" width="760" alt="Three-star attacks over the whole examination. One simple attack for every army: 16 %. Our best older network: 37 %. This network, after copying: 53 %. Then its own battles, small steps: 56 %. The scripts it learned from: 59 %"></picture></p>

<p align="center"><sub>Share of three-star attacks. The same 2,048 attacks for everybody, one attempt each.</sub></p>

The Standard level is an ordinary attack. The others change the army, compose a new one, go one Town Hall above, or play by the rules of the Legend League. The five are always shown together:

| Level | The attack | After copying | Then its own battles | Same, with smaller steps | The scripts |
|---|---|---:|---:|---:|---:|
| **Standard** | an army as players use it, a village of the same Town Hall | 72 %<br>(68–76) | 71 %<br>(67–75) | 76 %<br>(72–80) | 80 %<br>(77–84) |
| **Varied** | a changed army, another castle, or a village one Town Hall below | 70 %<br>(66–73) | 67 %<br>(64–71) | 70 %<br>(67–74) | 74 %<br>(70–77) |
| **Unfamiliar** | an army composed by a program | 56 %<br>(50–62) | 61 %<br>(56–67) | 60 %<br>(54–65) | 63 %<br>(58–69) |
| **Hard** | a village one Town Hall above | 13 %<br>(10–17) | 18 %<br>(13–22) | 19 %<br>(15–23) | 20 %<br>(16–24) |
| **Legend** | the rules of the Legend League | 18 %<br>(14–23) | 20 %<br>(15–25) | 20 %<br>(15–25) | 17 %<br>(13–21) |
| **All** | 2,048 attacks | **53 %**<br>(51–56) | **54 %**<br>(52–57) | **56 %**<br>(54–58) | **59 %**<br>(56–61) |

<sub>Share of three-star attacks, 95 % interval in brackets. The two trainings by its own battles are read after about 300,000 of them. The first took larger steps, and has since stopped. Training goes on from the second. Nobody, scripts included, tries an attack in the simulator before playing it.</sub>

## The recipe

This is what our trials suggest. Each was run once, so it is a working hypothesis: section 10 of [the paper](paper/) gives the details.

1. **Good and varied examples first.** Copying attacks checked in the simulator, with 90 armies, was enough to reach 53 %. Our older networks, taught by a weaker player, stopped at 37 % after more than a million battles of their own. The network itself also changed in between.
2. **Small steps, and many battles.** One attack owes much to luck. Small steps average over more battles before the network moves far, and that removes much of the noise. In a direct test on other villages, they won: 83.9 % of three stars, against 77.4 % with larger steps and 80.2 % for copying alone.
3. **Time and many attempts.** They only pay once the first two are in place.
4. **Careful measurement.** A single score misleads: our first training, with larger steps, looked 2.4 points ahead of copying alone at one stage, and only 0.8 at the next.

## How it learns

There are no games by people to learn from here. So AI agents write attack scripts, a simulator keeps the good attacks they play, and the network learns them. It sees what a player sees, and decides what to place, where and when.

1. **AI agents write scripts, and the simulator sorts their attacks.** Each script plays one kind of army. An attack becomes an example only if its plan wins at least six new battles out of eight. *Done.*
2. **The network copies these examples.** *Done.*
3. **It plays, and learns from its own battles.** Four attacks on the same situation are compared, to judge a choice by what it changes. *In progress since 26 December 2026.*

<p align="center"><img src="docs/images/four-views.png" width="560" alt="The same simulated battle drawn four times from above: the paths of the heroes, the danger on each tile, the shots at second 16, and where the army lost its health"></p>
<p align="center"><sub>How a script's battle is read, to understand what went wrong and improve it: the paths of the heroes, the danger on each tile, who shoots at whom, and where the army took its losses.</sub></p>

## What to keep in mind

- **Everything is simulated.** No battle here has been compared with a real one in the game.
- **56 % is the better of two trainings: a sign of progress, not a proof.** It is 2.8 points above copying alone (0.8 to 4.9), but each training was run once. The other is at 54 %.
- **The direct test separates two networks, not two settings.** Smaller steps lead by 6.5 points (± 1.3), but each was trained once, and the other training was at a low point. The test has no village above the army's level and no Legend League attack: its scores do not compare with those of the examination.
- **It is still behind its scripts**, by 2.6 points (0.6 to 4.7).
- **Nobody outside can check these scores**, because our examination stays closed. [The paper](paper/) gives the other limits.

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
