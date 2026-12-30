# Les résultats en détail

[English](results.md) · [Retour au projet](../README.fr.md) · [Le papier](../paper/README.fr.md) · [Notre examen](exam.fr.md)

La page d'accueil donne l'essentiel. Celle-ci garde tout : chaque niveau avec sa marge, comment le modèle en est arrivé là, ce que nous avons essayé, et les limites.

<p align="center"><strong>Un petit réseau de neurones apprend à attaquer dans Clash of Clans : d'abord en copiant, puis avec ses propres combats.</strong><br>Il attaque seul des villages qu'il n'a jamais appris, sans savoir où sont les pièges.</p>

<p align="center"><img src="images/attack.gif" width="760" alt="Une attaque simulée, jouée par le modèle sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par le bas, prend le centre, puis le reste. Plus rien ne tient debout au bout de 81 secondes : trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub><strong>Jouée par le modèle lui-même, sur un village qu'il n'a jamais appris</strong>, tel qu'il était après 301 012 combats à lui. Choisie parmi 83 attaques qu'il a jouées sur ce village pour cette image, dont 56 à trois étoiles. Simulée, et dessinée par notre propre code.<br>En rouge : les défenses. Points bleus : l'armée. Points jaunes : les héros. Cercles : les sorts. Lettres : noms abrégés, en anglais, des bâtiments et des héros.</sub></p>

<p align="center"><strong>Le modèle apprend à attaquer avec <a href="https://github.com/NathanNT/clash-battle-engine/blob/main/docs/README.fr.md">Clash Battle Engine</a></strong> : ses combats sont simulés hors ligne, par le moteur de combat du jeu.</p>

## Est-ce qu'il joue bien ?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="images/numbers.fr-dark.svg"><img src="images/numbers.fr-light.svg" width="760" alt="Niveau Standard, une attaque ordinaire : 80 % de trois étoiles, 93 % de deux étoiles ou plus, 2,73 étoiles en moyenne sur 3"></picture></p>

<p align="center"><strong>Sur l'examen entier, niveaux difficiles compris, il bat nos scripts : 63,2 % de trois étoiles, contre 59,4 % et 58,6 %.</strong><br>58,6 % pour les scripts dont il a appris, 59,4 % pour les mêmes, améliorés depuis. Ces deux avances dépassent maintenant la marge d'erreur.</p>

<p align="center">Au niveau Standard, une armée telle que les joueurs l'utilisent attaque un village du même HDV que le modèle n'a jamais appris.<br>Un seul essai, sans répétition, pièges cachés. En moyenne, 97,2 % du village est détruit.</p>

<p align="center"><sub>512 attaques simulées. Standard est l'un des cinq niveaux de l'examen plus bas, et le plus facile. Intervalles à 95 % : 76 à 83 % pour trois étoiles, 90 à 96 % pour deux étoiles ou plus.</sub></p>

**Un seul modèle fait tout cela.** Il a 4 millions de paramètres, et joue les 90 armées qu'il a apprises, de l'HDV 4 à l'HDV 19. Avec des armées nouvelles, composées par un programme, il fait encore 71 % de trois étoiles.

