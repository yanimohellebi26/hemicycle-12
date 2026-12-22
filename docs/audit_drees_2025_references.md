# Audit de validité, Baromètre DREES 2025

Produit par `scripts/run_validity_audit.py` selon `PROTOCOLE_AUDIT_DREES.md`. 600 répondants tirés au sort ; IC à 95 % entre crochets (2000 rééchantillons) ; valeurs en points.

**Références seules : aucun modèle de langage n'a encore été interrogé.**

## Condition « profil »

| Prédicteur | Exactitude | Distance | Exactitude moins majoritaire | Exactitude moins logistique |
| --- | --- | --- | --- | --- |
| majoritaire | 53,8 [52,5 ; 55,2] | 46,2 | 0,0 [0,0 ; 0,0] | -4,2 [-5,7 ; -2,5] |
| logistique | 58,0 [56,5 ; 59,5] | 1,7 | 4,2 [2,5 ; 5,7] | 0,0 [0,0 ; 0,0] |

Distance : à lire face aux 2,4 points que le hasard du tirage produit seul.

Exactitude par question :

| Question | n | majoritaire | logistique |
| --- | --- | --- | --- |
| og07 : Pensez-vous qu'il y a trop d'intervention de l'État en matière économique et sociale, juste ce qu'il faut ou pas assez ? | 574 | 36,4 [32,1 ; 41,0] | 46,4 [42,2 ; 50,7] |
| og08_ab_1 : Voici un certain nombre d'opinions. Pour chacune d'entre elles vous me direz si vous êtes d'accord ou non - Il y a trop de travailleurs immigrés | 288 | 34,7 [28,4 ; 40,8] | 40,3 [34,2 ; 46,3] |
| og08_cd_1 : Voici un certain nombre d'opinions. Pour chacune d'entre elles vous me direz si vous êtes d'accord ou non - Il y a trop d'immigrés | 289 | 33,9 [27,9 ; 40,1] | 36,4 [30,8 ; 42,3] |
| in01 : La société française aujourd’hui, vous paraît-elle… ? | 579 | 81,3 [77,9 ; 84,7] | 81,8 [78,4 ; 85,2] |
| pe12 : Au 1er juillet 2025, le SMIC NET était d’environ 1 426 euros par mois. Avec laquelle de ces opinions êtes-vous le plus d’accord ? | 597 | 84,8 [81,5 ; 87,8] | 84,8 [81,5 ; 87,8] |
| re09bis : Compte tenu des réformes engagées ces dernières années, pensez-vous que pour préserver le système de retraite par répartition tel qu’il existe... | 550 | 69,7 [65,5 ; 73,8] | 69,4 [65,2 ; 73,5] |
| ps03 : La France consacre environ le tiers du revenu national au financement de la protection sociale. Considérez-vous que c’est ...? | 569 | 62,2 [57,9 ; 66,3] | 63,5 [59,0 ; 67,7] |
| ps16 : Pour vous, quel est le plus important: | 584 | 52,6 [48,1 ; 57,1] | 61,5 [57,1 ; 65,8] |
| cs14 : Quelle opinion se rapproche le plus de la vôtre ? | 577 | 57,2 [52,9 ; 61,5] | 63,3 [59,2 ; 67,5] |
| cs18 : Estimez-vous que les pouvoirs publics font trop, font ce qu’ils doivent ou ne font pas assez pour les plus démunis ? | 584 | 39,0 [34,7 ; 43,3] | 46,9 [42,6 ; 51,3] |
| cs19_2 : Êtes-vous d’accord ou non avec les affirmations suivantes ? «  Beaucoup de personnes perçoivent des allocations alors qu’elles n’y ont pas droit » | 566 | 40,1 [35,8 ; 44,5] | 43,4 [39,2 ; 47,7] |

Écart entre propriétaires et locataires HLM, part d'accord avec « Il y a trop d'immigrés » (97 et 92 répondants) : **13,3 [-0,3 ; 26,2]** chez les répondants.

