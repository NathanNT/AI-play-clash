# Écrire un joueur

[English](player.md) · [L'examen](exam.fr.md) · [Retour au projet](../README.fr.md)

Un joueur, c'est **un fichier Python avec une seule fonction**. Elle est appelée environ trois fois par seconde, tant qu'il reste une carte ou un pouvoir. Elle reçoit ce qu'une personne voit à l'écran, et rend ses ordres.

```python
def play(seen):
    for card in seen["cards"]:
        if card["kind"] == "troop" and card["left"]:
            return [(card["name"], 0, 0)]        # en poser une sur la case x = 0, y = 0
    return []                                    # attendre
```

Essaie le tien avant tout, sur un jeu inventé et un moteur inventé. Rien à installer, une demi-minute :

```sh
python play_exam.py demo --player mine.py
```

Sa note n'y veut rien dire, mais ses erreurs s'y montrent. Il n'y manque que le sort de Rappel et les noms du vrai jeu. Trouve-les ici : dans un vrai examen, une attaque se joue une fois.

Deux exemples pour commencer : [`players/nothing.py`](../players/nothing.py) ne fait rien, [`players/simple.py`](../players/simple.py) attaque par le côté le plus faible avec n'importe quelle armée.

## Ses ordres

| Ordre | Ce qu'il fait |
|---|---|
| `(card, x, y)` | pose une troupe, un héros, un engin de siège ou le château de clan, ou lance un sort. `card` est son nom |
| `(card,)` | touche un héros ou un engin déjà sur le terrain : le héros utilise son pouvoir, l'engin s'ouvre |
| `[]` ou `None` | attend |

- **Les cases** vont de 0 à 49, en `x` et en `y`. Les décimales sont coupées.
- **Un seul doigt.** 0,16 seconde d'une pose à la suivante, 0,24 pour prendre une autre carte ou utiliser un pouvoir. Plusieurs ordres dans une liste sont joués l'un après l'autre, et le joueur ne revoit l'écran qu'une fois qu'ils sont finis : donnes-en peu à la fois. Après les 100 premiers, le reste n'est pas lu.
- **Le doigt n'est pas exact.** Une carte tombe à une case au plus de l'endroit visé.
- **Un ordre refusé ne coûte pas de carte.** Il revient dans `refused` au regard suivant, avec la raison. Il ne prend pas de temps non plus, sauf si c'est le jeu lui-même qui le refuse : le doigt a bougé pour rien.

## Ce qu'il voit

`seen` est un dictionnaire. Ses mots sont en anglais.

| Nom | Ce que c'est |
|---|---|
| `time`, `time_left` | les secondes depuis le début du combat, et jusqu'à sa fin |
| `stars`, `destruction` | le résultat pour l'instant |
| `town_hall`, `my_town_hall` | l'HDV du village, et celui de l'armée |
| `legend` | le réglage de la ligue Légende : `legend_one` (le plus dur), `legend_two`, `legend_three`, ou `None` |
| `buildings` | tout ce qui est construit et se voit : remparts, défenses, le reste. Un bâtiment détruit reste dans la liste, avec `hp` à 0 |
| `open` | la carte, `open[y][x]` : une troupe peut-elle tomber là ? Elle ne change pas quand un bâtiment tombe. Un sort tombe partout |
| `cards` | la barre en bas de l'écran |
| `troops` | tout le monde sur le terrain, des deux côtés, y compris les héros qui défendent le village |
| `spells` | les sorts en cours, les tiens comme ceux de l'adversaire : `name`, `x`, `y`, `radius` |
| `refused` | les ordres refusés depuis le dernier regard : `order`, `why` |
| `memory` | un dictionnaire à toi. Vide au début de chaque attaque, gardé jusqu'à sa fin |
| `seed` | un nombre pour ton propre hasard, le même chaque fois que cette attaque est jouée. Il ne sert qu'à cela |

**Un bâtiment** a `id`, `name`, `class` (`Defense`, `Wall`, `Town Hall`, `Resource`, `Army`...), `level`, la case `x`, `y` de son coin, `width`, `height`, `hp`, `max_hp` (`None` pour les rares choses sans santé), et :
- `mode`, le réglage qui se voit sur la carte, ou `None` : la direction d'un propulseur d'air, une tour de l'enfer simple ou multiple, le sort d'une tour de sorts...
- `supercharge`, de 0 à 2.

**Une carte** a `name`, `kind` (`troop`, `spell`, `hero`, `siege`, `castle` ou `recall`), `level`, `left` (ce qu'il en reste), et `power` : vrai quand on peut la toucher de nouveau, faux dès que le héros ou l'engin a quitté le terrain. Un héros a aussi son équipement, `gear`, et son familier, `pet`. Un engin, ou le château, a ce qu'il transporte, `carries`. Les troupes reprises par un sort de Rappel reviennent comme une carte à part.

**Une troupe** a `id`, `name`, `mine` (à toi ou non), `x`, `y`, `hp`, `max_hp`, `flying`.

**Ce qu'il ne voit pas :**
- les pièges ;
- une défense cachée, tant qu'elle n'est pas touchée. Dans le jeu, elle sort un peu plus tôt, quand une troupe s'approche ;
- ce que contient le château adverse, tant que rien n'en sort ;
- de quel village il s'agit, ni le numéro de l'attaque.

Il est un peu mieux servi qu'une personne sur un point : il lit la santé exacte et la place exacte de chacun.

## Bon à savoir

- **Le combat attend pendant qu'il réfléchit.** Le temps moyen d'une décision est écrit avec les résultats. Un joueur qui ne dit rien pendant cinq minutes est arrêté, et son attaque est reprise ; à la troisième fois, tout s'arrête.
- **S'il tombe en panne, l'attaque continue sans lui, et compte.** L'erreur est écrite avec les résultats, avec la ligne de ton fichier. S'il arrête son propre programme, personne ne peut continuer à sa place : l'attaque est reprise, et à la troisième fois tout s'arrête. Après trois pannes dans ses trois premières attaques, le programme s'arrête.
- **Il est chargé une fois par moteur**, dans son propre programme : lis tes poids en haut du fichier. Seul `memory` passe d'un regard au suivant ; rien ne doit passer d'une attaque à une autre.
- **Ses autres fichiers** font partie de lui : un joueur dont les poids changent est un autre joueur. Les fichiers Python de son dossier qu'il importe sont trouvés tout seuls. Nomme les autres :
  ```python
  FILES = ["weights.bin"]
  ```
- **Son hasard.** Le `random` de Python repart de `seed` à chaque attaque. Fais pareil avec NumPy ou PyTorch, et le même joueur joue deux fois la même attaque de la même façon.
- **Les règles protègent des erreurs, pas de la triche.** Le joueur tourne dans le même programme que l'arbitre : qui veut regarder ailleurs le peut. Publie son code avec sa note.

## Les résultats

Une ligne par attaque :

```json
{"number": 12, "stars": 3, "destruction": 100, "seconds": 96.4, "placed": 71, "refused": 0, "left": 2, "thinking": 4.1}
```

`placed`, `refused` et `left` comptent des cartes : posées, refusées, restantes. `thinking` est en millièmes de seconde. Quand des ordres ont été refusés, `refusals` donne les raisons les plus fréquentes. `again` dit combien de fois le moteur a raté avant que cette attaque puisse être jouée, et `error` ce qui a mis le joueur en panne. La première ligne du fichier dit quel examen, quel joueur et quel moteur c'était.