> [!NOTE]
> **L'entraînement est fini.** Ces notes sont celles du modèle seul, lues le 29 décembre 2026. Le joueur final, qui répète d'abord chaque attaque dans le simulateur, [vient plus bas](#le-joueur-final-avec-répétition).

## L'examen entier

<h3 align="center">Cinq niveaux, de l'ordinaire au très difficile. Sa meilleure note : 63,2 % d'attaques à trois étoiles. Les scripts : 58,6 %</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="images/progress.fr-dark.svg"><img src="images/progress.fr-light.svg" width="760" alt="Attaques à trois étoiles sur l'examen entier. Une attaque simple pour toutes les armées : 16,0 %. Notre meilleur ancien modèle : 36,6 %. Ce modèle, après la copie : 53,2 %. Après 450 488 combats à lui : 60,5 %. Après 601 000 : 60,2 %. Après 750 496, avec une correction : 63,2 %. Les scripts dont il a appris : 58,6 %"></picture></p>

<p align="center"><sub>Part des attaques à trois étoiles. Les mêmes 2 048 attaques pour tous, un essai chacune.</sub></p>

**Depuis la copie, il a gagné 10,1 points** à cet examen (7,9 à 12,3).

**Les 3,1 derniers points (1,1 à 5,1) mélangent deux choses :** 150 000 combats de plus, et une correction de sa vue, le 29 décembre. Jusque-là, un héros tombé disparaissait de ce qu'il voit, et il lançait souvent son sort de Réanimation loin de l'endroit. Une petite pièce fixe, ajustée sur des Réanimations lancées par nos scripts, lui montre maintenant où ses héros sont tombés. Le gain n'est net que sur les 617 attaques avec ce sort : 5,5 points (1,5 à 9,6), contre 2,0 (−0,3 à 4,3) sur les autres.

Le niveau Standard est une attaque ordinaire. Les autres changent l'armée, en composent une nouvelle, montent d'un HDV, ou suivent les règles de la ligue Légende. Les cinq sont toujours montrés ensemble :

| Niveau | L'attaque | Après la copie | Après 450 488 combats à lui | Après 601 000 | Après 750 496 | Les scripts |
|---|---|---:|---:|---:|---:|---:|
| **Standard** | une armée telle que les joueurs l'utilisent, un village du même HDV | 72 %<br>(68–76) | 80 %<br>(76–84) | 80 %<br>(77–84) | 80 %<br>(76–83) | 80 %<br>(77–84) |
| **Varié** | une armée modifiée, un autre château, ou un village un HDV en dessous | 70 %<br>(66–73) | 73 %<br>(69–76) | 72 %<br>(68–75) | 79 %<br>(76–82) | 74 %<br>(70–77) |
| **Inconnu** | une armée composée par un programme | 56 %<br>(50–62) | 65 %<br>(60–71) | 69 %<br>(64–75) | 71 %<br>(65–76) | 63 %<br>(58–69) |
| **Difficile** | un village un HDV au-dessus | 13 %<br>(10–17) | 26 %<br>(21–30) | 19 %<br>(15–24) | 24 %<br>(19–28) | 20 %<br>(15–24) |
| **Légende** | les règles de la ligue Légende | 18 %<br>(14–23) | 27 %<br>(20–33) | 28 %<br>(23–34) | 28 %<br>(23–34) | 17 %<br>(13–21) |
| **Tout** | 2 048 attaques | **53,2 %**<br>(50,6⁠–⁠55,8) | **60,5 %**<br>(58,2⁠–⁠62,8) | **60,2 %**<br>(57,8⁠–⁠62,5) | **63,2 %**<br>(60,9⁠–⁠65,6) | **58,6 %**<br>(56,4⁠–⁠61,1) |

<sub>Part des attaques à trois étoiles, intervalle à 95 % entre parenthèses. C'est le même modèle, montré à quatre moments, le dernier avec la correction. Un entraînement plus ancien, à plus grands pas, était à 54,0 % après 300 996 combats, et s'est arrêté depuis : <a href="exam.fr.md#les-ouvertures-de-notre-propre-examen">toutes les notes prises sont dans cette liste</a>. Dans ce tableau, personne, scripts compris, n'essaie une attaque dans le simulateur avant de la jouer.</sub>

**Son avance la plus nette est en ligue Légende,** 28 % contre 17 %. Il est aussi devant au niveau Varié, 79 % contre 74 %, mais c'est moins sûr. Aux trois autres, l'examen ne les départage pas nettement.

## Le joueur final, avec répétition

Les mêmes 2 048 attaques, lues une seule fois le 30 décembre 2026. Chaque nombre d'essais est un plafond, et le joueur s'arrête avant quand il est presque sûr de gagner. Seule l'attaque qui suit compte.

| Niveau | Le modèle seul | Jusqu'à 8 essais | Jusqu'à 32 essais | Jusqu'à 128 essais |
|---|---:|---:|---:|---:|
| **Standard** | 80 % | 88 % | 90 % | 90 % |
| **Varié** | 79 % | 81 % | 85 % | 86 % |
| **Inconnu** | 71 % | 76 % | 81 % | 80 % |
| **Difficile** | 24 % | 26 % | 36 % | 35 % |
| **Légende** | 28 % | 29 % | 37 % | 45 % |
| **Tout** | **63,2 %**<br>(60,9–65,6) | **67,2 %**<br>(65,0–69,4) | **72,1 %**<br>(70,1–74,1) | **73,0 %**<br>(71,1–75,1) |

**Répéter apporte 9,8 points avec 128 essais** (7,6 à 12,0). L'examen ne départage pas 128 essais et 32, à un point d'écart (−0,4 à 2,4). Sur d'autres villages, laisser le joueur choisir son armée pour chacun n'a rien apporté de plus que la meilleure armée de l'HDV (−0,2, de −1,9 à 1,4).

## La recette

C'est ce que suggèrent nos essais. Chacun n'a été fait qu'une fois, c'est donc une hypothèse de travail : la partie 10 [du papier](../paper/README.fr.md) donne les détails.

1. **D'abord des exemples bons et variés.** Copier des attaques vérifiées dans le simulateur, avec 90 armées, a suffi pour atteindre 53 %. Nos anciens modèles, formés par un joueur plus faible, se sont arrêtés à 37 % après plus d'un million de combats à eux. Le modèle lui-même a aussi changé entre-temps.
2. **De petits pas, et beaucoup de combats.** Une attaque seule doit beaucoup à la chance. À petits pas, le modèle fait la moyenne sur plus de combats avant de bouger beaucoup, ce qui enlève une bonne part du bruit. Dans un test direct, sur d'autres villages, ils ont gagné : 83,9 % de trois étoiles, contre 77,4 % à plus grands pas et 80,2 % pour la copie seule.
3. **Du temps et beaucoup d'essais.** Ils ne servent qu'une fois les deux premières choses en place. À petits pas, environ 150 000 combats de plus ont mené le modèle de 56,0 à 60,5 %. Les 150 000 suivants n'ont rien changé de mesurable.
4. **Bien mesurer.** Une note seule trompe : notre premier entraînement, à plus grands pas, semblait devant la copie seule de 2,4 points à une étape, et de 0,8 seulement à la suivante.

## Comment il apprend

Ici, il n'y a pas de parties jouées par des gens pour apprendre. Des agents d'IA écrivent donc des scripts d'attaque, un simulateur garde les bonnes attaques qu'ils jouent, et le modèle les apprend. Il voit ce que voit un joueur, et décide quoi poser, où et quand.

1. **Des agents d'IA écrivent des scripts, et le simulateur trie leurs attaques.** Chaque script joue un type d'armée. Une attaque ne devient un exemple que si son plan gagne au moins six nouveaux combats sur huit. *Fait.*
2. **Le modèle copie ces exemples.** *Fait.*
3. **Il joue, et apprend de ses propres combats.** Quatre attaques sur la même situation sont comparées, pour juger un choix à ce qu'il change. *En cours depuis le 26 décembre 2026.*

<p align="center"><img src="images/four-views.png" width="560" alt="Le même combat simulé, dessiné quatre fois vu du dessus : les chemins des héros, le danger de chaque case, les tirs à la seconde 16, et où l'armée a perdu sa vie"></p>
<p align="center"><sub>Comment on lit le combat d'un script, pour comprendre ce qui a raté et l'améliorer : les chemins des héros, le danger de chaque case, qui tire sur qui, et où l'armée a pris ses dégâts.</sub></p>

## Et ensuite

**Les vrais joueurs, pour l'échelle.** Des statistiques publiques, réunies par d'autres et relevées en ligne le 29 décembre 2026, décrivent les sept jours d'avant pour des joueurs d'HDV 19. Elles comptent trois étoiles dans 61 % de 57 934 attaques des 1 000 meilleurs joueurs de Légende I, 36 % de 62 989 des autres joueurs de Légende I, 40 % de 58 579 en Légende II et 38 % de 56 324 en Légende III. Nous n'avons pas réuni ces chiffres, et nous ne savons pas quelle part de toutes les attaques ils couvrent. Ces joueurs choisissent leur armée et livrent de vrais combats contre d'autres villages, devant un écran, à des niveaux que ces statistiques ne donnent pas. Notre modèle lit des valeurs exactes et joue dans un simulateur, avec des armées qu'il n'a pas choisies, et le niveau Légende de notre examen mélange les Légendes I, II et III, et compte aussi l'HDV 18.

Ce sont des pistes, pas des résultats : aucune n'a été mesurée à l'examen. Chacune ne restera que si un test, sur d'autres villages, montre un gain.

- **Des outils précis.** Le modèle déciderait quoi faire et quand. De petits programmes calculeraient la case exacte : ouvrir un côté, lancer un héros en charge, poser un sort de Gel.
- **Un meilleur professeur.** Un joueur qui répète ses attaques dans le simulateur trouve des victoires que le modèle manque seul. Le modèle apprendrait d'elles, surtout en ligue Légende. Un premier essai, petit, n'a rien donné.
- **De meilleurs yeux.** Une carte plus juste de ce que chaque défense couvre, et des villages tournés ou en miroir, pour qu'il apprenne une situation et non une direction.

**Déjà essayé, sans gain visible :**

- **Plus de hasard dans ses gestes.** Le modèle gagne moins souvent quand il tire ses gestes au sort que quand il joue celui qu'il préfère.
- **Un modèle plus gros.** Des essais courts n'ont rien montré. Nous n'en avons pas fait de long.

## Ce qu'il faut garder en tête

- **Tout est simulé.** Aucun combat d'ici n'a été comparé à un vrai combat dans le jeu.
- **Il bat nos scripts à cet examen, ce qui n'en fait pas le meilleur joueur partout.** Il a 4,6 points d'avance sur ceux dont il a appris (2,5 à 6,7), et 3,9 sur les scripts améliorés (1,8 à 6,0).
- **À notre dernier test habituel, les scripts étaient devant, dans la marge d'erreur** : 86,6 % contre 85,1 %, sur 5 320 attaques plus ordinaires dans d'autres villages, avec les 90 armées (1,5 point, −0,1 à 3,0). C'était après 602 024 combats, avant la correction. Les scripts ont été mis au point en partie sur ces villages.
- **On ne sait pas s'il apprend encore de ses propres combats.** Depuis 301 012 d'entre eux, aucun de nos bilans sur d'autres villages n'a établi de gain.
- **Le test direct départage deux modèles, pas deux réglages.** Les petits pas sont devant de 6,5 points (± 1,3), mais chacun n'a été entraîné qu'une fois, et l'autre entraînement était dans un creux. Ce test n'a ni village au-dessus du niveau de l'armée, ni attaque de ligue Légende : ses notes ne se comparent pas à celles de l'examen.
- **Personne à l'extérieur ne peut vérifier ces notes**, car notre examen reste fermé. [Le papier](../paper/README.fr.md) donne les autres limites.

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

- **Ton joueur** est [une seule fonction Python](player.fr.md) : elle reçoit ce qu'une personne voit, et rend ses ordres. `python play_exam.py demo --player mine.py` l'essaie dans le jeu inventé.
- **Ton examen** de 2 048 attaques demande tes armées, ta copie du jeu, et tes propres fichiers de villages, 300 ou plus. [Comment le tirer](exam.fr.md). Réunir les villages est le plus dur : nous n'en donnons aucun, et un lien de partage du jeu ne suffit pas. Ses notes ne se comparent pas au tableau du dessus, car les villages sont différents.

> [!IMPORTANT]
> **`play_exam.py` n'a été essayé qu'en petit avec le vrai moteur du jeu** : 48 attaques sur les 15 villages publics, le 27 décembre 2026. Aucun examen entier n'a encore été joué avec lui. Pour un vrai examen, il lui faut [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine) du 27 décembre 2026 ou plus récent, préparé avec ta propre copie du jeu, version 19.32.4. Les fichiers de villages pris avec une version plus récente du jeu sont refusés.

## Ce qui est ici, et ce qui n'y est pas

**Ici :** [le papier](../paper/README.fr.md), [le programme qui tire un examen](../make_exam.py), [celui qui le fait jouer à un joueur](../play_exam.py), [deux petits joueurs](../players/) pour commencer, et leurs modes d'emploi.

**Pas ici :** les poids, les exemples, les scripts, le code d'apprentissage, notre propre version du moteur et notre propre examen. Un joueur qui a vu son examen ne l'a pas réussi. Les programmes ne contiennent aucun de nos villages, aucune de nos armées, aucun de nos tirages, et [un essai](../tests/test_nothing_of_ours.py) vérifie que celui qui tire l'examen ne lit que tes fichiers.
