# Le papier

[English](README.md) · [Retour au projet](../README.fr.md)

***Learning to Attack in Clash of Clans with Reinforcement Learning.*** « Apprendre à attaquer dans Clash of Clans par reinforcement learning ». Rapport technique, version du 27 décembre 2026, entraînement en cours.

**[Lire le PDF](paper.pdf)** (13 pages, en anglais). En voici l'essentiel en français.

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
| Puis 300 996 combats à lui | 54,0 % | 51,6 à 56,5 |
| **Ou 301 012 combats, à pas quatre fois plus petits** | **56,0 %** | 53,7 à 58,3 |
| Les scripts | 58,6 % | 56,4 à 61,1 |

<sub>2 048 attaques simulées, sur des villages que le réseau n'a jamais appris. Un seul essai chacune, sans répétition.</sub>

- **À grands pas, aucun progrès n'est établi.**
- **À petits pas, le réseau gagne 2,8 points sur la copie** (0,8 à 4,9). C'est un indice, pas une preuve : chaque réglage n'a été entraîné qu'une fois.
- **Les scripts restent devant**, de 2,6 points (0,6 à 4,7).

## Ce que nous en retenons

Quatre choses semblent compter. C'est une hypothèse de travail.

- **Des exemples bons et variés**, pour ne pas avoir à tout découvrir.
- **De petits pas** : une attaque seule doit beaucoup à la chance.
- **Beaucoup d'essais**, une fois les deux premières en place.
- **Bien mesurer** : à grands pas, le réseau semblait en avance de 2,4 points après 150 504 combats, et de 0,8 seulement après 300 996.

## Ce qui n'est pas encore établi

- Les petits pas sont-ils vraiment meilleurs, et le gain va-t-il durer ?
- Pourquoi le réseau progresse-t-il autant avec des armées qu'il n'a jamais étudiées ?
- Que gagne-t-il à répéter dans le simulateur avant d'attaquer ?
- Comment joue-t-il deux armées gardées pour un dernier test ?
- Que valent ces résultats dans le vrai jeu ? Aucun combat simulé n'a été comparé à un vrai combat.

**Licence.** Le papier et ses figures sont sous [CC BY 4.0](LICENSE) : on peut les partager et les adapter, en citant leur auteur, Clash Playground. Elle ne donne aucun droit sur le jeu, ses noms ou ses personnages, qui appartiennent à Supercell.
