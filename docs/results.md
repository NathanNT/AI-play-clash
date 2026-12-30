# The results in detail

[Français](results.fr.md) · [Back to the project](../README.md) · [The paper](../paper/) · [Our examination](exam.md)

The home page gives the essentials. This one keeps everything: every level with its margin, how the network got there, what we tried, and the limits.

<p align="center"><strong>One small neural network learns to attack in Clash of Clans: first by copying, then from its own battles.</strong><br>It attacks villages it never learned from, alone, without knowing where the traps are.</p>

<p align="center"><img src="images/attack.gif" width="760" alt="A simulated attack played by the network on a square, symmetrical Town Hall 14 village, seen from above. The army comes in from the bottom, takes the centre, then the rest. Nothing is left standing after 81 seconds: three stars, 100 % destroyed, and the four heroes alive"></p>
<p align="center"><sub><strong>Played by the network itself, on a village it never learned from</strong>, as it was after 301,012 battles of its own. Chosen among 83 attacks it played on this village for this picture, 56 of them with three stars. Simulated, and drawn by our own code.<br>Red: defences. Blue dots: the army. Yellow dots: heroes. Circles: spells. Letters: short names of buildings and heroes.</sub></p>

<p align="center"><strong>The network learns to attack with <a href="https://github.com/NathanNT/clash-battle-engine">Clash Battle Engine</a></strong>: its battles are simulated offline by the game's own combat engine.</p>

## How well does it play?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="images/numbers-dark.svg"><img src="images/numbers-light.svg" width="760" alt="Standard level, an ordinary attack: 80 % three stars, 93 % two stars or more, 2.73 stars on average out of 3"></picture></p>

<p align="center"><strong>Over the whole examination, hard levels included, it beats our scripts: 63.2 % of three stars, against 59.4 % and 58.6 %.</strong><br>58.6 % is for the scripts it learned from, 59.4 % for the same ones, improved since. Both leads are now beyond the margin of error.</p>

<p align="center">At the Standard level, an army as players use it attacks a village of the same Town Hall that the network never learned from.<br>One attempt, no rehearsal, traps hidden. On average, 97.2 % of the village is destroyed.</p>

<p align="center"><sub>512 simulated attacks. Standard is one of the five levels of the examination below, and the easiest. 95 % intervals: 76 to 83 % for three stars, 90 to 96 % for two stars or more.</sub></p>

**A single network does all of this.** It has 4 million parameters, and plays the 90 armies it learned, from Town Hall 4 to 19. With new armies, composed by a program, it still gets 71 % of three stars.

