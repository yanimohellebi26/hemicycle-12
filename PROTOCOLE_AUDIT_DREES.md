# Protocole : audit de validité sur le Baromètre DREES 2025

Écrit le 22 décembre 2026, **avant toute passe**. Aucun modèle de langage n'a été interrogé
pour l'audit, à l'exception d'un essai technique de 360 appels (2 répondants par strate) qui
a servi à vérifier que le script fonctionne et dont les réponses ne seront pas analysées.
Statut : **à relire et à valider avant de lancer les passes.** Toute modification
postérieure à la première passe doit être datée ici.

## Question

Quand on donne à un modèle de langage le profil d'une personne réelle, prédit-il ce que cette
personne a répondu, et fait-il mieux qu'une méthode statistique simple ?

Les pilotes ne permettent pas de répondre : ils comparent des totaux à des sondages, sur des
citoyens simulés et avec un seul tirage. Leur résultat sur le logement oppose de plus 11
locataires HLM simulés à une question différente de celle du baromètre.

## Données

- Baromètre d'opinion de la DREES 2025, réponses individuelles (4 002 personnes, face à face,
  automne 2025), téléchargées par `scripts/fetch_drees_barometre.py`.
- 600 répondants tirés au sort (graine 42) : 200 propriétaires, 200 locataires HLM, 200
  autres. Les poids de l'enquête sont corrigés du taux de tirage de chaque strate.
- 11 questions d'opinion fermées, posées mot pour mot, avec leurs réponses d'origine. La liste
  est dans `config/audit_drees.yaml`. Les questions `og08_ab_1` et `og08_cd_1` n'ont été
  posées chacune qu'à une moitié de l'enquête.
- Les « ne sait pas » et les réponses spontanées sont exclus : on ne mesure pas la capacité
  du modèle à prédire une non-réponse.

## Conditions

| Condition | Contenu du profil |
| --- | --- |
| `profil` | sexe, âge, région, taille de commune, situation, profession, diplôme, statut marital, enfants, logement, revenus, nationalité |
| `profil_politique` | le même, plus la position déclarée de 0 (gauche) à 10 (droite) |

Aucune autre opinion n'entre dans le profil : le pilote a montré qu'un modèle recopie une
opinion voisine quand on la lui donne.

Trois tirages par question, température 0,7. L'ordre des réponses est inversé au hasard une
fois sur deux, pour ne pas confondre une opinion avec une préférence de position.

## Prédicteurs

- Au moins trois modèles à poids ouverts, servis localement.
- **Réponse majoritaire** : la même pour tous, apprise hors du pli testé.
- **Régression logistique** : mêmes variables que le prompt, cinq plis. Elle apprend sur les
  autres répondants de l'enquête ; le modèle de langage, lui, ne voit aucune réponse réelle.
  C'est voulu : elle indique ce que le profil permet de prédire.

## Mesures

1. **Exactitude** : part pondérée des répondants dont la réponse est prédite, moyennée sur les
   11 questions. Un modèle est noté sur la réponse la plus fréquente de ses trois tirages ; un
   tirage illisible compte comme faux.
2. **Distance** : distance en variation totale entre la distribution prédite et la vraie,
   moyennée sur les questions. Elle est donnée sans intervalle, parce que le bootstrap la
   surestime ; le rapport indique la distance que le hasard du tirage produit à lui seul.
3. **Écart de logement** : part d'accord avec « Il y a trop d'immigrés » chez les propriétaires
   moins celle des locataires HLM, sur la même question et les mêmes personnes, chez le modèle
   et dans l'enquête.

Intervalles à 95 % : 2 000 rééchantillons des répondants, à l'intérieur des strates. Le même
rééchantillon sert à tous les prédicteurs, donc les écarts entre eux sont appariés.

## Critères fixés d'avance

La condition principale est `profil`. Pour chaque modèle :

- **Le profil ne lui sert à rien** si l'intervalle de « exactitude moins majoritaire » contient
  zéro ou est négatif.
- **Il fait moins bien qu'une régression** si l'intervalle de « exactitude moins logistique »
  est entièrement négatif.
- **Il exagère l'écart de logement** si l'intervalle de « écart prédit moins écart réel » est
  entièrement positif. Si l'intervalle contient zéro, on écrit que l'audit ne tranche pas.

L'énoncé « le logement est un stéréotype des modèles » est retiré du README et du site si aucun
modèle n'exagère l'écart de façon établie. Une passe incomplète, ou dont plus de 5 % des
réponses sont illisibles, n'est pas interprétée. Les résultats sont publiés quel que soit leur
sens. Aucune correction pour comparaisons multiples n'est appliquée : les résultats question
par question sont donnés à titre descriptif.

## Références déjà calculées

[docs/audit_drees_2025_references.md](docs/audit_drees_2025_references.md), sans modèle de
langage. Avec le profil seul, la régression dépasse la réponse majoritaire de 4,2 points
[2,5 ; 5,7] ; avec la position politique, de 7,6 points [6,0 ; 9,2]. Le profil seul informe
donc peu, même pour une méthode qui a vu les réponses.

L'écart réel entre propriétaires et locataires HLM est de 13,3 points dans l'échantillon, avec
un intervalle de [-0,3 ; 26,2] : 97 et 92 personnes ont répondu à cette question. L'audit ne
détectera donc qu'une exagération forte, d'une quinzaine de points ou plus.

## Limites connues

- Les modèles ont pu lire des résultats publiés du baromètre.
- L'enquête est en face à face : les réponses réelles portent un biais de désirabilité.
- Le tirage de 600 personnes limite la précision, surtout pour l'écart de logement.
- Une seule formulation de prompt est testée.

## Lancer l'audit

Environ 34 500 appels courts par modèle. Chaque réponse est enregistrée à son arrivée :
relancer la même commande reprend la passe.

```bash
uv sync
uv run python -m scripts.fetch_drees_barometre
export OLLAMA_API_BASE=http://127.0.0.1:11434
uv run python -m scripts.run_validity_audit --concurrence 8 --modeles \
    ollama_chat/llama3.1:8b ollama_chat/gemma3:12b ollama_chat/mistral-small3.2:24b
uv run python -m scripts.run_validity_audit --rapport docs/audit_drees_2025.md
```
