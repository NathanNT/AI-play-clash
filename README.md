<h1 align="center">AI play Clash</h1>

<p align="center"><strong>One small neural network learns to attack in Clash of Clans: first by copying, then from its own battles.</strong><br>It attacks villages it never learned from, alone, without knowing where the traps are.</p>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="A simulated attack played by the network on a square, symmetrical Town Hall 14 village, seen from above. The army comes in from the bottom, takes the centre, then the rest. Nothing is left standing after 81 seconds: three stars, 100 % destroyed, and the four heroes alive"></p>
<p align="center"><sub><strong>Played by the network itself, on a village it never learned from</strong>, as it was after 301,012 battles of its own. Chosen among 83 attacks it played on this village for this picture, 56 of them with three stars. Simulated, and drawn by our own code.<br>Red: defences. Blue dots: the army. Yellow dots: heroes. Circles: spells. Letters: short names of buildings and heroes.</sub></p>

<p align="center"><a href="README.fr.md">Français</a> · <a href="paper/">The paper</a> · <a href="docs/exam.md">Draw your own examination</a> · <a href="docs/player.md">Write a player</a> · <a href="DISCLAIMER.md">Disclaimer</a></p>

<p align="center"><strong>The network learns to attack with <a href="https://github.com/NathanNT/clash-battle-engine">Clash Battle Engine</a></strong>: its battles are simulated offline by the game's own combat engine.</p>

## How well does it play?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/numbers-dark.svg"><img src="docs/images/numbers-light.svg" width="760" alt="Standard level, an ordinary attack: 80 % three stars, 94 % two stars or more, 2.73 stars on average out of 3"></picture></p>

<p align="center"><strong>Over the whole examination, hard levels included, it beats our scripts: 60.5 % of three stars, against 59.4 % and 58.6 %.</strong><br>58.6 % is for the scripts it learned from, 59.4 % for the same ones, improved since.</p>

<p align="center">At the Standard level, an army as players use it attacks a village of the same Town Hall that the network never learned from.<br>One attempt, no rehearsal, traps hidden. On average, 97.3 % of the village is destroyed.</p>

<p align="center"><sub>512 simulated attacks. Standard is one of the five levels of the examination below, and the easiest. 95 % intervals: 76 to 84 % for three stars, 91 to 96 % for two stars or more.</sub></p>

**A single network does all of this.** It has 4 million parameters, and plays the 90 armies it learned, from Town Hall 4 to 19. With new armies, composed by a program, it still gets 65 % of three stars.

> [!NOTE]
> **Training in progress.** These are the results of 28 December 2026. They will change.

## The whole examination

<h3 align="center">Five levels, from ordinary to very hard: 60.5 % of three-star attacks. The scripts: 58.6 %</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/progress-dark.svg"><img src="docs/images/progress-light.svg" width="760" alt="Three-star attacks over the whole examination. One simple attack for every army: 16.0 %. Our best older network: 36.6 %. This network, after copying: 53.2 %. After 301,012 battles of its own: 56.0 %. After 450,488: 60.5 %. The scripts it learned from: 58.6 %"></picture></p>

<p align="center"><sub>Share of three-star attacks. The same 2,048 attacks for everybody, one attempt each.</sub></p>

**In 150,000 more battles of its own, it has gained 4.5 points** on this examination (2.5 to 6.5): from 56.0 to 60.5 %.

The Standard level is an ordinary attack. The others change the army, compose a new one, go one Town Hall above, or play by the rules of the Legend League. The five are always shown together:

| Level | The attack | After copying | After 301,012 battles of its own | After 450,488 | The scripts |
|---|---|---:|---:|---:|---:|
| **Standard** | an army as players use it, a village of the same Town Hall | 72 %<br>(68–76) | 76 %<br>(72–80) | 80 %<br>(76–84) | 80 %<br>(77–84) |
| **Varied** | a changed army, another castle, or a village one Town Hall below | 70 %<br>(66–73) | 70 %<br>(67–74) | 73 %<br>(69–76) | 74 %<br>(70–77) |
| **Unfamiliar** | an army composed by a program | 56 %<br>(50–62) | 60 %<br>(54–65) | 65 %<br>(60–71) | 63 %<br>(58–69) |
| **Hard** | a village one Town Hall above | 13 %<br>(10–17) | 19 %<br>(15–23) | 26 %<br>(21–30) | 20 %<br>(15–24) |
| **Legend** | the rules of the Legend League | 18 %<br>(14–23) | 20 %<br>(15–25) | 27 %<br>(20–33) | 17 %<br>(13–21) |
| **All** | 2,048 attacks | **53.2 %**<br>(50.6⁠–⁠55.8) | **56.0 %**<br>(53.7⁠–⁠58.3) | **60.5 %**<br>(58.2⁠–⁠62.8) | **58.6 %**<br>(56.4⁠–⁠61.1) |

<sub>Share of three-star attacks, 95 % interval in brackets. The network is the same, read three times. An earlier training, with larger steps, was at 54.0 % after 300,996 battles, and has since stopped: <a href="docs/exam.md#the-openings-of-our-own-examination">every score we took is listed</a>. Nobody, scripts included, tries an attack in the simulator before playing it.</sub>

**Its lead comes from the hardest attacks:** 26 % against 20 % one Town Hall above, and 27 % against 17 % in the Legend League. On ordinary ones, the examination does not separate them, and our regular test puts the scripts ahead.

## The recipe

This is what our trials suggest. Each was run once, so it is a working hypothesis: section 10 of [the paper](paper/) gives the details.

1. **Good and varied examples first.** Copying attacks checked in the simulator, with 90 armies, was enough to reach 53 %. Our older networks, taught by a weaker player, stopped at 37 % after more than a million battles of their own. The network itself also changed in between.
2. **Small steps, and many battles.** One attack owes much to luck. Small steps average over more battles before the network moves far, and that removes much of the noise. In a direct test on other villages, they won: 83.9 % of three stars, against 77.4 % with larger steps and 80.2 % for copying alone.
3. **Time and many attempts.** They only pay once the first two are in place. With small steps, some 150,000 more battles took the network from 56.0 to 60.5 %.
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
- **It beats our scripts on this examination, which does not make it the better player everywhere.** The lead is 1.9 points over those it learned from (−0.3 to 4.0), and 1.1 over the improved ones (−1.0 to 3.2): other attacks could reverse it.
- **On our regular test, the scripts are still ahead**: 86.6 % against 83.9 %, over 5,320 more ordinary attacks on other villages, with the 90 armies (2.7 points, 1.2 to 4.3). Most of the gap comes from Town Hall 19. The scripts were partly developed on these villages.
- **How fast it still gains is less clear.** Over the same 150,000 battles, our reviews on other villages see 1.4 points (± 1.4), not 4.5.
- **The direct test separates two networks, not two settings.** Smaller steps lead by 6.5 points (± 1.3), but each was trained once, and the other training was at a low point. The test has no village above the army's level and no Legend League attack: its scores do not compare with those of the examination.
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
