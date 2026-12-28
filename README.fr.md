<h1 align="center">AI play Clash</h1>

<p align="center"><strong>Un petit réseau de neurones apprend à attaquer dans Clash of Clans : d'abord en copiant, puis avec ses propres combats.</strong><br>Il attaque seul des villages qu'il n'a jamais appris, sans savoir où sont les pièges.</p>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="Une attaque simulée, jouée par le réseau sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par le bas, prend le centre, puis le reste. Plus rien ne tient debout au bout de 81 secondes : trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub><strong>Jouée par le réseau lui-même, sur un village qu'il n'a jamais appris</strong>, tel qu'il était après 301 012 combats à lui. Choisie parmi 83 attaques qu'il a jouées sur ce village pour cette image, dont 56 à trois étoiles. Simulée, et dessinée par notre propre code.<br>En rouge : les défenses. Points bleus : l'armée. Points jaunes : les héros. Cercles : les sorts. Lettres : noms abrégés, en anglais, des bâtiments et des héros.</sub></p>

<p align="center"><a href="README.md">English</a> · <a href="paper/README.fr.md">Le papier</a> · <a href="docs/exam.fr.md">Tirer ton propre examen</a> · <a href="docs/player.fr.md">Écrire un joueur</a> · <a href="DISCLAIMER.fr.md">Avertissement</a></p>

<p align="center"><strong>Le réseau apprend à attaquer avec <a href="https://github.com/NathanNT/clash-battle-engine/blob/main/docs/README.fr.md">Clash Battle Engine</a></strong> : ses combats sont simulés hors ligne, par le moteur de combat du jeu.</p>

## Est-ce qu'il joue bien ?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/numbers.fr-dark.svg"><img src="docs/images/numbers.fr-light.svg" width="760" alt="Niveau Standard, une attaque ordinaire : 80 % de trois étoiles, 94 % de deux étoiles ou plus, 2,73 étoiles en moyenne sur 3"></picture></p>

<p align="center"><strong>Sur l'examen entier, niveaux difficiles compris, il bat nos scripts : 60,5 % de trois étoiles, contre 59,4 % et 58,6 %.</strong><br>58,6 % pour les scripts dont il a appris, 59,4 % pour les mêmes, améliorés depuis.</p>

<p align="center">Au niveau Standard, une armée telle que les joueurs l'utilisent attaque un village du même HDV que le réseau n'a jamais appris.<br>Un seul essai, sans répétition, pièges cachés. En moyenne, 97,3 % du village est détruit.</p>

<p align="center"><sub>512 attaques simulées. Standard est l'un des cinq niveaux de l'examen plus bas, et le plus facile. Intervalles à 95 % : 76 à 84 % pour trois étoiles, 91 à 96 % pour deux étoiles ou plus.</sub></p>

**Un seul réseau fait tout cela.** Il a 4 millions de paramètres, et joue les 90 armées qu'il a apprises, de l'HDV 4 à l'HDV 19. Avec des armées nouvelles, composées par un programme, il fait encore 65 % de trois étoiles.

> [!NOTE]
> **Entraînement en cours.** Ce sont les résultats du 28 décembre 2026. Ils vont changer.

## L'examen entier

<h3 align="center">Cinq niveaux, de l'ordinaire au très difficile : 60,5 % d'attaques à trois étoiles. Les scripts : 58,6 %</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/progress.fr-dark.svg"><img src="docs/images/progress.fr-light.svg" width="760" alt="Attaques à trois étoiles sur l'examen entier. Une attaque simple pour toutes les armées : 16,0 %. Notre meilleur ancien réseau : 36,6 %. Ce réseau, après la copie : 53,2 %. Après 301 012 combats à lui : 56,0 %. Après 450 488 : 60,5 %. Les scripts dont il a appris : 58,6 %"></picture></p>

<p align="center"><sub>Part des attaques à trois étoiles. Les mêmes 2 048 attaques pour tous, un essai chacune.</sub></p>

**En 150 000 combats de plus, il a gagné 4,5 points** à cet examen (2,5 à 6,5) : de 56,0 à 60,5 %.

Le niveau Standard est une attaque ordinaire. Les autres changent l'armée, en composent une nouvelle, montent d'un HDV, ou suivent les règles de la ligue Légende. Les cinq sont toujours montrés ensemble :

| Niveau | L'attaque | Après la copie | Après 301 012 combats à lui | Après 450 488 | Les scripts |
|---|---|---:|---:|---:|---:|
| **Standard** | une armée telle que les joueurs l'utilisent, un village du même HDV | 72 %<br>(68–76) | 76 %<br>(72–80) | 80 %<br>(76–84) | 80 %<br>(77–84) |
| **Varié** | une armée modifiée, un autre château, ou un village un HDV en dessous | 70 %<br>(66–73) | 70 %<br>(67–74) | 73 %<br>(69–76) | 74 %<br>(70–77) |
| **Inconnu** | une armée composée par un programme | 56 %<br>(50–62) | 60 %<br>(54–65) | 65 %<br>(60–71) | 63 %<br>(58–69) |
| **Difficile** | un village un HDV au-dessus | 13 %<br>(10–17) | 19 %<br>(15–23) | 26 %<br>(21–30) | 20 %<br>(15–24) |
| **Légende** | les règles de la ligue Légende | 18 %<br>(14–23) | 20 %<br>(15–25) | 27 %<br>(20–33) | 17 %<br>(13–21) |
| **Tout** | 2 048 attaques | **53,2 %**<br>(50,6⁠–⁠55,8) | **56,0 %**<br>(53,7⁠–⁠58,3) | **60,5 %**<br>(58,2⁠–⁠62,8) | **58,6 %**<br>(56,4⁠–⁠61,1) |

