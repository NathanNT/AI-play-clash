<h1 align="center">AI play Clash</h1>

<p align="center"><img src="docs/images/attack.gif" width="760" alt="Une attaque simulée, jouée par le modèle sur un village carré et symétrique d'HDV 14, vue du dessus. L'armée entre par le bas, prend le centre, puis le reste. Plus rien ne tient debout au bout de 81 secondes. Trois étoiles, 100 % de destruction, et les quatre héros en vie"></p>
<p align="center"><sub>Jouée par notre réseau de neurones plus tôt dans son entraînement, sur un village qu'il n'a jamais appris. Choisie parmi ses 83 attaques sur ce village.</sub></p>

<p align="center"><strong>Un petit réseau de neurones apprend à attaquer dans Clash of Clans.</strong><br>Il joue seul, sans savoir où sont les pièges, dans des combats simulés par <a href="https://github.com/NathanNT/clash-battle-engine/blob/main/docs/README.fr.md">Clash Battle Engine</a>.</p>

<p align="center"><a href="README.md">English</a> · <a href="docs/results.fr.md">Tous les résultats</a> · <a href="paper/README.fr.md">Le papier</a> · <a href="DISCLAIMER.fr.md">Avertissement</a></p>

<h3 align="center">80 % de ses attaques détruisent tout le village, à niveau égal</h3>

<p align="center"><sub>512 attaques simulées, un seul essai chacune, pièges cachés, villages jamais appris. Une armée que les joueurs utilisent vraiment, contre un village du même HDV. 93 % font au moins deux étoiles. C'est le niveau le plus facile de notre examen, et nos scripts y font aussi bien.</sub></p>

## Sur l'examen entier

**Il gagne 63,2 % des 2 048 attaques, et plus d'une sur quatre est très dure.** Une attaque est gagnée quand plus rien ne tient debout, ce que le jeu appelle trois étoiles.

<div align="center">

| Ce qu'il affronte | Attaques | Les scripts | Le modèle | Le modèle + 32 simulations |
|:---|---:|---:|---:|---:|
| **Ordinaire**, une armée et un village du même niveau | 512 | 80 % | 80 % | **90 %** |
| **Varié**, une armée ou un château modifié | 673 | 74 % | 79 % | **85 %** |
| **Inconnu**, une armée inventée par un programme | 295 | 63 % | 71 % | **81 %** |
| **Difficile**, un village un HDV au-dessus | 328 | 20 % | 24 % | **36 %** |
| **Classé**, la ligue Légende, défenses renforcées et héros affaiblis | 240 | 17 % | 28 % | **37 %** |
| **Tout** | **2 048** | **58,6 %** | **63,2 %** | **72,1 %** |

</div>

<p align="center"><sub>Dernière colonne, jusqu'à 32 essais dans le simulateur avant la seule attaque qui compte. Les scripts y aident.</sub></p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/bars.fr-dark.svg"><img src="docs/images/bars.fr-light.svg" width="380" alt="Le modèle avec 32 simulations, 72,1 % de trois étoiles. Le modèle après 750 000 combats, 63,2 % de trois étoiles. Les scripts dont il a appris, 58,6 %."></picture></p>
<p align="center"><sub>L'entraînement n'a pas tout fait. Le 29 décembre, nous avons ajouté une petite pièce qui montre au modèle où ses héros sont tombés.</sub></p>

Le modèle a 4,6 points d'avance, à 2,1 près, surtout en classé. [Toutes les notes et leurs marges](docs/results.fr.md).

### Le joueur final, le même examen après s'être exercé

**Avant d'attaquer, le joueur final s'exerce.** Il imagine ce que le village cache, essaie plusieurs plans dans le simulateur, certains du modèle et d'autres des scripts, et garde celui qui gagne le plus souvent. Puis il attaque une seule fois, et seule cette attaque compte.

**Avec 128 essais, il passe de 63 % à 73 % de trois étoiles, et de 28 % à 45 % en classé.** Le modèle, les scripts et le simulateur travaillent ici ensemble.

<div align="center">

| Comment l'armée est choisie | Le modèle seul | Jusqu'à 8 essais | Jusqu'à 32 essais | Jusqu'à 128 essais |
|:---|---:|---:|---:|---:|
| **Imposée**, une armée qu'il n'a pas choisie, comme dans l'examen plus haut | 63,2 % | 67,2 % | 72,1 % | **73,0 %** |
| **Méta**, la meilleure armée de l'HDV, prise avant de voir le village, comme en classé | bientôt | bientôt | bientôt | bientôt |
| **Choisie**, une armée prise pour ce village précis, comme en guerre de clans | bientôt | bientôt | bientôt | bientôt |

