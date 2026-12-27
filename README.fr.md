<h1 align="center">AI play Clash</h1>

<p align="center"><strong>Un réseau de neurones apprend à attaquer dans Clash of Clans : d'abord en copiant, puis avec ses propres combats.</strong><br>Il attaque seul des villages qu'il n'a jamais appris, sans savoir où sont les pièges.</p>

<p align="center">Ici, il n'y a pas de parties jouées par des gens pour apprendre. Des agents d'IA écrivent donc des scripts d'attaque,<br>un simulateur garde les bonnes attaques qu'ils jouent, et un seul petit réseau les apprend.</p>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="Une attaque simulée sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par la gauche et traverse tout le village. Plus rien ne tient debout au bout de 64 secondes : trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub>Une attaque gagnée, choisie pour sa réussite parmi 138 que nos scripts ont jouées pour cette image. Jouée par un script, pas par le réseau. Dessinée par notre propre code.<br>En rouge : les défenses. Points bleus : l'armée. Points jaunes : les héros. Cercles : les sorts. Lettres : noms abrégés, en anglais, des bâtiments et des héros.</sub></p>

<p align="center"><a href="README.md">English</a> · <a href="paper/README.fr.md">Le papier</a> · <a href="docs/exam.fr.md">Tirer ton propre examen</a> · <a href="docs/player.fr.md">Écrire un joueur</a> · <a href="DISCLAIMER.fr.md">Avertissement</a></p>

> [!NOTE]
> **Entraînement en cours.** Ce sont les résultats du 27 décembre 2026. Ils vont changer.

## La note

<h3 align="center">Le réseau : 56 % d'attaques à trois étoiles. Les scripts dont il a appris : 59 %</h3>

Un seul examen de 2 048 attaques, un essai chacune, lu à cinq niveaux toujours montrés ensemble.

| Niveau | L'attaque | Après la copie | Puis ses propres combats | Pareil, à plus petits pas | Les scripts |
|---|---|---:|---:|---:|---:|
| **Standard** | une armée telle que les joueurs l'utilisent, un village du même HDV | 72 %<br>(68–76) | 71 %<br>(67–75) | 76 %<br>(72–80) | 80 %<br>(77–84) |
| **Varié** | une armée modifiée, un autre château, ou un village un HDV en dessous | 70 %<br>(66–73) | 67 %<br>(64–71) | 70 %<br>(67–74) | 74 %<br>(70–77) |
| **Inconnu** | une armée composée par un programme | 56 %<br>(50–62) | 61 %<br>(56–67) | 60 %<br>(54–65) | 63 %<br>(58–69) |
| **Difficile** | un village un HDV au-dessus | 13 %<br>(10–17) | 18 %<br>(13–22) | 19 %<br>(15–23) | 20 %<br>(16–24) |
| **Légende** | les règles de la ligue Légende | 18 %<br>(14–23) | 20 %<br>(15–25) | 20 %<br>(15–25) | 17 %<br>(13–21) |
| **Tout** | 2 048 attaques | **53 %**<br>(51–56) | **54 %**<br>(52–57) | **56 %**<br>(54–58) | **59 %**<br>(56–61) |

<sub>Part des attaques à trois étoiles, intervalle à 95 % entre parenthèses. Les deux entraînements par ses propres combats sont lus après environ 300 000 d'entre eux. Le premier est le principal. Personne, scripts compris, n'essaie une attaque dans le simulateur avant de la jouer.</sub>

- **56 %, c'est le meilleur de deux entraînements : un indice de progrès, pas une preuve.** C'est 2,8 points de plus que la copie seule (0,8 à 4,9), mais chaque entraînement n'a été fait qu'une fois. Le principal est à 54 % : il semblait lui aussi devant à mi-chemin, puis il est retombé.
- **Il est encore derrière ses scripts**, de 2,6 points (0,6 à 4,7).
- **Tout est simulé.** Aucun combat d'ici n'a été comparé à un vrai combat dans le jeu.
- **Personne à l'extérieur ne peut vérifier ces notes**, car notre examen reste fermé. [Le papier](paper/README.fr.md) donne les autres limites.

## Comment il apprend