<sub>Part des attaques à trois étoiles, intervalle à 95 % entre parenthèses. C'est le même réseau, lu trois fois. Un entraînement plus ancien, à plus grands pas, était à 54,0 % après 300 996 combats, et s'est arrêté depuis : <a href="docs/exam.fr.md#les-ouvertures-de-notre-propre-examen">toutes les notes prises sont dans cette liste</a>. Personne, scripts compris, n'essaie une attaque dans le simulateur avant de la jouer.</sub>

**Son avance vient des attaques les plus difficiles :** 26 % contre 20 % un HDV au-dessus, et 27 % contre 17 % en ligue Légende. Sur les attaques ordinaires, l'examen ne les départage pas, et notre test habituel met les scripts devant.

## La recette

C'est ce que suggèrent nos essais. Chacun n'a été fait qu'une fois, c'est donc une hypothèse de travail : la partie 10 [du papier](paper/README.fr.md) donne les détails.

1. **D'abord des exemples bons et variés.** Copier des attaques vérifiées dans le simulateur, avec 90 armées, a suffi pour atteindre 53 %. Nos anciens réseaux, formés par un joueur plus faible, se sont arrêtés à 37 % après plus d'un million de combats à eux. Le réseau lui-même a aussi changé entre-temps.
2. **De petits pas, et beaucoup de combats.** Une attaque seule doit beaucoup à la chance. À petits pas, le réseau fait la moyenne sur plus de combats avant de bouger beaucoup, ce qui enlève une bonne part du bruit. Dans un test direct, sur d'autres villages, ils ont gagné : 83,9 % de trois étoiles, contre 77,4 % à plus grands pas et 80,2 % pour la copie seule.
3. **Du temps et beaucoup d'essais.** Ils ne servent qu'une fois les deux premières choses en place. À petits pas, environ 150 000 combats de plus ont mené le réseau de 56,0 à 60,5 %.
4. **Bien mesurer.** Une note seule trompe : notre premier entraînement, à plus grands pas, semblait devant la copie seule de 2,4 points à une étape, et de 0,8 seulement à la suivante.

## Comment il apprend

Ici, il n'y a pas de parties jouées par des gens pour apprendre. Des agents d'IA écrivent donc des scripts d'attaque, un simulateur garde les bonnes attaques qu'ils jouent, et le réseau les apprend. Il voit ce que voit un joueur, et décide quoi poser, où et quand.

1. **Des agents d'IA écrivent des scripts, et le simulateur trie leurs attaques.** Chaque script joue un type d'armée. Une attaque ne devient un exemple que si son plan gagne au moins six nouveaux combats sur huit. *Fait.*
2. **Le réseau copie ces exemples.** *Fait.*
3. **Il joue, et apprend de ses propres combats.** Quatre attaques sur la même situation sont comparées, pour juger un choix à ce qu'il change. *En cours depuis le 26 décembre 2026.*

<p align="center"><img src="docs/images/four-views.png" width="560" alt="Le même combat simulé, dessiné quatre fois vu du dessus : les chemins des héros, le danger de chaque case, les tirs à la seconde 16, et où l'armée a perdu sa vie"></p>
<p align="center"><sub>Comment on lit le combat d'un script, pour comprendre ce qui a raté et l'améliorer : les chemins des héros, le danger de chaque case, qui tire sur qui, et où l'armée a pris ses dégâts.</sub></p>

## Ce qu'il faut garder en tête

- **Tout est simulé.** Aucun combat d'ici n'a été comparé à un vrai combat dans le jeu.
- **Il bat nos scripts à cet examen, ce qui n'en fait pas le meilleur joueur partout.** Il a 1,9 point d'avance sur ceux dont il a appris (−0,3 à 4,0), et 1,1 sur les scripts améliorés (−1,0 à 3,2) : d'autres attaques pourraient inverser l'ordre.
- **À notre test habituel, les scripts restent devant** : 86,6 % contre 83,9 %, sur 5 320 attaques plus ordinaires dans d'autres villages, avec les 90 armées (2,7 points, 1,2 à 4,3). La plus grande part de l'écart vient de l'HDV 19. Les scripts ont été mis au point en partie sur ces villages.
- **À quelle vitesse il progresse encore est moins clair.** Sur ces mêmes 150 000 combats, nos bilans sur d'autres villages voient 1,4 point (± 1,4), et non 4,5.
- **Le test direct départage deux réseaux, pas deux réglages.** Les petits pas sont devant de 6,5 points (± 1,3), mais chacun n'a été entraîné qu'une fois, et l'autre entraînement était dans un creux. Ce test n'a ni village au-dessus du niveau de l'armée, ni attaque de ligue Légende : ses notes ne se comparent pas à celles de l'examen.
- **Personne à l'extérieur ne peut vérifier ces notes**, car notre examen reste fermé. [Le papier](paper/README.fr.md) donne les autres limites.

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
