# L'examen

[English](exam.md) · [Retour au projet](../README.fr.md)

2 048 attaques, écrites une fois pour toutes, sur des villages que ton joueur n'a jamais appris. Chacune se joue une fois. La note est la part de trois étoiles.

Ici, ton **joueur**, c'est le programme que tu veux noter.

- [En tirer un](#en-tirer-un) · [Le lire](#le-lire--cinq-niveaux) · [Le jouer](#le-jouer) · [Les règles d'une note honnête](#les-règles-dune-note-honnête) · [Comparer deux notes](#comparer-deux-notes) · [La forme des fichiers](#la-forme-des-fichiers)

## En tirer un

**Pour le voir marcher d'abord**, sur les 15 villages déjà publiés avec [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine), et avec des armées inventées :

```sh
python make_exam.py demo --villages ../clash-battle-engine/examples/villages
```

C'est une démonstration, pas un examen sérieux : beaucoup trop peu de villages, et tout le monde les connaît.

**Pour un vrai**, tu apportes quatre choses. Aucune n'est dans ce dépôt.

1. **Des villages**, dont beaucoup que ton joueur n'a jamais appris : un dossier, un fichier JSON chacun ([forme](#un-village)). Environ 900 donnent les marges de cette page, et 300 suffisent presque (voir le tableau plus bas). Avec moins, chacun revient plus souvent et les marges grandissent. Les réunir est le plus dur : nous n'en donnons aucun, et [un lien de partage du jeu ne suffit pas](#un-village). Deux sortes de plans demandent de l'attention. Le moteur refuse les fichiers de villages pris avec une version du jeu plus récente que la 19.32.4. Et ceux dessinés avant la salle des héros peuvent être joués sans leurs héros en défense : dans notre simulateur, sur les villages concernés, cela a donné un temps 14 points de trop à nos scripts. clash-battle-engine leur rend leurs héros depuis le 27 décembre 2026. Avec un autre moteur, laisse-les de côté. L'outil te prévient.
2. **Des armées**, au moins deux par hôtel de ville, dans un fichier ([forme](#une-armée)).
3. **Les nombres du jeu**, lus dans ta propre copie. [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/clash-replay/README.fr.md#premier-combat) explique comment fabriquer sa base de données du jeu. Elle arrive dans `extracts/derived/game-data-19.32.4/game_database`, à l'intérieur de ce projet.
4. **Ce que ton joueur a appris** : les noms de ces villages, un par ligne. Sans cette liste, rien ne dit s'il a déjà vu l'examen, et le programme te prévient. Mets aussi les fichiers de ces villages dans le dossier : c'est ainsi que les copies proches sont reconnues, au même HDV ou à un HDV voisin.

**Combien de villages ?** Marge sur les 2 048 attaques, en points, pour des villages répartis également entre les HDV, dont aucun n'a été appris :

| Villages apportés | Joués, après le tiers mis de côté | Marge | Au pire |
|---:|---:|---:|---:|
| 100 | 68 | 4,3 | 7,0 |
| 150 | 102 | 3,7 | 5,8 |
| 300 | 204 | 3,0 | 4,4 |
| 600 | 400 | 2,7 | 3,4 |
| 924 | 620 | 2,5 | 3,0 |

Si tu les as, une cinquième chose : **les réglages des serveurs du jeu**. À chaque combat, les serveurs envoient des nombres qui changent quelques règles. Un moteur seul part avec les siens. Notre examen en contient trois. Ils appartiennent au jeu en ligne, donc ils ne sont pas ici. Ils changent presque tous les combats, mais à peine la note : dans notre simulateur, sur 2 400 attaques, nos scripts sont passés de 83,1 à 82,1 %, un écart que le hasard seul peut faire (± 1,5). Écris les tiens dans un fichier, `{"nom": nombre}`, et ajoute `--settings settings.json` à `make`. Ils sont scellés avec l'examen, les mêmes pour toutes les attaques. Si tu ne les as pas, dis-le à côté de ta note.

```sh
python make_exam.py cards   --database ../clash-battle-engine/extracts/derived/game-data-19.32.4/game_database --out cards.json
python make_exam.py make    --villages villages/ --armies armies.json --cards cards.json --learned learned.txt --out exam.json
python make_exam.py margins exam.json
```

**Ce que fait le programme**

1. Il regroupe les villages presque identiques du même HDV ou du suivant, même tournés, en miroir ou décalés.
2. Il écarte tous les groupes que ton joueur a appris, copies comprises.
3. Il met un tiers des groupes de côté, pour une dernière confirmation.
4. Il répartit les 2 048 attaques selon les parts ci-dessous, et sert chaque village et chaque armée autant que les autres de son HDV. Une armée composée librement a au plus 60 % de son camp en commun avec chacune des tiennes pour cet HDV ; le programme le dit quand tes cartes ne laissent rien d'aussi différent.
5. Il écrit tout ce que le hasard décide, puis scelle le fichier : un examen modifié est refusé.

**Quand deux villages sont-ils le même ?** À partir de 74 % de ressemblance.
- Le programme essaie les huit façons de tourner ou de retourner un village, et les décalages qui rapprochent le plus de bâtiments.
- Un bâtiment à la même case compte pour un, à une ou deux cases pour un quart. Cela donne une part pour les bâtiments, une pour les pièges, une pour les remparts.
- Les bâtiments pèsent 80 % et les pièges 20 %. Des remparts différents retirent ensuite jusqu'à un cinquième.
- La copie d'une copie est dans le même groupe.
- Deux villages à plus d'un HDV d'écart ne sont pas comparés : une copie aussi éloignée peut passer inaperçue.

Il écrit deux fichiers. `exam.json` est l'examen, avec les noms de ses villages. `exam.secret.json` contient le mot d'où part chaque tirage, et les noms des villages mis de côté. **Les deux restent secrets, surtout pour qui entraîne le joueur.** Ne publie que des totaux : une note attaque par attaque, avec les villages, donne l'examen.

Les mêmes mot, villages, armées et cartes redonnent le même examen, sur n'importe quel ordinateur. Le mot est tiré au hasard si tu n'en donnes pas (`--word`, 16 caractères au moins) : celui qui le devine et qui a les mêmes villages possède ton examen.

**Ce programme peut-il tirer notre propre examen ?** Non. Il ne contient ni son mot, ni ses villages, ni ses armées : tout ce qu'il tire vient de tes fichiers et de ton mot. [Un essai](../tests/test_nothing_of_ours.py) surveille les fichiers qu'il ouvre et vérifie qu'il n'appelle personne. Nous lui avons aussi donné notre vrai mot et notre propre liste de villages : il ne retrouve pas mieux que le hasard ceux que nous gardons fermés.

**Les parts**

| | |
|---|---|
| Hôtel de ville de l'armée | 64 attaques à chacun des HDV 4 à 8, 96 aux HDV 9 à 13, 128 aux HDV 14 à 17, 320 au 18, 416 au 19 |
| Village | même HDV 1 371, un au-dessus 328, un en dessous 109, ligue Légende 240 |
| Armée | telle que tu l'as donnée environ 995, avec un à trois petits changements environ 645, composée librement 409 |
| Ton château | habituel 63 % ; modifié, celui d'une autre armée, à moitié plein, vide : environ 9 % chacun |
| Château adverse | plein 62 % : connu 30 %, une variante d'un connu 18 %, au hasard 13 % ; vide 29 % ; à moitié plein 9 % |
| Améliorations | la moitié des villages et la moitié des armées sont au maximum, les autres en progression : 75 % du dernier niveau en moyenne, 70 % pour les remparts |
| Niveaux dans le château adverse | le meilleur de son HDV six fois sur dix, sinon un ou deux niveaux autour, jamais au-dessus de ce que le château peut recevoir |

**En ligue Légende, le château adverse est toujours plein**, car le défenseur y choisit ses troupes une fois et elles restent. Ailleurs, un sur trois est vide. Un château plein n'a plus aucune place libre, même dans un village où il est en retard.

Trois différences avec notre propre examen. Le nôtre améliore aussi certains villages « défenses d'abord », un ordre que le générateur public de villages n'a pas. Il contient les trois réglages des serveurs. Et ses armées libres viennent d'une autre grammaire.

Les armées composées librement viennent d'une petite grammaire écrite pour ce programme : une force principale, celles qui l'aident, ce qui ouvre le chemin, des sorts et des équipements qui vont ensemble. Elle est plus simple que celle de notre propre examen, et personne n'a mesuré la force de ses armées.

S'il manque des HDV, ou avec un autre nombre d'attaques (`--attacks`), les parts sont gardées au plus près, et le programme dit ce qui n'est plus couvert.

## Le lire : cinq niveaux

Un seul examen, 2 048 attaques jouées une fois. Chaque attaque a une étiquette, écrite avant que quelqu'un joue. La première ligne vraie décide.

| Niveau | L'attaque |
|---|---|
| **Légende** (`Legend`) | les règles de la ligue Légende |
| **Difficile** (`Hard`) | le village est un HDV au-dessus de l'armée |
| **Inconnu** (`Unfamiliar`) | l'armée a été composée librement, par le programme |
| **Standard** (`Standard`) | même HDV, l'armée et son château tels que les joueurs les utilisent |
| **Varié** (`Varied`) | tout le reste : une armée modifiée, un autre château, un village un HDV en dessous |

Notre propre examen suit les mêmes étiquettes. Pour les armées libres, il n'a écarté que les quasi-jumelles des armées connues : la règle est plus stricte ici. Le tien aura presque les mêmes nombres : les trois premiers bougent de quelques attaques d'un tirage à l'autre.

| | Attaques | Marge entre deux joueurs |
|---|---:|---:|
| Standard | 512 | 4,7 points |
| Varié | 673 | 4,1 |
| Inconnu | 295 | 6,1 |
| Difficile | 328 | 5,7 |
| Légende | 240 | 7,3 |
| Tout | 2 048 | 2,6 |

**Un quart des attaques de chaque HDV sont au niveau Standard**, car c'est lui qu'on lit en premier. Le hasard seul en donne moins. Le programme prend alors des attaques du niveau Varié à qui il manque une seule chose, l'armée exacte ou son vrai château, et la leur rend. Il les choisit à partir du mot, avant que quelqu'un joue.

```sh
python make_exam.py score exam.json un.jsonl
```

Le programme affiche toujours les cinq ensemble. Fais pareil quand tu publies : le niveau Standard seul flatterait, le niveau Légende seul découragerait.

## Le jouer

1. **Écris ton joueur**, un fichier avec une fonction : [comment faire](player.fr.md). Essaie-le d'abord sur le jeu inventé.
2. **Prépare [clash-battle-engine](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/clash-replay/README.fr.md#premier-combat)**, le moteur, dans sa version du 27 décembre 2026 ou une plus récente : ce dépôt n'en a pas. Une plus ancienne prépare certains villages sans leurs héros et certaines troupes au niveau 1 : le programme la refuse donc. Il faut au moteur ta propre copie du jeu, version 19.32.4, et sa page donne le reste : Android NDK r30, puis Docker avec une archive Android sous Linux ou WSL2, ou une machine Android hors ligne. Ajoute un paquet Python : `python -m pip install jsonschema==4.25.1`.
3. **Vérifie que chaque attaque peut être préparée.** Rien n'est joué, donc rien de l'examen n'est dépensé. Compte un quart d'heure avec un seul moteur :

   ```sh
   python play_exam.py ready exam.json --engine ../clash-battle-engine --villages villages/
   ```
4. **Joue-le.**

   ```sh
   python play_exam.py play exam.json --engine ../clash-battle-engine --villages villages/ --player mine.py --out mine.jsonl
   ```

À la fin, il affiche les cinq niveaux et leurs intervalles.

- **Coupe-le quand tu veux.** Chaque attaque est écrite dès qu'elle est finie. La même commande continue, et n'en rejoue aucune.
- **Il ne dit rien des étoiles avant la fin** : une note lue à moitié donne envie de s'arrêter là, ou de recommencer.
- **Si le moteur rate**, l'attaque est rejouée. Après trois essais en tout, tout s'arrête, et dit pourquoi : aucune attaque n'est laissée de côté.
- **Il refuse de mélanger.** Un autre joueur, un autre moteur ou un autre examen demande un autre fichier de résultats. Un village qui n'est pas le fichier d'où l'examen a été tiré est refusé.
- **`--engines 4`** joue quatre combats à la fois. La note devrait être la même : elle l'était avec un ou deux moteurs, sur le vrai.
- **Il n'écrase jamais autre chose.** Un fichier donné à `--out` qui ne contient pas de résultats est refusé, sans être touché.
- **Chaque ouverture est notée** à côté de l'examen, dans `exam.openings.txt`.
- **Si ton moteur est préparé ailleurs**, `--runtime`, `--bundle` ou `--android-serial` disent où, comme dans clash-battle-engine.

**Ce qui a été vérifié, et ce qui ne l'a pas été.** Le 27 décembre 2026, ce programme a joué 48 attaques avec le vrai moteur, sur les 15 villages publics de clash-battle-engine et avec des armées inventées. Toutes ont été préparées et jouées jusqu'au bout, et un ou deux moteurs ont donné les mêmes combats. Un premier essai avait montré deux défauts, corrigés avant celui-ci. **Aucun examen entier n'a encore été joué**, et ces villages ne disent rien des HDV 4 à 6. Dans un essai plus ancien, où un autre programme préparait les attaques, 256 attaques sur 256 ont donné le même combat dans le moteur public du 27 décembre 2026 et dans notre propre version, instant par instant. Elles étaient sur les 15 villages publics, à partir de l'HDV 7, avec les trois mêmes réglages des serveurs des deux côtés : sans eux, presque chaque combat se déroule autrement. Cela n'a pas été refait avec `play_exam.py`. La version du moteur fait partie de la note : elle est écrite dans les résultats.

<details><summary>Ce que dit chaque attaque du fichier, pour un autre moteur</summary>

| Dans le fichier | Ce que c'est |
|---|---|
| `village` | Le plan, son HDV et ses améliorations. `mode`, `progress`, `wall_progress`, `building_order`, `wall_order`, `progression_range`, `supercharge` et `seed` sont les réglages de `generate`, dans le fichier `synthetic_village.py` de ce projet |
| `battle_modifier` | Le réglage de la ligue Légende, avec le nom que lui donne ce projet, ou rien |
| `army` | Les cartes de l'attaquant. `upgrades` : au maximum de son HDV, ou une part de ses améliorations, avec une graine. `mode` : si le Grand Gardien marche ou vole. Dis-le à ton moteur : sans cela, il marche sous une armée volante |
| `own_castle` | Les troupes, les sorts et l'engin de siège, chacun avec son niveau |
| `hidden` | Les troupes du château adverse avec leurs niveaux (voir plus bas), la graine du hasard du combat (`timestamp` dans les documents de combat de clash-battle-engine), un départ en retard de 0 à 39 pas de 16 ms, et la graine de la main |
| `server_settings`, en tête du fichier | Les réglages des serveurs du jeu, si tu en as donné. Dans les documents de combat de clash-battle-engine, ils vont dans le bloc `KillSwitches` de `globals`, vide dans ses exemples |

**Le château adverse** est écrit une fois pour chaque niveau qu'il peut avoir, le meilleur d'abord, car un village en progression peut être en retard sur lui. Construis le village, regarde son château, et prends dans `castles` l'entrée du même `level` (le premier est 1 ; clash-battle-engine compte à partir de 0). Ne coupe jamais dans un plus grand : cela laisse des trous, et des troupes d'un niveau que ce château ne peut pas recevoir.

**La main** est dans [`exam/hand.py`](../exam/hand.py), quelques lignes : ses erreurs doivent être les mêmes pour tous. Le reste des règles est dans [`exam/referee.py`](../exam/referee.py), qui ne connaît aucun moteur. Pour en brancher un autre, écris ce que [`exam/engine.py`](../exam/engine.py) fait pour celui-ci : préparer une attaque, et répondre à `live_step`.

</details>

## Les règles d'une note honnête

1. **Une attaque par situation, la première.** Une panne du programme se rejoue ; une mauvaise attaque, non.
2. **Le joueur voit ce que voit un humain.** Rien de `hidden`, aucun piège, aucune défense cachée avant qu'elle se montre.
3. **Une main humaine** : un seul doigt, environ six poses par seconde au plus, et un regard tous les tiers de seconde.
4. **Pas de répétition.** Un joueur qui simule avant d'attaquer, cherche un plan ou choisit son armée va dans un tableau à part, « avec préparation », avec son nombre de combats simulés. Les deux tableaux ne se mélangent jamais.
5. **L'examen peut être passé en cours d'entraînement, mais aucune note ne choisit un joueur, un réglage ou un arrêt.** D'autres tests, sur d'autres villages, s'en chargent. Chaque ouverture est comptée et publiée, bonne ou mauvaise.
6. **Une note qui a fait l'un de ces trois choix met fin à l'examen.** Tires-en un autre.

**Le joueur a-t-il appris l'examen par cœur ?** Deux contrôles.

- Avant : `make_exam.py check exam.json --learned learned.txt --villages villages/ --cards cards.json` s'arrête si un village de l'examen, ou une copie proche au même HDV ou à un HDV voisin, fait partie des villages appris.
- Après : tire un second examen dans les villages mis de côté et joue-le une fois. Copie les fichiers listés sous `put_aside` dans `exam.secret.json` vers un nouveau dossier, `aside/`, puis :

  ```sh
  python make_exam.py make --villages aside/ --armies armies.json --cards cards.json --closed 0 --out second.json
  ```

  Fais aussi jouer les deux par [`players/simple.py`](../players/simple.py). Un joueur dont l'avance sur lui baisse de plus de cinq points connaissait sans doute le premier examen.

## Les ouvertures de notre propre examen

Quatorze jusqu'ici, toutes dans cette liste. Les quatre en gras sont dans le tableau [des résultats](results.fr.md). Les règles qui choisissent un joueur, un réglage ou un arrêt lisent d'autres tests, sur d'autres villages. Ces notes étaient connues quand nous avons changé ce qui suivrait une égalité entre deux entraînements, mais il n'y a pas eu d'égalité : voir plus bas. Le 28 décembre, nous avons aussi retiré une règle écrite quelques heures plus tôt, qui aurait arrêté le second entraînement à 600 000 attaques sans gain prouvé. Nous avions d'abord proposé de l'assouplir avant de connaître la note à 450 488, d'après un bilan sur d'autres villages, puis nous l'avons retirée une fois cette note connue. Elle aurait arrêté l'entraînement : à 602 024 attaques, le bilan ne montre pas de gain prouvé. Le même jour, en connaissant aussi cette note, nous avons prolongé cet entraînement jusque vers un million d'attaques, au-delà du budget fixé d'avance. Un tiers des villages mis de côté pour cet examen est gardé pour une dernière confirmation, et aucune note n'y a été prise. La faible note de nos scripts en ligue Légende (17 %) a toutefois fait partie de nos raisons de les améliorer, sur d'autres villages, et en les jugeant ailleurs que sur l'examen.

| Décembre 2026 | Qui a joué | Les cinq niveaux ensemble |
|---|---|---:|
| 25 | notre réseau, après un premier passage sur ses exemples | 48,1 % (45,5–50,8) |
| 25 | un réseau plus ancien, avec toutes les armées | 36,6 % (33,5–40,0) |
| 25 | un autre réseau plus ancien, avec toutes les armées | 36,2 % (33,0–39,4) |
| 25 | un réseau plus petit, qui n'avait appris que huit armées | 25,0 % (22,4–27,9) |
| 26 | **notre réseau, copie finie** | 53,2 % (50,6–55,8) |
| 26 | en reinforcement learning, après 105 452 attaques | 53,3 % (50,6–55,9) |
| 26 | le meilleur jusque-là à un autre test, plus petit, après 11 264 attaques | 53,6 % (51,0–56,3) |
| 26 | en reinforcement learning, après 150 504 attaques | 55,6 % (53,2–58,1) |
| 27 | en reinforcement learning, après 300 996 attaques | 54,0 % (51,6–56,5) |
| 27 | un second entraînement à plus petits pas, après 301 012 attaques | 56,0 % (53,7–58,3) |
| 28 | **le même entraînement, après 450 488 attaques** | 60,5 % (58,2–62,8) |
| 28 | **le même entraînement, après 601 000 attaques** | 60,2 % (57,8–62,5) |
| 29 | **le même entraînement, après 750 496 attaques, avec une correction de sa vue** | 63,2 % (60,9–65,6) |
| 30 | le joueur final, le même réseau avec répétition, jusqu'à 128 essais | 73,0 % (71,1–75,1) |

- **Le premier entraînement, à plus grands pas, n'a pas montré de progrès.** Après 150 504 attaques, il était 2,4 points au-dessus de la copie finie (0,3 à 4,6). L'étape suivante ne l'a pas confirmé : aucun écart visible. Sur plusieurs ouvertures, un écart de cette taille peut venir de la chance seule. Cet entraînement s'est arrêté depuis de lui-même, après 375 732 attaques, par une règle fixée avant son départ.
- **Le second entraînement est 10,1 points au-dessus de la copie finie** (7,9 à 12,3). Il est parti du réseau des 150 504 attaques. Après 301 012, il était 2,8 points au-dessus de la copie finie (0,8 à 4,9). Après 450 488, il était 7,3 points au-dessus d'elle (5,1 à 9,5), et 4,5 au-dessus de lui-même à 301 012 (2,5 à 6,5). Après 601 000, aucun écart ne se voyait avec lui-même à 450 488 (−0,3 point, −2,4 à 1,7). Après 750 496, avec la correction, il est 3,1 points au-dessus de lui-même à 601 000 (1,1 à 5,1).
- **La correction est entrée le 29 décembre, après 675 752 attaques.** Jusque-là, un héros tombé disparaissait de ce que voit le réseau, et il lançait souvent son sort de Réanimation loin de l'endroit. Une petite pièce, ajustée sur des Réanimations lancées par nos scripts et fixe depuis, lui montre maintenant où ses héros sont tombés. Elle ne change que l'endroit où tombe ce sort. Elle a d'abord été testée, sur d'autres villages. Aucune règle écrite d'avance ne la prévoyait : nous l'avons décidée le 28 décembre, en connaissant la note à 450 488, avant qu'un réseau corrigé soit noté.
- **Le dernier gain mélange cette correction et ce que le réseau a appris.** Sur les 617 attaques avec un sort de Réanimation : 5,5 points (1,5 à 9,6). Sur les 1 431 autres, où elle ne peut pas agir directement : 2,0 (−0,3 à 4,3), ce qui n'est pas établi. Comme le réseau s'entraîne maintenant avec elle, un petit effet indirect y reste possible.
- **Nos bilans, sur d'autres villages, n'ont établi aucun gain depuis 301 012 attaques** : 1,4 point (± 1,4), puis 0,3 (± 1,3), puis −0,5 (± 1,2) depuis la correction.
- **Le niveau Difficile bouge beaucoup** : 26 % (21–30) après 450 488 attaques, 19 % (15–24) après 601 000, 24 % (19–28) après 750 496.
- **Cet entraînement s'est arrêté quatre fois de lui-même**, la dernière après 750 496 attaques : il envisageait en moyenne moins de trois endroits où entrer. Nous avions décidé, avant le premier arrêt, de le relancer.
- **À cet examen, son avance sur nos scripts dépasse maintenant la marge d'erreur** : 4,6 points sur ceux dont il a appris (2,5 à 6,7), et 3,9 sur les scripts améliorés (1,8 à 6,0). Aux deux lectures d'avant, elle était dedans. Elle est la plus nette en ligue Légende, 28 % (23–34) contre 17 % et 20 %. Le réseau est aussi devant au niveau Varié, 79 % (76–82) contre 74 % et 75 %, mais c'est moins sûr.
- **À notre dernier test habituel, les scripts étaient devant, dans la marge d'erreur** : 86,6 % contre 85,1 % pour le réseau des 602 024 attaques, sur 5 320 attaques plus ordinaires dans d'autres villages, avec les 90 armées (1,5 point, −0,1 à 3,0). À 450 488, l'écart était de 2,7 points (1,2 à 4,3). La plus grande part de l'écart venait de l'HDV 19. Ce test n'a pas été rejoué depuis la correction. Les scripts ont été mis au point en partie sur ces villages.
- **Le second entraînement a aussi gagné un test direct**, le 27 décembre au soir, vers 353 000 attaques chacun. Sur huit nouveaux tirages de 2 476 attaques, dans d'autres villages, il fait trois étoiles dans 83,9 % d'entre elles, contre 77,4 % pour le premier entraînement et 80,2 % pour la copie finie. Il devance le premier entraînement dans chacun des huit tirages, de 6,5 points en tout (± 1,3), et la copie de 3,7 (± 1,2). L'entraînement continue à partir de lui.
- **Ce que ce test ne dit pas.** Il départage deux réseaux, pas deux réglages : chacun n'a été entraîné qu'une fois, et le premier était dans un creux. Il n'a ni village au-dessus du niveau de l'armée, ni attaque de ligue Légende : ses notes ne se comparent pas à celles du tableau.
- **La règle de ce test était écrite avant le départ du second entraînement.** Le 27 décembre, quand les notes du tableau étaient déjà connues, nous avons changé deux fois ce qui suivrait une égalité, chaque fois en faveur du second entraînement. Le second changement est venu pendant que le test se jouait, avant toute lecture. Comme il n'y a pas eu d'égalité, ces changements n'ont joué aucun rôle.
- Un troisième entraînement a moins bien marché au même test direct, et nous l'avons arrêté le 28 décembre : [le papier](../paper/README.fr.md) donne son résultat. Nous en avons arrêté un quatrième le même jour, après 501 672 attaques et avant son test direct : on ne sait pas s'il aide.
- Les deux réseaux plus anciens avaient déjà appris la moitié de ces villages. Les autres n'en avaient appris aucun.
- Nos scripts et une attaque très simple l'ont joué aussi, plusieurs fois, en partie pour vérifier que la même attaque donne le même combat.
- **Les scripts améliorés l'ont joué une fois**, le 27 décembre : 59,4 % (57,1–61,9) en tout, et 20 % (15–24) en ligue Légende, où aucun écart avec les anciens ne se voit (2,5 points, −0,4 à 5,4). Ce tableau garde les anciens, ceux qui ont joué les exemples de notre réseau.

## Comparer deux notes

**Sur le même examen : directement.** Les deux joueurs rencontrent les mêmes attaques.

```sh
python make_exam.py compare exam.json un.jsonl deux.jsonl
```

L'intervalle retire au sort des groupes entiers de villages, car les attaques sur un même village vont ensemble. S'il contient zéro, les deux joueurs ne sont pas départagés. Lis d'abord la dernière ligne : parmi tant de lignes, le hasard seul peut en marquer une. Pour 2 048 attaques sur environ 600 villages, la marge est de 2,6 points, 3,4 au pire. Un vrai écart doit atteindre 3,8 à 4,9 points pour être vu huit fois sur dix. Un seul niveau en demande un plus grand : `make_exam.py margins` dit combien pour ton examen.

<details><summary>Comment la marge est calculée</summary>

Pour *n* attaques, marge = 1,96 × 52,5 / √*n* × √(1 + *a* × (*m* − 1)).

- 52,5 points : de combien la différence entre deux de nos joueurs variait d'une attaque à l'autre.
- *m* : le nombre d'attaques sur un même village, en moyenne sur les attaques.
- *a* : à quel point les attaques sur un même village se ressemblent, 0,05 en général, 0,17 au pire.

Tes joueurs peuvent être différents des nôtres. Après `compare`, fie-toi à son intervalle.

</details>

**Sur deux examens : jamais telles quelles.** Fais jouer les deux par le *même* troisième joueur, et compare l'avance de chacun sur lui. [`players/simple.py`](../players/simple.py) suffit : il est le même pour tout le monde. Même ainsi, compte cinq points avant de croire à une différence.

**Quoi publier avec une note**

| Joueur | Standard | Varié | Inconnu | Difficile | Légende | Tout, avec sa marge | Avance sur `simple.py` | Préparation | Examen | Moteur |
|---|---|---|---|---|---|---|---|---|---|---|
| nom et version | % | % | % | % | % | % ± points | points | aucune, ou combats par attaque | 12 premiers caractères de son sceau | version |

## La forme des fichiers

### Un village

Trois façons d'en apporter un :

- **le dessiner** dans l'[éditeur de villages](https://github.com/NathanNT/clash-battle-engine/blob/main/tools/village-viewer/README.fr.md) de clash-battle-engine, puis exporter en JSON ;
- prendre un fichier dans la forme de ce projet ;
- l'écrire soi-même :

```json
{"town_hall": 12, "objects": [{"data": 1000001, "x": 22, "y": 22}, {"data": 1000010, "x": 18, "y": 19}]}
```

`data` est le numéro du bâtiment ou du piège dans le jeu, `x` et `y` la case de son coin. Ces numéros sont sous `names` dans `cards.json`, une fois ce fichier fabriqué. Le nom du fichier est le nom du village.

Un **lien de partage du jeu ne suffit pas** : il contient un identifiant, pas le village. En tirer un plan demande d'interroger les serveurs du jeu depuis un compte connecté, et aucun des deux projets ne le fait pour toi.

### Une armée

[Deux exemples](../examples/armies.json). `units` et `spells` comptent les cartes par leur nom dans `cards.json`. Les noms changent d'une version du jeu à l'autre : ces deux armées suivent la version 19.32.4. L'engin de siège est dans `castle` : un château vide n'en a pas.

Un héros a :
- `gear`, deux équipements, dès le premier jour : aux HDV 4 à 7, le Roi porte les deux avec lesquels il arrive ;
- `pet`, un nom ou `null` ;
- `mode`, `"ground"` (au sol) ou `"air"` (en l'air), pour le Grand Gardien seulement.

Le programme refuse une armée que le jeu refuserait, et dit pourquoi : trop de héros pour l'HDV, plus de deux sortes de super troupes, un familier porté deux fois, l'équipement d'un autre héros...

### Des résultats

`play_exam.py` les écrit : [ce que dit chaque ligne](player.fr.md#les-résultats). Depuis un autre programme, une ligne par attaque suffit, toutes :

```json
{"number": 0, "stars": 3, "destruction": 100}
```