</div>

### Pourquoi battre les scripts veut dire quelque chose

**Les scripts sont de bons joueurs.** Chacun est un programme qui joue un seul type d'armée, et rien d'autre. Des agents d'IA y ont passé environ 500 heures (cumulées) en deux semaines, à les écrire, à les regarder perdre, à comprendre pourquoi et à recommencer.

**C'est le temps qui a le plus compté.** Les premiers scripts, écrits vite, étaient faibles. Sur nos villages de contrôle, ils sont passés de 43 % à 82 % de trois étoiles. Les agents avaient aussi des outils faits pour ça, pour jouer des milliers de combats et voir pourquoi l'un d'eux est perdu.

- À niveau égal, ils détruisent tout le village dans 80 % des cas, sans savoir où sont les pièges.
- Sur l'examen entier, ils gagnent 58,6 % des attaques. Une attaque simple, la même pour toutes les armées, en gagne 16 %.
- Ils ont donné au modèle près de 200 000 attaques d'exemple à apprendre. Un plan n'est gardé que s'il gagne au moins six nouveaux combats sur huit.
- Le modèle a appris d'eux, puis il les a dépassés, seul avec les 90 armées.

<sub>Les heures additionnent le travail d'environ 95 agents, tests compris. Les 43 % et 82 % viennent de 81 armées, sur des villages qui ont aussi servi à choisir les scripts, et une partie de la hausse vient de corrections du simulateur et des armées. Les scripts ont été améliorés après que le modèle a appris d'eux, et font maintenant 59,4 %.</sub>

<p align="center"><img src="docs/images/four-views.png" width="620" alt="Le même combat simulé, dessiné quatre fois vu du dessus, avec les chemins des héros, le danger de chaque case, les tirs à la seconde 16, et où l'armée a perdu sa vie"></p>
<p align="center"><sub>Comment les agents lisent un combat. Les chemins des héros, le danger de chaque case, qui tire sur qui, et où l'armée a pris ses dégâts.</sub></p>

## Comment il apprend

1. **Des scripts attaquent**, et le simulateur ne garde que les plans qui gagnent encore quand on les rejoue.
2. **Le modèle copie** ces attaques.
3. **Il joue ses propres combats**, et apprend en comparant plusieurs attaques sur la même situation.

## La recette

Nos essais le suggèrent, mais chacun n'a été fait qu'une fois.

1. **D'abord des exemples bons et variés**, pour ne pas avoir tout à découvrir.
2. **De petits pas et beaucoup de combats.** Le modèle ne change qu'un peu à la fois, car une attaque seule doit beaucoup à la chance.
3. **Du temps**, qui ne sert qu'une fois les deux premiers en place, et de moins en moins.

## Vers un niveau surhumain

**Le but est de dépasser les meilleurs joueurs humains, à l'HDV 19 en Légende I.** Un but, pas un résultat.

Les 1 000 meilleurs y font trois étoiles dans environ 61 % des attaques comptées par des statistiques publiques de joueurs, relevées en ligne fin décembre 2026. Au niveau Légende de notre examen, qui mélange les Légendes I, II et III, le modèle seul en fait 28 %, et bien moins en Légende I. Ces chiffres se comparent mal. Les villages, les HDV et les armées diffèrent, et les nôtres viennent d'un simulateur.

1. **S'exercer au simulateur avant d'attaquer.** Fait, 9,8 points de plus.
2. **Apprendre des meilleurs joueurs.** On lit leurs attaques dans des vidéos enregistrées, on les rejoue dans le simulateur, puis on cherche mieux. Sur une première attaque, le simulateur a fait passer notre copie de 50 % à 75 % de trois étoiles. Nos copies ne sont pas encore prouvées fidèles.
3. **Apprendre d'une génération à l'autre.** Aidé du simulateur, un modèle trouve des attaques qu'il ne savait pas jouer seul. Le suivant les apprend jusqu'à les faire naturellement, puis va plus loin. À faire.
4. **Choisir l'armée selon le village.** Une première méthode n'a pas apporté de gain prouvé. À améliorer.

## À savoir

- **Tout est simulé.** Nous commençons à peine à comparer nos combats à de vrais.
- **Personne à l'extérieur ne peut vérifier ces notes.** Notre examen, le modèle et son code d'apprentissage restent privés.
- **L'entraînement est fini.** Il est allé jusqu'à 900 000 combats, et les 150 000 derniers n'ont rien apporté de visible.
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
