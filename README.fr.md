<h1 align="center">AI play Clash</h1>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="Une attaque simulée, jouée par le réseau sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par le bas, prend le centre, puis le reste. Plus rien ne tient debout au bout de 81 secondes. Trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub>Jouée par le réseau plus tôt dans son entraînement, sur un village qu'il n'a jamais appris. Choisie parmi ses 83 attaques sur ce village.</sub></p>

<p align="center"><strong>Un petit réseau de neurones apprend à attaquer dans Clash of Clans.</strong><br>Il joue seul, sans savoir où sont les pièges, dans des combats simulés par <a href="https://github.com/NathanNT/clash-battle-engine/blob/main/docs/README.fr.md">Clash Battle Engine</a>.</p>

<p align="center"><a href="README.md">English</a> · <a href="docs/results.fr.md">Tous les résultats</a> · <a href="paper/README.fr.md">Le papier</a> · <a href="DISCLAIMER.fr.md">Avertissement</a></p>

## Le résultat

<h3 align="center">À notre examen, 63,2 % de ses attaques détruisent tout le village</h3>

**Il y bat nos scripts**, des programmes écrits par des agents d'IA, qui jouent chacun un type d'armée. Ceux dont il a appris font 58,6 %. Améliorés depuis, ils font 59,4 %.

L'examen compte 2 048 attaques simulées, sur des villages que le réseau n'a jamais appris, avec un seul essai chacune. Tout détruire, c'est ce que le jeu appelle trois étoiles.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/bars.fr-dark.svg"><img src="docs/images/bars.fr-light.svg" width="380" alt="Le réseau après 750 000 combats, 63,2 % de trois étoiles. Les scripts dont il a appris, 58,6 %."></picture></p>
<p align="center"><sub>L'entraînement n'a pas tout fait. Le 29 décembre, nous avons ajouté une petite pièce qui montre au réseau où ses héros sont tombés.</sub></p>

<!-- PLACE note 900 000 -->

| Niveau | Le réseau | Les scripts |
|---|---:|---:|
| Standard, une attaque ordinaire | 80 % | 80 % |
| Varié, une armée ou un château modifié | 79 % | 74 % |
| Inconnu, une armée inventée par un programme | 71 % | 63 % |
| Difficile, un village un HDV au-dessus | 24 % | 20 % |
| Légende, les règles de la ligue Légende | 28 % | 17 % |
| **Tout** | **63,2 %** | **58,6 %** |

L'avance d'ensemble est de 4,6 points, à 2,1 près. Elle est nette en ligue Légende, probable avec des armées modifiées ou inventées, et nulle sur les attaques ordinaires. [Toutes les notes et leurs marges](docs/results.fr.md).

## Comment il apprend

1. **Des scripts attaquent**, et le simulateur ne garde que les plans qui gagnent encore quand on les rejoue.
2. **Le réseau copie** ces attaques.
3. **Il joue ses propres combats**, et apprend en comparant plusieurs attaques sur la même situation.

## La recette

Nos essais le suggèrent, mais chacun n'a été fait qu'une fois.

1. **D'abord des exemples bons et variés**, pour ne pas avoir tout à découvrir.
2. **De petits pas et beaucoup de combats.** Le réseau ne change qu'un peu à la fois, car une attaque seule doit beaucoup à la chance.
3. **Du temps**, qui ne sert qu'une fois les deux premiers en place, et de moins en moins.

## Vers un niveau surhumain

**Le but est de dépasser les meilleurs joueurs humains, à l'HDV 19 en Légende I.** Un but, pas un résultat.

Les 1 000 meilleurs y font trois étoiles dans environ 61 % des attaques comptées par des statistiques publiques de joueurs, relevées en ligne fin décembre 2026. Au niveau Légende de notre examen, qui mélange les Légendes I, II et III, le réseau seul en fait 28 %, et bien moins en Légende I. Ces chiffres se comparent mal. Les villages, les HDV et les armées diffèrent, et les nôtres viennent d'un simulateur.

1. **S'exercer d'abord au simulateur.** En cours.
2. **Choisir l'armée selon le village.** À faire.
3. **Des outils précis qui trouvent la case exacte.** À faire.
4. **Un meilleur professeur, un joueur qui répète.** À faire. Un petit essai n'a rien donné.

<!-- PLACE concours -->

## À savoir

- **Tout est simulé.** Nous n'avons comparé aucun combat à un vrai.
- **Personne à l'extérieur ne peut vérifier ces notes.** Notre examen, le réseau et son code d'apprentissage restent privés.
- **L'entraînement continue, sans gain prouvé ailleurs.** Sur d'autres villages, nos bilans n'en ont établi aucun depuis 300 000 combats.
- **Il ne bat pas nos scripts partout.** À notre dernier test sur des attaques plus ordinaires, avant la correction, ils étaient un peu devant, dans la marge d'erreur.

## Essayer

Il faut seulement Python 3.11 ou plus.

```sh
git clone https://github.com/NathanNT/AI-play-clash
git clone https://github.com/NathanNT/clash-battle-engine
cd AI-play-clash
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
python play_exam.py demo
```

Elles tirent un petit examen, puis deux joueurs simples attaquent dans un jeu inventé. Ensuite, [écris ton propre joueur](docs/player.fr.md) ou [tire ton propre examen](docs/exam.fr.md).

## Ce n'est pas un robot

Rien ici ne se connecte au jeu, ne lit son écran ni ne joue à la place de quelqu'un, et nous refuserons les contributions qui le font. Supercell l'interdit. [Lire l'avertissement](DISCLAIMER.fr.md).

---

Ce contenu n'est pas officiel et n'est pas soutenu par Supercell. Pour en savoir plus, voir le [règlement de Supercell sur les contenus créés par les fans](https://supercell.com/en/fan-content-policy/fr/).

[Licence MIT](LICENSE) pour le code et les textes de ce dépôt, [CC BY 4.0](paper/LICENSE) pour le papier et ses figures.