> [!NOTE]
> **The training is over.** These scores are the network alone, read on 29 December 2026. The final player, which rehearses each attack in the simulator first, [comes further down](#the-final-player-with-rehearsal).

## The whole examination

<h3 align="center">Five levels, from ordinary to very hard. Its best score: 63.2 % of three-star attacks. The scripts: 58.6 %</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="images/progress-dark.svg"><img src="images/progress-light.svg" width="760" alt="Three-star attacks over the whole examination. One simple attack for every army: 16.0 %. Our best older network: 36.6 %. This network, after copying: 53.2 %. After 450,488 battles of its own: 60.5 %. After 601,000: 60.2 %. After 750,496, with a correction: 63.2 %. The scripts it learned from: 58.6 %"></picture></p>

<p align="center"><sub>Share of three-star attacks. The same 2,048 attacks for everybody, one attempt each.</sub></p>

**Since copying, it has gained 10.1 points** on this examination (7.9 to 12.3).

**The last 3.1 points (1.1 to 5.1) mix two things:** 150,000 more battles, and a correction of its sight, on 29 December. Until then, a fallen hero vanished from what it sees, and it often cast its Revive spell far from the place. A small fixed part, fitted on Revive spells cast by our scripts, now shows it where its heroes fell. The gain is clear only on the 617 attacks with this spell: 5.5 points (1.5 to 9.6), against 2.0 (−0.3 to 4.3) on the others.

The Standard level is an ordinary attack. The others change the army, compose a new one, go one Town Hall above, or play by the rules of the Legend League. The five are always shown together:

| Level | The attack | After copying | After 450,488 battles of its own | After 601,000 | After 750,496 | The scripts |
|---|---|---:|---:|---:|---:|---:|
| **Standard** | an army as players use it, a village of the same Town Hall | 72 %<br>(68–76) | 80 %<br>(76–84) | 80 %<br>(77–84) | 80 %<br>(76–83) | 80 %<br>(77–84) |
| **Varied** | a changed army, another castle, or a village one Town Hall below | 70 %<br>(66–73) | 73 %<br>(69–76) | 72 %<br>(68–75) | 79 %<br>(76–82) | 74 %<br>(70–77) |
| **Unfamiliar** | an army composed by a program | 56 %<br>(50–62) | 65 %<br>(60–71) | 69 %<br>(64–75) | 71 %<br>(65–76) | 63 %<br>(58–69) |
| **Hard** | a village one Town Hall above | 13 %<br>(10–17) | 26 %<br>(21–30) | 19 %<br>(15–24) | 24 %<br>(19–28) | 20 %<br>(15–24) |
| **Legend** | the rules of the Legend League | 18 %<br>(14–23) | 27 %<br>(20–33) | 28 %<br>(23–34) | 28 %<br>(23–34) | 17 %<br>(13–21) |
| **All** | 2,048 attacks | **53.2 %**<br>(50.6⁠–⁠55.8) | **60.5 %**<br>(58.2⁠–⁠62.8) | **60.2 %**<br>(57.8⁠–⁠62.5) | **63.2 %**<br>(60.9⁠–⁠65.6) | **58.6 %**<br>(56.4⁠–⁠61.1) |

<sub>Share of three-star attacks, 95 % interval in brackets. The network is the same, shown at four moments, the last one with the correction. An earlier training, with larger steps, was at 54.0 % after 300,996 battles, and has since stopped: <a href="exam.md#the-openings-of-our-own-examination">every score we took is listed</a>. In this table, nobody, scripts included, tries an attack in the simulator before playing it.</sub>

**Its clearest lead is in the Legend League,** 28 % against 17 %. It is also ahead at the Varied level, 79 % against 74 %, less certainly. At the other three, the examination does not clearly separate them.

## The final player, with rehearsal

The same 2,048 attacks, read once on 30 December 2026. Each number of tries is a ceiling, and the player stops early when it is nearly sure to win. Only the attack that follows counts.

| Level | The network alone | Up to 8 tries | Up to 32 tries | Up to 128 tries |
|---|---:|---:|---:|---:|
| **Standard** | 80 % | 88 % | 90 % | 90 % |
| **Varied** | 79 % | 81 % | 85 % | 86 % |
| **Unfamiliar** | 71 % | 76 % | 81 % | 80 % |
| **Hard** | 24 % | 26 % | 36 % | 35 % |
| **Legend** | 28 % | 29 % | 37 % | 45 % |
| **All** | **63.2 %**<br>(60.9–65.6) | **67.2 %**<br>(65.0–69.4) | **72.1 %**<br>(70.1–74.1) | **73.0 %**<br>(71.1–75.1) |

**Rehearsing adds 9.8 points with 128 tries** (7.6 to 12.0). The examination does not separate 128 tries from 32, one point apart (−0.4 to 2.4). On other villages, letting the player choose its army for each one brought nothing over the best army for the Town Hall (−0.2, from −1.9 to 1.4).

## The recipe

This is what our trials suggest. Each was run once, so it is a working hypothesis: section 10 of [the paper](../paper/) gives the details.

1. **Good and varied examples first.** Copying attacks checked in the simulator, with 90 armies, was enough to reach 53 %. Our older networks, taught by a weaker player, stopped at 37 % after more than a million battles of their own. The network itself also changed in between.
2. **Small steps, and many battles.** One attack owes much to luck. Small steps average over more battles before the network moves far, and that removes much of the noise. In a direct test on other villages, they won: 83.9 % of three stars, against 77.4 % with larger steps and 80.2 % for copying alone.
3. **Time and many attempts.** They only pay once the first two are in place. With small steps, some 150,000 more battles took the network from 56.0 to 60.5 %. The next 150,000 changed nothing we can measure.
4. **Careful measurement.** A single score misleads: our first training, with larger steps, looked 2.4 points ahead of copying alone at one stage, and only 0.8 at the next.

## How it learns

There are no games by people to learn from here. So AI agents write attack scripts, a simulator keeps the good attacks they play, and the network learns them. It sees what a player sees, and decides what to place, where and when.

1. **AI agents write scripts, and the simulator sorts their attacks.** Each script plays one kind of army. An attack becomes an example only if its plan wins at least six new battles out of eight. *Done.*
2. **The network copies these examples.** *Done.*
3. **It plays, and learns from its own battles.** Four attacks on the same situation are compared, to judge a choice by what it changes. *In progress since 26 December 2026.*

<p align="center"><img src="images/four-views.png" width="560" alt="The same simulated battle drawn four times from above: the paths of the heroes, the danger on each tile, the shots at second 16, and where the army lost its health"></p>
<p align="center"><sub>How a script's battle is read, to understand what went wrong and improve it: the paths of the heroes, the danger on each tile, who shoots at whom, and where the army took its losses.</sub></p>

## What comes next

**Real players, for scale.** Public statistics, collected by others and read online on 29 December 2026, describe the previous seven days for Town Hall 19 players. They count three stars in 61 % of 57,934 attacks by the top 1,000 players of Legend I, 36 % of 62,989 by other Legend I players, 40 % of 58,579 in Legend II and 38 % of 56,324 in Legend III. We did not collect these figures, and do not know what share of all attacks they cover. These players choose their own army and fight live battles against other villages, from a screen, at levels the statistics do not report. Our network reads exact values and plays in a simulator, with armies it did not choose, and the Legend level of our examination mixes Legend I, II and III, and also has Town Hall 18.

These are leads, not results: none has been measured on the examination. Each will stay only if a test on other villages shows a gain.

- **Precise tools.** The network would decide what to do and when. Small programs would work out the exact tile: opening a side, sending a hero on a charge, placing a Freeze Spell.
- **A better teacher.** A player that rehearses its attacks in the simulator finds wins that the network misses alone. The network would learn from them, above all in the Legend League. A first, small attempt brought no gain.
- **Better eyes.** A truer map of what each defence covers, and villages turned or mirrored, so that it learns a situation rather than a direction.

**Already tried, without a gain we could see:**

- **More chance in its moves.** The network wins less often when it draws its moves by chance than when it plays the one it prefers.
- **A larger network.** Short trials showed nothing. We have not tried a long one.

## What to keep in mind

- **Everything is simulated.** No battle here has been compared with a real one in the game.
- **It beats our scripts on this examination, which does not make it the better player everywhere.** The lead is 4.6 points over those it learned from (2.5 to 6.7), and 3.9 over the improved ones (1.8 to 6.0).
- **On our last regular test, the scripts were ahead, within the margin of error**: 86.6 % against 85.1 %, over 5,320 more ordinary attacks on other villages, with the 90 armies (1.5 points, −0.1 to 3.0). That was after 602,024 battles, before the correction. The scripts were partly developed on these villages.
- **We do not know whether it still learns from its own battles.** Since 301,012 of them, none of our reviews on other villages has established a gain.
- **The direct test separates two networks, not two settings.** Smaller steps lead by 6.5 points (± 1.3), but each was trained once, and the other training was at a low point. The test has no village above the army's level and no Legend League attack: its scores do not compare with those of the examination.
- **Nobody outside can check these scores**, because our examination stays closed. [The paper](../paper/) gives the other limits.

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

- **Your player** is [one Python function](player.md): it receives what a person sees, and returns its orders. `python play_exam.py demo --player mine.py` tries it on the invented game.
- **Your examination** of 2,048 attacks needs your armies, your copy of the game, and your own village files, 300 or more. [How to draw it](exam.md). Gathering the villages is the hard part: we give none, and a share link of the game is not enough. Its scores will not compare with the table above, since the villages differ.

> [!IMPORTANT]
> **`play_exam.py` has only been tried on a small scale with the game's own engine**: 48 attacks on the 15 public villages, on 27 December 2026. No whole examination has been played with it yet. For a real examination, it needs [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine) of 27 December 2026 or later, prepared with your own copy of the game, version 19.32.4. Village files taken with a later version of the game are refused.

## What is here, and what is not

**Here:** [the paper](../paper/), [the program that draws an examination](../make_exam.py), [the one that has a player play it](../play_exam.py), [two small players](../players/) to start from, and their manuals.

**Not here:** the weights, the examples, the scripts, the training code, our own version of the engine and our own examination. A player that has seen its examination has not passed it. The programs hold none of our villages, armies or draws, and [a test](../tests/test_nothing_of_ours.py) checks that the one that draws reads only your files.