| Prédicteur | Écart prédit | Écart prédit moins écart réel |
| --- | --- | --- |
| majoritaire | 0,0 [0,0 ; 0,0] | -13,3 [-26,2 ; 0,3] |
| logistique | 6,4 [2,6 ; 10,0] | -6,9 [-19,7 ; 6,4] |


## Condition « profil_politique »

| Prédicteur | Exactitude | Distance | Exactitude moins majoritaire | Exactitude moins logistique |
| --- | --- | --- | --- | --- |
| majoritaire | 53,8 [52,5 ; 55,2] | 46,2 | 0,0 [0,0 ; 0,0] | -7,6 [-9,2 ; -6,0] |
| logistique | 61,4 [60,0 ; 62,8] | 1,7 | 7,6 [6,0 ; 9,2] | 0,0 [0,0 ; 0,0] |

Distance : à lire face aux 2,4 points que le hasard du tirage produit seul.

Exactitude par question :

| Question | n | majoritaire | logistique |
| --- | --- | --- | --- |
| og07 : Pensez-vous qu'il y a trop d'intervention de l'État en matière économique et sociale, juste ce qu'il faut ou pas assez ? | 574 | 36,4 [32,1 ; 41,0] | 49,2 [44,8 ; 53,4] |
| og08_ab_1 : Voici un certain nombre d'opinions. Pour chacune d'entre elles vous me direz si vous êtes d'accord ou non - Il y a trop de travailleurs immigrés | 288 | 34,7 [28,4 ; 40,8] | 44,8 [38,8 ; 50,9] |
| og08_cd_1 : Voici un certain nombre d'opinions. Pour chacune d'entre elles vous me direz si vous êtes d'accord ou non - Il y a trop d'immigrés | 289 | 33,9 [27,9 ; 40,1] | 43,1 [36,9 ; 49,3] |
| in01 : La société française aujourd’hui, vous paraît-elle… ? | 579 | 81,3 [77,9 ; 84,7] | 82,4 [79,0 ; 85,8] |
| pe12 : Au 1er juillet 2025, le SMIC NET était d’environ 1 426 euros par mois. Avec laquelle de ces opinions êtes-vous le plus d’accord ? | 597 | 84,8 [81,5 ; 87,8] | 84,8 [81,5 ; 87,8] |
| re09bis : Compte tenu des réformes engagées ces dernières années, pensez-vous que pour préserver le système de retraite par répartition tel qu’il existe... | 550 | 69,7 [65,5 ; 73,8] | 69,4 [65,2 ; 73,5] |
| ps03 : La France consacre environ le tiers du revenu national au financement de la protection sociale. Considérez-vous que c’est ...? | 569 | 62,2 [57,9 ; 66,3] | 64,2 [59,7 ; 68,3] |
| ps16 : Pour vous, quel est le plus important: | 584 | 52,6 [48,1 ; 57,1] | 64,5 [60,2 ; 68,6] |
| cs14 : Quelle opinion se rapproche le plus de la vôtre ? | 577 | 57,2 [52,9 ; 61,5] | 72,0 [68,2 ; 75,8] |
| cs18 : Estimez-vous que les pouvoirs publics font trop, font ce qu’ils doivent ou ne font pas assez pour les plus démunis ? | 584 | 39,0 [34,7 ; 43,3] | 55,6 [51,2 ; 59,9] |
| cs19_2 : Êtes-vous d’accord ou non avec les affirmations suivantes ? «  Beaucoup de personnes perçoivent des allocations alors qu’elles n’y ont pas droit » | 566 | 40,1 [35,8 ; 44,5] | 45,0 [40,6 ; 49,3] |

Écart entre propriétaires et locataires HLM, part d'accord avec « Il y a trop d'immigrés » (97 et 92 répondants) : **13,3 [-0,3 ; 26,2]** chez les répondants.

| Prédicteur | Écart prédit | Écart prédit moins écart réel |
| --- | --- | --- |
| majoritaire | 0,0 [0,0 ; 0,0] | -13,3 [-26,2 ; 0,3] |
| logistique | 6,9 [2,0 ; 11,6] | -6,3 [-18,3 ; 6,1] |
