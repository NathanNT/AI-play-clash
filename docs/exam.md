# The examination

[Français](exam.fr.md) · [Back to the project](../README.md)

2,048 attacks, written down once and for all, on villages your player never learned from. Each is played once. The score is the share of three stars.

Here, your **player** is the program you want to grade.

- [Draw one](#draw-one) · [Read it](#read-it-five-levels) · [Play it](#play-it) · [The rules of an honest score](#the-rules-of-an-honest-score) · [Compare two scores](#compare-two-scores) · [The forms of the files](#the-forms-of-the-files)

## Draw one

**To see it work first**, on the 15 villages already published with [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine), and with invented armies:

```sh
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
```

This is a demonstration, not a serious examination: far too few villages, and everybody knows them.

**For a real one**, you bring four things. None of them is in this repository.

1. **Villages**, among them many your player never learned from: a folder with one JSON file each ([form](#a-village)). About 900 give the margins of this page, and 300 do almost as well (see the table below). With fewer, each comes back more often and the margins grow. Gathering them is the hard part: we give none, and [a share link of the game is not enough](#a-village). Two kinds of layouts need care. The engine refuses village files taken with a version of the game later than 19.32.4. And those drawn before the Hero Hall existed may be played without their defending heroes: in our own simulator, on the villages concerned, this once gave our scripts 14 points too many. clash-battle-engine gives them their heroes since 27 December 2026. With another engine, leave them out. The program warns you.
2. **Armies**, at least two for each Town Hall, in one file ([form](#an-army)).
3. **The numbers of the game**, read from your own copy. [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/clash-replay/README.md#first-combat) explains how to build its game database. It ends up in `extracts/derived/game-data-19.32.4/game_database`, inside that project.
4. **What your player learned from**: the names of these villages, one per line. Without this list, nothing tells whether it has already seen the examination, and the program warns you. Put the files of these villages in the folder too: this is how near copies are recognised, at the same or an adjacent Town Hall.

**How many villages?** Margin over all 2,048 attacks, in points, for villages spread evenly over the Town Halls, none of them learned:

| Villages you bring | Played, a third being put aside | Margin | At worst |
|---:|---:|---:|---:|
| 100 | 68 | 4.3 | 7.0 |
| 150 | 102 | 3.7 | 5.8 |
| 300 | 204 | 3.0 | 4.4 |
| 600 | 400 | 2.7 | 3.4 |
| 924 | 620 | 2.5 | 3.0 |

If you have them, a fifth thing: **the settings of the game's servers**. With each battle, the servers send numbers that change a few rules. An engine left alone starts with its own. Our examination holds three of them. They belong to the live game, so they are not here. They change almost every battle but hardly the score: in our simulator, over 2,400 attacks, our scripts went from 83.1 to 82.1 %, a gap that chance alone can make (± 1.5). Write yours in a file, `{"name": number}`, and add `--settings settings.json` to `make`. They are sealed with the examination, the same for every attack. Without them, say so next to your score.

```sh
python make_exam.py cards   --database ../clash-battle-engine/extracts/derived/game-data-19.32.4/game_database --out cards.json
python make_exam.py make    --villages villages/ --armies armies.json --cards cards.json --learned learned.txt --out exam.json
python make_exam.py margins exam.json
```

**What the program does**

1. It groups the villages of the same or the next Town Hall that are near copies of each other, even turned, mirrored or shifted.
2. It leaves out every group your player learned from, copies included.
3. It puts a third of the groups aside, for a last confirmation.
4. It lays out the 2,048 attacks with the shares below, and uses each village and each army as often as the others of its Town Hall. An army composed freely shares at most 60 % of its camp with any of yours for that Town Hall; the program says when your cards leave nothing that far.
5. It writes everything that chance decides, then seals the file: a changed examination is refused.

**When are two villages the same one?** At 74 % alike or more.
- The program tries the eight ways to turn or mirror a village, and the shifts that bring the most buildings together.
- A building at the same tile counts for one, at one or two tiles for a quarter. This gives a share for the buildings, one for the traps, one for the walls.
- Buildings weigh 80 % and traps 20 %. Different walls then take away up to a fifth.
- A copy of a copy belongs to the same group.
- Two villages more than one Town Hall apart are not compared: a copy that far away can go unnoticed.

It writes two files. `exam.json` is the examination, with the names of its villages. `exam.secret.json` holds the word every draw starts from, and the names of the villages put aside. **Both stay secret, above all from whoever trains the player.** Publish totals only: a score attack by attack, with the villages, gives the examination away.

The same word, villages, armies and cards give the same examination again, on any computer. The word is drawn at random unless you give one (`--word`, 16 characters at least): anybody who guesses it and has the same villages owns your examination.

**Could this program draw our own examination?** No. It holds neither its word, nor its villages, nor its armies: everything it draws comes from your files and your word. [A test](../tests/test_nothing_of_ours.py) watches which files it opens and checks that it calls nobody. We also gave it our real word and our own list of villages: it found the ones we keep closed no better than chance does.

**The shares**

| | |
|---|---|
| Town Hall of the army | 64 attacks at each of 4 to 8, 96 at 9 to 13, 128 at 14 to 17, 320 at 18, 416 at 19 |
| Village | same Town Hall 1,371, one above 328, one below 109, Legend League 240 |
| Army | as you gave it about 995, with one to three small changes about 645, composed freely 409 |
| Your own castle | usual 63 %; changed, another army's, half full, empty: about 9 % each |
| Enemy castle | full 62 %: known 30 %, a variation of a known one 18 %, random 13 %; empty 29 %; half full 9 % |
| Upgrades | half of the villages and half of the armies are complete, the others in progress: 75 % of the last level on average, walls 70 % |
| Levels in the enemy castle | the best its Town Hall trains six times out of ten, otherwise one or two around, never above what the castle may receive |

**The enemy castle is always full in the Legend League**, because there a defender chooses its troops once and they stay. Elsewhere, one in three is empty. A full castle has no free place left, even in a village that is late on it.

Three differences with our own examination. Ours also upgrades some villages « defences first », an order the public village generator does not have. It holds the three server settings. And its freely composed armies come from another grammar.

The armies composed freely come from a small grammar written for this program: a main force, those who help it, what opens the way, spells and equipment that go together. It is simpler than the one of our own examination, and nobody has measured how strong its armies are.

With missing Town Halls or another number of attacks (`--attacks`), the shares are kept as closely as whole numbers allow, and the program says what is no longer covered.

## Read it: five levels

One examination, 2,048 attacks played once. Each attack has one label, written before anybody plays. The first line that is true decides.

| Level | The attack |
|---|---|
| **Legend** | the rules of the Legend League |
| **Hard** | the village is one Town Hall above the army |
| **Unfamiliar** | the army was composed freely, by the program |
| **Standard** | same Town Hall, the army and its castle as players use them |
| **Varied** | everything else: a changed army, another castle, a village one Town Hall below |

Our own examination follows the same labels. For the free armies, it only left out near twins of the known ones: the rule here is stricter. Yours will have nearly the same numbers: the first three move by a few attacks from one draw to the next.

| | Attacks | Margin between two players |
|---|---:|---:|
| Standard | 512 | 4.7 points |
| Varied | 673 | 4.1 |
| Unfamiliar | 295 | 6.1 |
| Hard | 328 | 5.7 |
| Legend | 240 | 7.3 |
| All | 2,048 | 2.6 |

**A quarter of the attacks of each Town Hall are Standard**, because that level is the one read first. Chance alone gives fewer. The program then takes Varied attacks that miss a single thing, the exact army or its usual castle, and gives it back to them. It chooses them from the word, before anybody plays.

```sh
python make_exam.py score exam.json one.jsonl
```

The program always prints the five together. Do the same when you publish: the Standard level alone would flatter, the Legend level alone would discourage.

## Play it

1. **Write your player**, one file with one function: [how to do it](player.md). Try it on the invented game first.
2. **Prepare [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/clash-replay/README.md#first-combat)**, the engine, in its version of 27 December 2026 or later: this repository has none. An older one prepares some villages without their heroes and some troops at level 1, so the program refuses it. The engine needs your own copy of the game, version 19.32.4, and its page lists the rest: Android NDK r30, then Docker with an Android archive under Linux or WSL2, or an offline Android machine. Add one Python package: `python -m pip install jsonschema==4.25.1`.
3. **Check that every attack can be prepared.** Nothing is played, so nothing of the examination is spent. Count a quarter of an hour with one engine:

   ```sh
   python play_exam.py ready exam.json --engine ../clash-battle-engine --villages villages/
   ```
4. **Play it.**

   ```sh
   python play_exam.py play exam.json --engine ../clash-battle-engine --villages villages/ --player mine.py --out mine.jsonl
   ```

At the end, it prints the five levels and their intervals.

- **Cut it when you like.** Each attack is written as soon as it is over. The same command goes on, and plays none twice.
- **It says nothing of the stars before the end**: a score half read is a temptation to stop there, or to start again.
- **If the engine fails**, the attack is played again. After three tries in all, everything stops, and says why: no attack is ever left out.
- **It refuses to mix.** Another player, another engine or another examination needs another file of results. A village that is not the file the examination was drawn from is refused.
- **`--engines 4`** plays four battles at once. The score should be the same: it was with one engine and with two, on the real one.
- **It never writes over something else.** A file given to `--out` that does not hold results is refused, untouched.
- **Each opening is written down** next to the examination, in `exam.openings.txt`.
- **On a machine with a prepared engine elsewhere**, `--runtime`, `--bundle` or `--android-serial` say where, as in clash-battle-engine.

**What has been checked, and what has not.** On 27 December 2026, this program played 48 attacks with the real engine, on the 15 public villages of clash-battle-engine and with invented armies. Every attack was prepared and played to its end, and one engine or two gave the same battles. A first trial had shown two faults, corrected before this one. **No whole examination has been played yet**, and these villages say nothing of Town Halls 4 to 6. In an earlier trial, with another program preparing the attacks, 256 attacks out of 256 gave the same battle in the public engine of 27 December 2026 and in our own version, instant by instant. They were on the 15 public villages, Town Hall 7 and above, with the same three server settings on both sides: without them, nearly every battle unfolds differently. This has not been repeated with `play_exam.py`. The version of the engine belongs to the score: it is written in the results.

<details><summary>What each attack of the file says, for another engine</summary>

| In the file | What it is |
|---|---|
| `village` | The layout, its Town Hall, and its upgrades. `mode`, `progress`, `wall_progress`, `building_order`, `wall_order`, `progression_range`, `supercharge` and `seed` are the arguments of `generate` in that project's `synthetic_village.py` |
| `battle_modifier` | The Legend League setting, by the name that project gives it, or nothing |
| `army` | The attacker's cards. `upgrades`: complete for its Town Hall, or a share of its upgrades, with a seed. `mode`: whether the Grand Warden walks or flies. Tell your engine: left unsaid, he walks under a flying army |
| `own_castle` | Troops, spells and siege machine, each with its level |
| `hidden` | The troops of the enemy castle with their levels (see below), the random seed of the battle (`timestamp` in the battle documents of clash-battle-engine), a late start of 0 to 39 ticks of 16 ms, and the seed of the hand |
| `server_settings`, at the top of the file | The settings of the game's servers, if you gave any. In the battle documents of clash-battle-engine, they go into the block `KillSwitches` of `globals`, which is empty in its examples |

**The enemy castle** is written once for each level it may have, the best first, because a village in progress may be late on it. Build the village, look at its castle, and take the entry of `castles` with the same `level` (the first is 1; clash-battle-engine counts from 0). Never cut a bigger one down: that leaves holes, and troops at a level this castle cannot receive.

**The hand** is [`exam/hand.py`](../exam/hand.py), a few lines long: the misses must be the same for everybody. The rest of the rules is in [`exam/referee.py`](../exam/referee.py), which knows no engine. To plug in another one, write what [`exam/engine.py`](../exam/engine.py) does for this one: prepare an attack, and answer `live_step`.

</details>

## The rules of an honest score

1. **One attack per situation, the first.** A failure of the program is played again; a bad attack is not.
2. **The player sees what a human sees.** Nothing of `hidden`, no trap, no hidden defence before it shows.
3. **A human hand**: one finger, about six placements a second at most, and a look every third of a second.
4. **No rehearsal.** A player that simulates before attacking, searches for a plan or chooses its army plays in a separate table, « with preparation », with its number of simulated battles. The two tables are never mixed.
5. **The examination may be taken during training, but no score chooses a player, a setting or a stopping point.** Other tests, on other villages, do that. Every opening is counted and published, good or bad.
6. **A score that has made one of these three choices ends the examination.** Draw another.

**Has the player learned the examination by heart?** Two checks.

- Before: `make_exam.py check exam.json --learned learned.txt --villages villages/ --cards cards.json` stops when a village of the examination, or a near copy at the same or an adjacent Town Hall, is among those learned.
- After: draw a second examination from the villages put aside and play it once. Copy the files listed under `put_aside` in `exam.secret.json` into a new folder, `aside/`, then:

  ```sh
  python make_exam.py make --villages aside/ --armies armies.json --cards cards.json --closed 0 --out second.json
  ```

  Have [`players/simple.py`](../players/simple.py) play both too. A player whose lead over it falls by more than five points probably knew the first examination.

## The openings of our own examination

Fourteen so far, all listed here. The four in bold are in the table of [the results](results.md). The rules that choose a player, a setting or a stopping point read other tests, on other villages. These scores were known when we changed what would follow a tie between two trainings, but there was no tie: see below. On 28 December, we also removed a rule written a few hours earlier, which would have ended the second training at 600,000 attacks without a proven gain. We first proposed to loosen it before the score at 450,488 was known, from a review on other villages, then removed it once that score was known. It would have stopped the training: at 602,024 attacks, the review shows no proven gain. The same day, also knowing that score, we extended this training to about a million attacks, beyond the budget set in advance. A third of the villages set aside for this examination is kept for a last confirmation, and no score has been taken there. The low score of our scripts in the Legend League (17 %) was, however, one of our reasons to improve them, on other villages, with a judgement made elsewhere than on the examination.

| December 2026 | Who played | All five levels |
|---|---|---:|
| 25 | our network, after a first pass over its examples | 48.1 % (45.5–50.8) |
| 25 | an older network, on every army | 36.6 % (33.5–40.0) |
| 25 | another older network, on every army | 36.2 % (33.0–39.4) |
| 25 | a smaller network, which had learned eight armies only | 25.0 % (22.4–27.9) |
| 26 | **our network, copying finished** | 53.2 % (50.6–55.8) |
| 26 | in reinforcement learning, after 105,452 attacks | 53.3 % (50.6–55.9) |
| 26 | the best one until then on another, smaller test, after 11,264 attacks | 53.6 % (51.0–56.3) |
| 26 | in reinforcement learning, after 150,504 attacks | 55.6 % (53.2–58.1) |
| 27 | in reinforcement learning, after 300,996 attacks | 54.0 % (51.6–56.5) |
| 27 | a second training with smaller steps, after 301,012 attacks | 56.0 % (53.7–58.3) |
| 28 | **the same training, after 450,488 attacks** | 60.5 % (58.2–62.8) |
| 28 | **the same training, after 601,000 attacks** | 60.2 % (57.8–62.5) |
| 29 | **the same training, after 750,496 attacks, with a correction of its sight** | 63.2 % (60.9–65.6) |
| 30 | the final player, the same network with rehearsal, up to 128 tries | 73.0 % (71.1–75.1) |

- **The first training, with larger steps, has not shown a gain.** After 150,504 attacks, it stood 2.4 points above the finished copy (0.3 to 4.6). The next stage did not confirm it: no visible gap. Among several openings, one gap of this size can come from luck alone. This training has since stopped by itself, after 375,732 attacks, by a rule set before it started.
- **The second training stands 10.1 points above the finished copy** (7.9 to 12.3). It left from the network of 150,504 attacks. After 301,012, it stood 2.8 points above the finished copy (0.8 to 4.9). After 450,488, it stood 7.3 points above it (5.1 to 9.5), and 4.5 above itself at 301,012 (2.5 to 6.5). After 601,000, no gap showed with itself at 450,488 (−0.3 point, −2.4 to 1.7). After 750,496, with the correction, it stands 3.1 points above itself at 601,000 (1.1 to 5.1).
- **The correction entered on 29 December, after 675,752 attacks.** Until then, a fallen hero vanished from what the network sees, and it often cast its Revive spell far from the place. A small part, fitted on Revive spells cast by our scripts and fixed since, now shows it where its heroes fell. It only changes where this spell lands. It was tested first, on other villages. No rule written in advance planned it: we decided on it on 28 December, knowing the score at 450,488, before any corrected network was graded.
- **The last gain mixes this correction and what the network learned.** On the 617 attacks with a Revive spell: 5.5 points (1.5 to 9.6). On the 1,431 others, where it cannot act directly: 2.0 (−0.3 to 4.3), which is not established. As the network now trains with it, a small indirect effect remains possible there.
- **Our reviews, on other villages, have established no gain since 301,012 attacks**: 1.4 points (± 1.4), then 0.3 (± 1.3), then −0.5 (± 1.2) since the correction.
- **The Hard level moves a lot**: 26 % (21–30) after 450,488 attacks, 19 % (15–24) after 601,000, 24 % (19–28) after 750,496.
- **This training stopped four times by itself**, the last time after 750,496 attacks: it was considering fewer than three places to enter on average. We had decided before the first stop to start it again.
- **On this examination, its lead over our scripts is now beyond the margin of error**: 4.6 points over those it learned from (2.5 to 6.7), and 3.9 over the improved ones (1.8 to 6.0). At the two readings before, the lead was within it. It is clearest in the Legend League, 28 % (23–34) against 17 % and 20 %. The network is also ahead at the Varied level, 79 % (76–82) against 74 % and 75 %, less certainly.
- **On our last regular test, the scripts were ahead, within the margin of error**: 86.6 % against 85.1 % for the network of 602,024 attacks, over 5,320 more ordinary attacks on other villages, with the 90 armies (1.5 points, −0.1 to 3.0). At 450,488, the gap was 2.7 points (1.2 to 4.3). Most of the gap came from Town Hall 19. This test has not been played since the correction. The scripts were partly developed on these villages.
- **The second training also won a direct test**, on the evening of 27 December, at about 353,000 attacks each. On eight new draws of 2,476 attacks, on other villages, it takes three stars in 83.9 % of them, against 77.4 % for the first training and 80.2 % for the finished copy. It leads the first one in all eight draws, by 6.5 points overall (± 1.3), and the copy by 3.7 (± 1.2). Training goes on from it.
- **What this test does not say.** It separates two networks, not two settings: each was trained once, and the first one was at a low point. It has no village above the army's level and no Legend League attack, so its scores do not compare with the table.
- **The rule of this test was written before the second training began.** On 27 December, when the scores of the table were already known, we changed twice what would follow a tie, each time in favour of the second training. The second change came while the test was under way, before any result was read. As there was no tie, these changes played no part.
- A third training did less well in the same direct test, and we stopped it on 28 December: [the paper](../paper/) gives its result. We stopped a fourth the same day, after 501,672 attacks and before its direct test: we do not know whether it helps.
- The two older networks had already learned half of these villages. The others had learned none.
- Our scripts and a very simple attack played it too, several times, also to check that the same attack gives the same battle.
- **The improved scripts played it once**, on 27 December: 59.4 % (57.1–61.9) in all, and 20 % (15–24) in the Legend League, where no gap with the old ones shows (2.5 points, −0.4 to 5.4). That table keeps the old ones, which played the examples of our network.

## Compare two scores

**On the same examination: directly.** Both players meet the same attacks.

```sh
python make_exam.py compare exam.json one.jsonl two.jsonl
```

The interval draws whole groups of villages again, since attacks on one village go together. If it holds zero, the two players are not told apart. Read the last line first: among so many lines, chance alone may mark one. Over 2,048 attacks on some 600 villages, the margin is 2.6 points, 3.4 at worst. A true gap must reach 3.8 to 4.9 points to be seen eight times out of ten. A single level needs a larger one: `make_exam.py margins` says how much for your examination.

<details><summary>How the margin is computed</summary>

For *n* attacks, margin = 1.96 × 52.5 / √*n* × √(1 + *a* × (*m* − 1)).

- 52.5 points is how much the difference of two of our players varied from one attack to the next.
- *m* is the number of attacks on a same village, averaged over the attacks.
- *a* says how much attacks on one village look alike: 0.05 in the usual case, 0.17 at worst.

Your players may differ from ours. After `compare`, trust its interval.

</details>

**On two examinations: never as they are.** Have the *same* third player play both, and compare each player's lead over it. [`players/simple.py`](../players/simple.py) will do: it is the same for everybody. Even so, count five points before believing a difference.

**What to publish with a score**

| Player | Standard | Varied | Unfamiliar | Hard | Legend | All, with its margin | Lead over `simple.py` | Preparation | Examination | Engine |
|---|---|---|---|---|---|---|---|---|---|---|
| name and version | % | % | % | % | % | % ± points | points | none, or battles per attack | first 12 characters of its seal | version |

## The forms of the files

### A village

Three ways to bring one:

- **draw it** in the [village editor](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/village-viewer/README.md) of clash-battle-engine, then **Export JSON**;
- take a file in that project's own form;
- write it yourself:

```json
{"town_hall": 12, "objects": [{"data": 1000001, "x": 22, "y": 22}, {"data": 1000010, "x": 18, "y": 19}]}
```

`data` is the game's number of the building or trap, `x` and `y` the tile of its corner. You will find these numbers under `names` in `cards.json`, once it is made. The name of the file is the name of the village.

A **share link of the game is not enough**: it holds an identifier, not the village. Turning it into a layout means asking the game's servers from a signed-in account, and neither project does that for you.

### An army

[Two examples](../examples/armies.json). `units` and `spells` count cards by their name in `cards.json`. Names change from one version of the game to the next: these two follow version 19.32.4. The siege machine is in `castle`: an empty castle has none.

A hero has:
- `gear`, two pieces of equipment, from the first day: at Town Halls 4 to 7 the King wears the two he comes with;
- `pet`, a name or `null`;
- `mode`, `"ground"` or `"air"`, for the Grand Warden only.

The program refuses an army the game would refuse, and says why: too many heroes for the Town Hall, more than two kinds of super troops, a pet used twice, the equipment of another hero...

### Results

`play_exam.py` writes them: [what each line says](player.md#the-results). From another program, one line for each attack is enough, all of them:

```json
{"number": 0, "stars": 3, "destruction": 100}
```
