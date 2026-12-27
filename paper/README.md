# The paper

[Français](README.fr.md) · [Back to the project](../README.md)

***Learning to Attack in Clash of Clans with Reinforcement Learning.*** Technical report, second version, 27 December 2026, training in progress.

**[Read the PDF](paper.pdf)** (13 pages, in English)

**In short.** One network learns to attack villages with 90 armies, in a simulator built on the game's own combat engine. It sees only what a player sees: no trap, no troop of the clan castle. It copies attacks played by scripts, then learns from its own battles.

| Player | Three-star attacks | 95 % interval |
|---|---:|---:|
| After copying | 53.2 % | 50.6 to 55.8 |
| Then 300,996 battles of its own | 54.0 % | 51.6 to 56.5 |
| **Or 301,012 battles, with steps four times smaller** | **56.0 %** | 53.7 to 58.3 |
| The scripts | 58.6 % | 56.4 to 61.1 |

<sub>2,048 simulated attacks on villages the network never learned from. One attempt each, without rehearsal. The authors of the scripts had seen 170 of the 614 layouts, which may have helped the scripts.</sub>

**Smaller steps also win a direct test.** At about 353,000 battles each, on eight new draws of 2,476 attacks in other villages, they take three stars in 83.9 % of them, against 77.4 % with larger steps and 80.2 % after copying. That is 6.5 points ahead (± 1.3). Each setting was trained once, and the training with larger steps was at a low point.

**What it suggests.** Four things seem to matter: good and varied examples, small steps, many attempts, and careful measurement. This is a working hypothesis: each setting was trained once.

**What it does not show yet**
- Whether smaller steps are better in general: that would take several trainings of each kind.
- Whether the gain lasts.
- What the network gains by rehearsing in the simulator before it attacks.
- What these results are worth in the real game.

**License.** The paper and its figures are under [CC BY 4.0](LICENSE): share and adapt them, and name their author, Clash Playground. It gives no right on the game, its names or its characters, which belong to Supercell.
