# Le papier

[English](README.md) · [Retour au projet](../README.fr.md)

***Learning to Attack in Clash of Clans with Reinforcement Learning.*** « Apprendre à attaquer dans Clash of Clans par reinforcement learning ». Rapport technique, quatrième version, 29 décembre 2026, entraînement en cours.

**[Lire le PDF](paper.pdf)** (14 pages, en anglais). En voici l'essentiel en français.

**Un seul réseau apprend à attaquer dans Clash of Clans, avec 90 armées, dans un simulateur.** Il voit ce que voit un joueur : ni les pièges, ni les troupes du château de clan. Il décide quoi poser, où et quand.

## Pourquoi c'est difficile

Une attaque demande plus de cent décisions, et il n'y a qu'un résultat à la fin. Les troupes agissent seules, donc un rien peut tout changer : les meilleures attaques trouvées par recherche passent de 82 à 36 % de réussite si on les décale d'une case au plus. Dans un autre test, des plans vérifiés, joués par un joueur qui réagit, gardent 95 %.

Le simulateur charge le moteur de combat original du jeu, hors ligne, sans aucun lien avec ses serveurs.

## Comment il apprend

1. **Il copie de bonnes attaques.** Faute de parties humaines, elles viennent de scripts écrits avec l'aide d'agents d'IA. On ne garde que celles qui gagnent encore dans de nouveaux combats simulés.
2. **Il joue, et apprend de ses propres combats.** Quatre attaques sur la même situation sont comparées entre elles. Cette étape est en cours.

## Les résultats

| Joueur | Attaques à trois étoiles | Intervalle à 95 % |
|---|---:|---:|
| Après la copie | 53,2 % | 50,6 à 55,8 |
| Après 450 488 combats à lui, à petits pas | 60,5 % | 58,2 à 62,8 |
| Après 601 000 combats | 60,2 % | 57,8 à 62,5 |
| **Après 750 496 combats, avec une correction de sa vue** | **63,2 %** | 60,9 à 65,6 |
| Les scripts | 58,6 % | 56,4 à 61,1 |

<sub>2 048 attaques simulées, sur des villages que le réseau n'a jamais appris. Un seul essai chacune, sans répétition.</sub>

- **À cet examen, le réseau bat nos scripts : 63,2 % contre 59,4 % et 58,6 %.** Il a 4,6 points d'avance sur ceux dont il a appris (2,5 à 6,7), et 3,9 sur les mêmes, améliorés depuis (1,8 à 6,0). À notre dernier test habituel, d'attaques plus ordinaires, les scripts étaient devant, dans la marge d'erreur : 86,6 % contre 85,1 % (1,5 point, −0,1 à 3,0). C'était avant la correction. Les auteurs des scripts avaient vu 170 des 614 plans de l'examen, ce qui a pu les aider.
- **À petits pas, il a gagné 10,1 points à cet examen depuis la copie** (7,9 à 12,3). Les 3,1 derniers (1,1 à 5,1) mélangent 150 000 combats de plus et une correction, qui lui montre où ses héros sont tombés : 5,5 points (1,5 à 9,6) sur les 617 attaques avec un sort de Réanimation, contre 2,0 (−0,3 à 4,3) sur les autres, ce qui n'est pas établi. [Toutes les notes sont dans cette liste](../docs/exam.fr.md#les-ouvertures-de-notre-propre-examen).
- **À grands pas, aucun progrès n'est établi.** Un premier entraînement, à pas quatre fois plus grands, était à 54,0 % après 300 996 combats. Il s'est ensuite arrêté de lui-même, après 375 732 combats, par une règle fixée avant le départ : une baisse vue deux fois à un seul niveau, l'HDV 5. Ce niveau ne compte que 48 attaques de suivi sur 2 476, et l'ensemble n'a presque pas bougé.
- **Les petits pas ont gagné un test direct.** Vers 353 000 combats chacun, sur huit nouveaux tirages de 2 476 attaques dans d'autres villages jamais appris, ils font 83,9 % de trois étoiles, contre 77,4 % à grands pas et 80,2 % pour la copie. L'écart est de 6,5 points (± 1,3), et ils sont devant à chaque tirage.
- **C'est un indice, pas une loi.** Chaque réglage n'a été entraîné qu'une fois, et l'entraînement à grands pas était dans un creux à ce moment-là. Ce creux n'explique pas tout : sur les 50 derniers lots en commun, il avait 4,9 points de retard en moyenne.

## Ce que nous en retenons

Quatre choses semblent compter. C'est une hypothèse de travail.

- **Des exemples bons et variés**, pour ne pas avoir à tout découvrir.
- **De petits pas** : une attaque seule doit beaucoup à la chance. Une seule comparaison le montre pour l'instant.
- **Beaucoup d'essais**, une fois les deux premières en place.
- **Bien mesurer** : à grands pas, le réseau semblait en avance de 2,4 points après 150 504 combats, et de 0,8 seulement après 300 996. Ensuite, nos contrôles rapides n'ont pas vu sa baisse.

## Ce qui n'est pas encore établi

- Les petits pas sont-ils meilleurs en général ? Il faudrait plusieurs entraînements de chaque sorte.
- Le réseau est-il meilleur que les scripts en général ? À notre dernier test habituel, il était un peu derrière.
- Apprend-il encore de ses propres combats ? Depuis 301 012 d'entre eux, aucun de nos bilans sur d'autres villages n'a établi de gain.
- Pourquoi le réseau progresse-t-il autant avec des armées qu'il n'a jamais étudiées ?
- Que gagne-t-il à répéter dans le simulateur avant d'attaquer ?
- Comment joue-t-il deux armées gardées pour un dernier test ?
- Que valent ces résultats dans le vrai jeu ? Aucun combat simulé n'a été comparé à un vrai combat.

**Licence.** Le papier et ses figures sont sous [CC BY 4.0](LICENSE) : on peut les partager et les adapter, en citant leur auteur, Clash Playground. Elle ne donne aucun droit sur le jeu, ses noms ou ses personnages, qui appartiennent à Supercell.