Un seul réseau de 4 millions de paramètres joue les 90 armées qu'il a apprises, et des nouvelles. Il voit ce que voit un joueur, et décide quoi poser, où et quand.

1. **Des agents d'IA écrivent des scripts, et le simulateur trie leurs attaques.** Chaque script joue un type d'armée. Une attaque ne devient un exemple que si son plan gagne au moins six nouveaux combats sur huit. *Fait.*
2. **Le réseau copie ces exemples.** *Fait : la première colonne.*
3. **Il joue, et apprend de ses propres combats.** Quatre attaques sur la même situation sont comparées, pour juger un choix à ce qu'il change. *En cours depuis le 26 décembre 2026 : les deux colonnes suivantes.*

<p align="center"><img src="docs/images/four-views.png" width="560" alt="Le même combat simulé, dessiné quatre fois vu du dessus : les chemins des héros, le danger de chaque case, les tirs à la seconde 16, et où l'armée a perdu sa vie"></p>
<p align="center"><sub>Comment on lit le combat d'un script, pour comprendre ce qui a raté et l'améliorer : les chemins des héros, le danger de chaque case, qui tire sur qui, et où l'armée a pris ses dégâts.</sub></p>

## Essayer les outils en une minute

Python 3.11 ou plus, rien à installer. Sous Linux, la commande s'appelle souvent `python3`.

```sh
git clone https://github.com/NathanNT/AI-play-clash
git clone https://github.com/NathanNT/clash-battle-engine
cd AI-play-clash
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
python play_exam.py demo
```

La première commande tire un examen de 128 attaques sur 15 villages publics. La seconde fait attaquer deux petits joueurs dans un jeu inventé, et les compare.

**Ensuite, apporte les tiens :**

- **Ton joueur** est [une seule fonction Python](docs/player.fr.md) : elle reçoit ce qu'une personne voit, et rend ses ordres. `python play_exam.py demo --player mine.py` l'essaie dans le jeu inventé.
- **Ton examen** de 2 048 attaques demande tes armées, ta copie du jeu, et tes propres fichiers de villages, 300 ou plus. [Comment le tirer](docs/exam.fr.md). Réunir les villages est le plus dur : nous n'en donnons aucun, et un lien de partage du jeu ne suffit pas. Ses notes ne se comparent pas au tableau du dessus, car les villages sont différents.

> [!IMPORTANT]
> **`play_exam.py` n'a été essayé qu'en petit avec le vrai moteur du jeu** : 48 attaques sur les 15 villages publics, le 27 décembre 2026. Aucun examen entier n'a encore été joué avec lui. Pour un vrai examen, il lui faut [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine) du 27 décembre 2026 ou plus récent, préparé avec ta propre copie du jeu, version 19.32.4. Les fichiers de villages pris avec une version plus récente du jeu sont refusés.

## Ce qui est ici, et ce qui n'y est pas

**Ici :** [le papier](paper/README.fr.md), [le programme qui tire un examen](make_exam.py), [celui qui le fait jouer à un joueur](play_exam.py), [deux petits joueurs](players/) pour commencer, et leurs modes d'emploi.

**Pas ici :** les poids, les exemples, les scripts, le code d'apprentissage, notre propre version du moteur et notre propre examen. Un joueur qui a vu son examen ne l'a pas réussi. Les programmes ne contiennent aucun de nos villages, aucune de nos armées, aucun de nos tirages, et [un essai](tests/test_nothing_of_ours.py) vérifie que celui qui tire l'examen ne lit que tes fichiers.

## Ce n'est pas un robot

Rien ici ne se connecte au jeu, ne lit son écran ni ne joue à la place de quelqu'un, et nous refuserons les contributions qui le font. Supercell l'interdit. [Lire l'avertissement](DISCLAIMER.fr.md).

---

Ce contenu n'est pas officiel et n'est pas soutenu par Supercell. Pour en savoir plus, voir le [règlement de Supercell sur les contenus créés par les fans](https://supercell.com/en/fan-content-policy/fr/).

[Licence MIT](LICENSE) pour le code et les textes de ce dépôt, [CC BY 4.0](paper/LICENSE) pour le papier et ses figures.
