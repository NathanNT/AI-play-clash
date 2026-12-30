<h1 align="center">AI play Clash</h1>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="A simulated attack played by the network on a square, symmetrical Town Hall 14 village, seen from above. The army comes in from the bottom, takes the centre, then the rest. Nothing is left standing after 81 seconds: three stars, 100 % destroyed, and the four heroes alive"></p>
<p align="center"><sub>Played by the network earlier in its training, on a village it never learned from. Chosen among 83 of its attacks there.</sub></p>

<p align="center"><strong>One small neural network learns to attack in Clash of Clans.</strong><br>It plays alone, without knowing where the traps are, in battles simulated by <a href="https://github.com/NathanNT/clash-battle-engine">Clash Battle Engine</a>.</p>

<p align="center"><a href="README.fr.md">Français</a> · <a href="docs/results.md">All the results</a> · <a href="paper/">The paper</a> · <a href="DISCLAIMER.md">Disclaimer</a></p>

## The result

<h3 align="center">On our examination, 63.2 % of its attacks destroy the whole village</h3>

**It beats our scripts there**, programs written by AI agents that each play one kind of army. Those it learned from reach 58.6 %. Improved since, they reach 59.4 %.

The examination is 2,048 simulated attacks, on villages the network never learned from, with one attempt each. Destroying everything is what the game calls three stars.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/progress-dark.svg"><img src="docs/images/progress-light.svg" width="760" alt="Three-star attacks over the whole examination. One simple attack for every army: 16.0 %. Our best older network: 36.6 %. This network, after copying: 53.2 %. After 450,488 battles of its own: 60.5 %. After 601,000: 60.2 %. After 750,496, with a correction: 63.2 %. The scripts it learned from: 58.6 %"></picture></p>
<p align="center"><sub>“With a correction”: on 29 December, we added a small part that shows the network where its heroes fell, so the last gain does not come from training alone.</sub></p>

<!-- PLACE note 900 000 -->

| Level | The network | The scripts |
|---|---:|---:|
| Standard: an ordinary attack | 80 % | 80 % |
| Varied: a changed army or castle | 79 % | 74 % |
| Unfamiliar: an army made up by a program | 71 % | 63 % |
| Hard: a village one Town Hall above | 24 % | 20 % |
| Legend: the rules of the Legend League | 28 % | 17 % |
| **All** | **63.2 %** | **58.6 %** |

The overall lead is 4.6 points, give or take 2.1. It is clear in the Legend League, likely with changed or made-up armies, and there is none on ordinary attacks. [Every score, with its margin](docs/results.md).

## How it learns

1. **Scripts attack**, and the simulator keeps only the plans that go on winning when they are played again.
2. **The network copies** those attacks.
3. **It plays its own battles**, and learns by comparing several attacks on the same situation.

## The recipe

What our trials suggest, though each was run only once:

1. **Good and varied examples first**, so that the network does not have to discover everything.
2. **Small steps and many battles:** the network changes only a little at a time, because one attack owes much to luck.
3. **Time**, which only pays once the first two are in place, and pays less and less.

## Path to superhuman level

**The goal: to outplay the best human players, at Town Hall 19 in Legend League I.** A goal, not a result.

There, the 1,000 best take three stars in about 61 % of the attacks counted by public player statistics, read online in late December 2026. At the Legend level of our examination, which mixes Legend I, II and III, the network alone reaches 28 %, and much less in Legend I. These figures do not compare directly: other villages, other Town Halls, imposed armies, a simulator.

1. **Rehearse in the simulator first:** in progress.
2. **Choose the army for each village:** to do.
3. **Precise tools** that find the exact tile: to do.
4. **A better teacher**, a player that rehearses: to do; a small attempt brought nothing.

<!-- PLACE concours -->

## Good to know

- **Everything is simulated.** We have compared no battle with a real one.
- **Nobody outside can check these scores:** our examination, the network and its training code stay private.
- **Training goes on, without a proven gain elsewhere:** on other villages, our reviews have established none since 301,012 battles.
- **It does not beat our scripts everywhere:** at our last test on more ordinary attacks, before the correction, they were slightly ahead, within the margin of error.

## Try it

You need Python 3.11 or later, and nothing else to install.

```sh
git clone https://github.com/NathanNT/AI-play-clash
git clone https://github.com/NathanNT/clash-battle-engine
cd AI-play-clash
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
python play_exam.py demo
```

This draws a small examination, then has two simple players attack an invented game. Next, [write your own player](docs/player.md) or [draw your own examination](docs/exam.md).

## This is not a bot

Nothing here connects to the game, reads its screen or plays for anyone, and we will refuse contributions that do. Supercell forbids it. [Read the disclaimer](DISCLAIMER.md).

---

This material is unofficial and is not endorsed by Supercell. For more information, see [Supercell's Fan Content Policy](https://supercell.com/en/fan-content-policy/).

[MIT license](LICENSE) for the code and texts of this repository, [CC BY 4.0](paper/LICENSE) for the paper and its figures.
