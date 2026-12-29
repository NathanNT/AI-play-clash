# The paper

[Français](README.fr.md) · [Back to the project](../README.md)

***Learning to Attack in Clash of Clans with Reinforcement Learning.*** Technical report, fourth version, 29 December 2026, training in progress.

**[Read the PDF](paper.pdf)** (14 pages, in English)

**In short.** One network learns to attack villages with 90 armies, in a simulator built on the game's own combat engine. It sees only what a player sees: no trap, no troop of the clan castle. It copies attacks played by scripts, then learns from its own battles.

| Player | Three-star attacks | 95 % interval |
|---|---:|---:|
| After copying | 53.2 % | 50.6 to 55.8 |
| After 450,488 battles of its own, with small steps | 60.5 % | 58.2 to 62.8 |
| After 601,000 battles | 60.2 % | 57.8 to 62.5 |
| **After 750,496 battles, with a correction of its sight** | **63.2 %** | 60.9 to 65.6 |
| The scripts | 58.6 % | 56.4 to 61.1 |

<sub>2,048 simulated attacks on villages the network never learned from. One attempt each, without rehearsal. The authors of the scripts had seen 170 of the 614 layouts, which may have helped the scripts.</sub>

**On this examination, the network beats our scripts: 63.2 % against 59.4 % and 58.6 %.** It leads by 4.6 points over those it learned from (2.5 to 6.7), and by 3.9 over the same ones, improved since (1.8 to 6.0). On our last regular test, of more ordinary attacks, the scripts were ahead, within the margin of error: 86.6 % against 85.1 % (1.5 points, −0.1 to 3.0). That was before the correction.

**It has gained 10.1 points on this examination since copying** (7.9 to 12.3). The last 3.1 (1.1 to 5.1) mix 150,000 more battles and a correction, which shows it where its heroes fell: 5.5 points (1.5 to 9.6) on the 617 attacks with a Revive spell, against 2.0 (−0.3 to 4.3) on the others, which is not established. [Every score is listed](../docs/exam.md#the-openings-of-our-own-examination).

**Small steps won a direct test.** A first training, with steps four times larger, was at 54.0 % after 300,996 battles. At about 353,000 battles each, on eight new draws of 2,476 attacks in other villages, they take three stars in 83.9 % of them, against 77.4 % with larger steps and 80.2 % after copying. That is 6.5 points ahead (± 1.3). Each setting was trained once, and the training with larger steps was at a low point.

**What it suggests.** Four things seem to matter: good and varied examples, small steps, many attempts, and careful measurement. This is a working hypothesis: each setting was trained once.

**What it does not show yet**
- Whether smaller steps are better in general: that would take several trainings of each kind.
- Whether the network is better than the scripts in general: on our last regular test, it was slightly behind.
- Whether it still learns from its own battles: since 301,012 of them, none of our reviews on other villages has established a gain.
- What the network gains by rehearsing in the simulator before it attacks.
- What these results are worth in the real game.

**License.** The paper and its figures are under [CC BY 4.0](LICENSE): share and adapt them, and name their author, Clash Playground. It gives no right on the game, its names or its characters, which belong to Supercell.
