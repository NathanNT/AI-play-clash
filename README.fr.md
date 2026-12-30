<h1 align="center">AI play Clash</h1>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="Une attaque simulée, jouée par le réseau sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par le bas, prend le centre, puis le reste. Plus rien ne tient debout au bout de 81 secondes : trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub>Jouée par le réseau plus tôt dans son entraînement, sur un village qu'il n'a jamais appris. Choisie parmi 83 de ses attaques sur ce village.</sub></p>

<p align="center"><strong>Un petit réseau de neurones apprend à attaquer dans Clash of Clans.</strong><br>Il joue seul, sans savoir où sont les pièges, dans des combats simulés par <a href="https://github.com/NathanNT/clash-battle-engine/blob/main/docs/README.fr.md">Clash Battle Engine</a>.</p>

<p align="center"><a href="README.md">English</a> · <a href="docs/results.fr.md">Tous les résultats</a> · <a href="paper/README.fr.md">Le papier</a> · <a href="DISCLAIMER.fr.md">Avertissement</a></p>

## Le résultat

<h3 align="center">À notre examen, 63,2 % de ses attaques détruisent tout le village</h3>

**Il y bat nos scripts**, des programmes écrits par des agents d'IA, qui jouent chacun un type d'armée. Ceux dont il a appris font 58,6 %. Améliorés depuis, ils font 59,4 %.

L'examen compte 2 048 attaques simulées, sur des villages que le réseau n'a jamais appris, avec un seul essai chacune. Tout détruire, c'est ce que le jeu appelle trois étoiles.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/progress.fr-dark.svg"><img src="docs/images/progress.fr-light.svg" width="760" alt="Attaques à trois étoiles sur l'examen entier. Une attaque simple pour toutes les armées : 16,0 %. Notre meilleur ancien réseau : 36,6 %. Ce réseau, après la copie : 53,2 %. Après 450 488 combats à lui : 60,5 %. Après 601 000 : 60,2 %. Après 750 496, avec une correction : 63,2 %. Les scripts dont il a appris : 58,6 %"></picture></p>
<p align="center"><sub>« Avec une correction » : le 29 décembre, nous avons ajouté une petite pièce qui montre au réseau où ses héros sont tombés : le dernier gain ne vient donc pas du seul entraînement.</sub></p>

<!-- PLACE note 900 000 -->

| Niveau | Le réseau | Les scripts |
|---|---:|---:|
| Standard : une attaque ordinaire | 80 % | 80 % |
| Varié : une armée ou un château modifié | 79 % | 74 % |
| Inconnu : une armée inventée par un programme | 71 % | 63 % |
| Difficile : un village un HDV au-dessus | 24 % | 20 % |
| Légende : les règles de la ligue Légende | 28 % | 17 % |
| **Tout** | **63,2 %** | **58,6 %** |

L'avance d'ensemble est de 4,6 points, à 2,1 près. Elle est nette en ligue Légende, probable avec des armées modifiées ou inventées, et nulle sur les attaques ordinaires. [Toutes les notes, avec leurs marges](docs/results.fr.md).

## Comment il apprend

1. **Des scripts attaquent**, et le simulateur ne garde que les plans qui gagnent encore quand on les rejoue.
2. **Le réseau copie** ces attaques.
3. **Il joue ses propres combats**, et apprend en comparant plusieurs attaques sur la même situation.

## La recette

Ce que nos essais suggèrent, même si chacun n'a été fait qu'une fois :

1. **D'abord des exemples bons et variés**, pour que le réseau n'ait pas tout à découvrir.
2. **De petits pas et beaucoup de combats :** le réseau ne change qu'un peu à la fois, car une attaque seule doit beaucoup à la chance.
3. **Du temps**, qui ne sert qu'une fois les deux premiers en place, et de moins en moins.

## Vers un niveau surhumain

**Le but : dépasser les meilleurs joueurs humains, à l'HDV 19 en Légende I.** Un but, pas un résultat.

Les 1 000 meilleurs y font trois étoiles dans environ 61 % des attaques comptées par des statistiques publiques de joueurs, relevées en ligne fin décembre 2026. Au niveau Légende de notre examen, qui mélange les Légendes I, II et III, le réseau seul en fait 28 %, et bien moins en Légende I. Ces chiffres ne se comparent pas directement : autres villages, autres HDV, armées imposées, simulateur.

1. **S'exercer d'abord au simulateur :** en cours.
2. **Choisir l'armée selon le village :** à faire.
3. **Des outils précis** qui trouvent la case exacte : à faire.
4. **Un meilleur professeur**, un joueur qui répète : à faire ; un petit essai n'a rien donné.

<!-- PLACE concours -->

## À savoir

- **Tout est simulé.** Nous n'avons comparé aucun combat à un vrai.
- **Personne à l'extérieur ne peut vérifier ces notes :** notre examen, le réseau et son code d'apprentissage restent privés.
- **L'entraînement continue, sans gain prouvé ailleurs :** sur d'autres villages, nos bilans n'en ont établi aucun depuis 301 012 combats.
- **Il ne bat pas nos scripts partout :** à notre dernier test sur des attaques plus ordinaires, avant la correction, ils étaient un peu devant, dans la marge d'erreur.

## Essayer

Il faut Python 3.11 ou plus, et rien d'autre à installer.

```sh
git clone https://github.com/NathanNT/AI-play-clash
git clone https://github.com/NathanNT/clash-battle-engine
cd AI-play-clash
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
python play_exam.py demo
```

Ces commandes tirent un petit examen, puis font attaquer deux joueurs simples dans un jeu inventé. Ensuite, [écris ton propre joueur](docs/player.fr.md) ou [tire ton propre examen](docs/exam.fr.md).

## Ce n'est pas un robot

Rien ici ne se connecte au jeu, ne lit son écran ni ne joue à la place de quelqu'un, et nous refuserons les contributions qui le font. Supercell l'interdit. [Lire l'avertissement](DISCLAIMER.fr.md).

---

Ce contenu n'est pas officiel et n'est pas soutenu par Supercell. Pour en savoir plus, voir le [règlement de Supercell sur les contenus créés par les fans](https://supercell.com/en/fan-content-policy/fr/).

[Licence MIT](LICENSE) pour le code et les textes de ce dépôt, [CC BY 4.0](paper/LICENSE) pour le papier et ses figures.
