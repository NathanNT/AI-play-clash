# Write a player

[Français](player.fr.md) · [The examination](exam.md) · [Back to the project](../README.md)

A player is **one Python file with one function**. The function is called about three times a second, as long as a card or a power is left. It receives what a person sees on the screen, and returns its orders.

```python
def play(seen):
    for card in seen["cards"]:
        if card["kind"] == "troop" and card["left"]:
            return [(card["name"], 0, 0)]        # put one of them on the tile x = 0, y = 0
    return []                                    # wait
```

Try yours before anything else, on an invented game and an invented engine. Nothing to install, half a minute:

```sh
python play_exam.py demo --player mine.py
```

Its score there says nothing, but its mistakes show up. Only the Recall spell and the names of the real game are missing. Find them here: on a real examination, an attack is played once.

Two examples to start from: [`players/nothing.py`](../players/nothing.py) does nothing, [`players/simple.py`](../players/simple.py) attacks from the weakest side with any army.

## Its orders

| Order | What it does |
|---|---|
| `(card, x, y)` | puts one troop, a hero, a siege machine or the Clan Castle, or casts a spell. `card` is its name |
| `(card,)` | touches a hero or a machine already on the field: the hero uses its ability, the machine opens |
| `[]` or `None` | waits |

- **Tiles** go from 0 to 49, in `x` and in `y`. Decimals are cut.
- **One finger.** 0.16 seconds from one placement to the next, 0.24 to take another card or use an ability. Several orders in one list are played one after the other, and the player only sees again once they are done: give a few at a time. After the first 100, the rest is not read.
- **The finger is not exact.** A card lands up to one tile away from where it was aimed.
- **A refused order costs no card.** It comes back in `refused` at the next look, with the reason. It takes no time either, unless the game itself refuses it: the finger has moved for nothing.

## What it sees

`seen` is a dictionary.

| Name | What it is |
|---|---|
| `time`, `time_left` | seconds since the battle began, and until it ends |
| `stars`, `destruction` | the score so far |
| `town_hall`, `my_town_hall` | of the village, and of the army |
| `legend` | the Legend League setting: `legend_one` (the hardest), `legend_two`, `legend_three`, or `None` |
| `buildings` | everything built that shows: walls, defences, the rest. A destroyed one stays in the list, with `hp` 0 |
| `open` | the map, `open[y][x]`: may a troop land there? It does not change when a building falls. A spell lands anywhere |
| `cards` | the bar at the bottom of the screen |
| `troops` | everybody on the field, on both sides, the heroes who defend the village included |
| `spells` | the spells at work, yours and the enemy's alike: `name`, `x`, `y`, `radius` |
| `refused` | orders refused since the last look: `order`, `why` |
| `memory` | a dictionary of yours. Empty at the start of each attack, kept until its end |
| `seed` | a number for your own chance, the same each time this attack is played. It is there for that only |

**A building** has `id`, `name`, `class` (`Defense`, `Wall`, `Town Hall`, `Resource`, `Army`...), `level`, the tile `x`, `y` of its corner, `width`, `height`, `hp`, `max_hp` (`None` for the rare thing without health), and:
- `mode`, the setting one sees on the map, or `None`: the direction of an Air Sweeper, a single or multiple Inferno Tower, the spell of a Spell Tower...
- `supercharge`, 0 to 2.

**A card** has `name`, `kind` (`troop`, `spell`, `hero`, `siege`, `castle` or `recall`), `level`, `left`, and `power`: true when it can be touched again, false once the hero or the machine has left the field. A hero also has its `gear` and its `pet`. A machine, or the castle, has what it `carries`. Troops taken back by a Recall spell return as a card of their own.

**A troop** has `id`, `name`, `mine`, `x`, `y`, `hp`, `max_hp`, `flying`.

**What it does not see:**
- the traps;
- a hidden defence, until it is hit. In the game it rises a little earlier, when a troop comes close;
- what the enemy castle holds, until it comes out;
- which village it is, or the number of the attack.

It is a little better off than a person on one point: it reads the exact health and the exact place of everybody.

## Good to know

- **The battle waits while it thinks.** The mean time of a decision is written with the results. A player that says nothing for five minutes is stopped, and its attack is tried again; the third time, everything stops.
- **If it breaks down, the attack goes on without it, and counts.** The error is written with the results, with the line of your file. If it ends its own program instead, nobody can go on in its place: the attack is tried again, and the third time everything stops. After three failures in its first three attacks, the program stops.
- **It is loaded once for each engine**, in its own program: read your weights at the top of the file. Only `memory` goes from one look to the next; nothing should go from one attack to another.
- **Its other files** are part of it: a player whose weights change is another player. The Python files of its folder that it imports are found alone. Name the others:
  ```python
  FILES = ["weights.bin"]
  ```
- **Its chance.** Python's `random` starts from `seed` at each attack. Do the same with NumPy or PyTorch, and the same player plays the same attack twice alike.
- **The rules protect from mistakes, not from cheating.** The player runs in the same program as the referee: whoever wants to look elsewhere can. Publish its code with its score.

## The results

One line for each attack:

```json
{"number": 12, "stars": 3, "destruction": 100, "seconds": 96.4, "placed": 71, "refused": 0, "left": 2, "thinking": 4.1}
```

`placed`, `refused` and `left` count cards; `thinking` is in thousandths of a second. When orders were refused, `refusals` gives the most frequent reasons. `again` says how many times the engine failed before this attack could be played, and `error` what broke the player down. The first line of the file says which examination, which player and which engine it was.
