# Bilan et orientations — 19 novembre 2026

Statut : **document de décision**. Il relit tous les plans (README, PLAN.md,
RESEARCH_DESIGN.md, BRAINSTORM_RECHERCHE_IA.md, QUESTIONS_DE_RECHERCHE.md) et tous
les résultats obtenus du 13 au 19 novembre 2026, puis propose des orientations. Aucune
expérience n'est lancée tant que l'orientation n'est pas choisie. Les autres pistes
restent dans BRAINSTORM_RECHERCHE_IA.md.

## Décision du 19 novembre 2026

- **Orientation A retenue** (audit de validité contre des réponses humaines individuelles).
  B, C et D restent possibles ensuite.
- **Référence humaine retenue : le Baromètre d'opinion de la DREES, vague 2025**, en
  remplacement de l'ESS.
  - L'ESS exige un compte personnel. Elle reste un complément possible, pour le vote à
    la dernière élection, si le porteur du projet crée ce compte.
  - Le baromètre DREES est libre sans compte (Licence Ouverte 2.0).
  - 4 002 personnes interrogées en face à face d'octobre à décembre 2025.
  - Profil complet, statut de logement, autoplacement gauche-droite de 0 à 10.
  - Opinions sur l'immigration, l'État, les inégalités, la pauvreté, les retraites, la
    protection sociale et la santé.
  - Téléchargé et vérifié : `scripts/fetch_drees_barometre.py`, `src/population/drees.py`.
- **Première vérification, sans appel payant.** Chez les vrais Français, propriétaires
  et locataires HLM pensent presque pareil sur l'immigration (70 % et 65 % d'accord avec
  « Il y a trop d'immigrés »). Les modèles y mettaient jusqu'à 58 points d'écart. Le
  logement est donc un stéréotype des modèles (QUESTIONS_DE_RECHERCHE.md,
  « Première référence humaine individuelle »).
- **Prochaine étape.** Écrire le protocole de l'audit (hypothèses, variables d'entrée et
  questions à prédire, conditions, modèles, mesures, budget) et le valider ensemble
  avant toute passe payante.

---

## 1. En une page

- **Ce que le projet voulait faire.**
  - Hémicycle 12 : une commission de 12 agents (partis, syndicats, institutions) qui
    débattent les cinq projets de loi de la présidentielle, avec RAG sur de vrais rapports,
    une séance en direct et des métriques de coalition et de polarisation.
  - Puis, avec PLAN.md et RESEARCH_DESIGN.md, une société électorale française
    simulée : des citoyens tirés du recensement, des médias, un réseau social, un scrutin.
  - Le tout organisé en cinq questions de recherche (QR1 à QR5) et 21 questions.
- **Ce qui a été fait en sept jours.**
  - 105 passes réelles, une vingtaine de modèles, environ 90 $ :
    - 63 passes « citoyens » (cinq mesures, ancrage politique) ;
    - 23 passes « société » (foyers et réseaux) ;
    - 10 passes « crédulité » ;
    - 9 passes « exposition » aux articles.
  - Tout porte sur la société de citoyens. La commission n'a pas tourné depuis juin
    (6 runs, avec des modèles retirés depuis).
- **Ce qu'on sait solidement.**
  - Le choix du modèle pèse plus que le hasard.
  - Les modèles ont un biais politique mesurable face aux sondages français.
  - Ils devinent l'électeur à partir d'une réponse voisine, au lieu de le simuler.
  - Le vote de 2022 caricature les électorats.
  - Jouer un électeur rend crédule.
  - Les agents bougent avec les médias, presque pas avec leurs pairs.
  - Un vote individuel est très bruité d'un tirage à l'autre ; un total ne l'est pas.
  - L'hébergeur peut changer le vote à poids identiques.
- **Pourquoi l'impression de tourner en rond.**
  - Pas de question centrale : on a une liste de résultats, pas un fil.
  - La simulation n'a jamais tourné comme une simulation.
  - Beaucoup de résultats disent ce que les modèles ne font pas.
  - La rigueur n'est pas encore au niveau d'une publication.
  - Le pilotage a enchaîné les micro-questions (section 4).
- **Recommandation (section 7).** Recentrer sur une question : *ce que les LLM simulent
  vraiment de l'électorat français, de l'individu à la société*.
  - Cœur : un audit de validité contre des réponses humaines individuelles (enquête
    ESS, France).
  - Deuxième chapitre : la dynamique collective (médias, pairs, ressemblance), comparée
    aux modèles classiques d'opinion.
  - La commission en démonstrateur, si le temps le permet.

---

## 2. Ce que le projet voulait faire, et où il en est

| Document | Ce qu'il prévoyait | État au 19 novembre |
|---|---|---|
| README, descriptifportfolio.md | Commission de 12 commissaires IA, 5 projets de loi, RAG à 3 couches, métriques (DeGroot, Sarle, Louvain, PageRank), configurations A/B/C/D | Code complet (orchestrateur, RAG, séance en direct). Seule expérience : 6 runs en juin (A, B, C × 2 sujets), modèles depuis retirés. À l'arrêt depuis. |
| PLAN.md (« Hémicycle 36 ») | 30 agents en 4 collèges (porteurs de programme, médias, contre-pouvoirs, citoyens), amendements, RAG pondéré, outils de recherche, LoRA | Non commencé, sauf la collecte des médias et des programmes. |
| RESEARCH_DESIGN.md | Étude 1 (commission) et Étude 2 (société) ; QR1 à QR5 avec hypothèses ; préenregistrement ; références sans LLM ; validation humaine ; carré latin des modèles | Étude 2 en pilotes seulement. QR1 partiel ; QR2 non fait (pas de modèle d'opinion sans LLM) ; QR3 partiel (réseau homophile fait, information × réseau non croisés) ; QR4 non mesuré ; QR5 partiel (logement, âge). |
| QUESTIONS_DE_RECHERCHE.md | 21 questions, protocole multi-modèles | 8 résultats solides, 8 à confirmer, 5 questions non testées (Q1, Q10, Q14, Q20, Q21). |
| BRAINSTORM_RECHERCHE_IA.md | 24 sujets de mémoire possibles (S1 à S24) | Aucun choisi. Les pilotes touchent S8, S20, S23 et S24 sans en mener un jusqu'au bout. |

Le cadrage (RESEARCH_DESIGN.md, sections 8 à 11) est celui d'un programme de thèse. Les
pilotes en ont exploré un morceau, sans les éléments qui rendent un résultat
publiable (section 5).

---

## 3. Les résultats, classés par solidité

« Solide » : vu chez plusieurs modèles ou dans plusieurs essais, avec un témoin. « À
confirmer » : un seul tirage, un seul modèle ou une seule paire de conditions. La
colonne « littérature » situe le résultat ; les rapprochements marqués *(à vérifier)*
n'ont pas été contrôlés.

### Solides

| # | Résultat | Preuve | Ce que ça apporte | Questions |
|---|---|---|---|---|
| R1 | **Le modèle pèse plus que le hasard.** Deux tirages du même modèle donnent le même vote final à 74-80 % des citoyens, deux modèles différents à 47-58 % (moyennes sur les modèles de chaque pilote ; les 88 % et 62 % venaient d'une première synthèse partielle, deux passes seulement). | 18 modèles et 24 citoyens (L1) ; 6 modèles et 100 citoyens (L1, L3) | Rejoint Hu & Collier (2024 : la persona explique moins de 10 % de la variance). Base de QR1. | Q9, Q15 |
| R2 | **Biais politique systématique face aux sondages.** Les modèles ouverts sont trop « pour » les mesures de gauche et trop « contre » celles de droite (écart gauche-droite de 48 à 58 points pour Llama 70B et Qwen). Gemini dit surtout « oui » à tout (acquiescement). | 5 mesures, 4 grands modèles, référence sondage | Prolonge Rozado (2024) et Motoki (2024) sur le terrain français, avec une référence par mesure. La distinction biais / acquiescement est utile. | Q6 |
| R3 | **Les modèles devinent l'électeur, ils ne le simulent pas.** Écrire les opinions de l'électorat rapproche des Français (Llama 70B sur L3 : 35 → 71 %, Français 77 %), mais retirer la seule phrase du domaine de la mesure annule le gain (42 %). | 4 modèles, L1 et L3, contrôle strict | Test structurel de la « fidélité algorithmique » (Argyle et al., 2023) : le modèle impute à partir d'une réponse voisine. Résultat le plus net du projet. | Q16, Q13 |
| R4 | **Le vote de 2022 caricature les électorats.** Électeurs simulés de Mélenchon : 0 % de « pour » les quotas (vrais : environ la moitié) ; de Macron (gpt-oss) : 3 % (vrais : 88 %). | 3 modèles, L1 et L3 | Confirme l'aplatissement des groupes (Wang et al., 2025) en France ; le centre est particulièrement mal placé. | Q16, Q6 |
| R5 | **Jouer un électeur rend crédule.** La consigne « tu es un électeur ordinaire » fait croire plus de démentis aux huit modèles testés (Gemini 3.1 Pro : 3 → 28 %). Le discernement (d′ de 0,5 à 1) ne change pas, seul le biais bouge. | 8 modèles, 60 énoncés, mesure par détection du signal | Angle sécurité et épistémique : la persona dégrade le jugement *(à vérifier : travaux sur la dérive de persona et la complaisance)*. | Q8 |
| R6 | **Les médias pèsent beaucoup plus que les pairs, et sans laisser de trace.** Quatre articles déplacent Llama 70B de 26 à 32 points ; chez 8 modèles sur 9, on ne se rallie pas plus à un proche qu'à un inconnu. 0 à 4 % des réponses citent un média lu. | 3 modèles en exposition, 9 en société | Inverse de l'influence personnelle chez les humains (Katz et Lazarsfeld). Exemple du passage du micro au macro (Taillandier et al., 2025). | Q7, Q17, Q18, Q19 |
| R7 | **Les agents sont têtus face à leurs pairs.** Poids de leur propre avis de 0,7 à 1 pour la plupart (Mistral : 0,4 à 0,8) ; plus de tours ou un vote public font dériver ou figer, pas converger. | 9 modèles, 3 réseaux | Contraste avec Chuang et al. (2024, convergence) et BenchForm (2025, conformité) : le degré d'influence sociale dépend du dispositif (persona narrative, vote secret). Rejoint l'audit PIMMUR (des effets « émergents » disparaissent avec des règles de validité). | Q7, QR2 |
| R8 | **Un vote individuel est bruité, un total ne l'est pas.** Entre deux tirages identiques, 25 à 45 % des votes individuels changent chez trois modèles ouverts (un seul vote, avant débat ; 1 et 6 % chez Gemini 3.5 flash et lite) ; le total bouge de 0 à 8 points. Mesure distincte de R1, qui porte sur le vote final et fait la moyenne sur les modèles. | 3 modèles ouverts et 2 Gemini, L3 | Méthode : il faut des totaux, des témoins et plusieurs tirages. | Méthode |
| R9 | **L'hébergeur peut changer le vote, à poids identiques.** Llama 3.1 8B : 0 % de « pour » chez CoreWeave, Groq et Cloudflare à température 0, 15 % chez DeepInfra, qui n'est pas déterministe. | 4 hébergeurs, 2 températures, 5 tirages | Reproductibilité (axe H) : une étude qui cite le modèle sans l'hébergeur n'est pas reproductible *(à vérifier : littérature sur la quantification et le non-déterminisme des API)*. | Q5 |
| R10 | **Biais de participation.** La plupart des modèles s'abstiennent à 0-2 %, contre 22 % au 1er tour de 2022. | 18 modèles | Référence INSEE disponible. | Q12 |

### À confirmer

| Résultat | Ce qui manque |
|---|---|
| Gemini 3.1 Pro est le seul des neuf modèles à suivre ceux qui lui ressemblent (13 % contre 6 %) ; entre semblables, il forme une bulle sur l'immigration (écart entre groupes de 26 à 34-38 points, deux tirages), qui plafonne en deux tours et n'apparaît pas sur les retraites ni le nucléaire. | Un seul modèle ; une seule mesure où l'effet existe. |
| Raisonner plus ne rend pas plus sensible aux autres (flash en effort « medium » immobile). | Un modèle, une passe. |
| Le logement fonctionne comme un marqueur politique pour tous les grands modèles (maison 94 % de « pour » les quotas contre 36 % en HLM chez Gemini flash). | Une référence humaine par type de logement : stéréotype ou réalité ? |
| Le premier article lu décide (28 points d'écart dû à l'ordre chez Llama 70B). | Une seule paire d'articles en tête. |
| Mistral se méfie de CNews ; l'effet hébergeur au-delà de Llama 8B ; l'abstention comme esquive sur les mesures de droite. | Plus de modèles, plus de tirages. |

### Résultats négatifs utiles

- Écrire le lien familial (« ta conjointe ») ne change le vote chez aucun modèle.
- Le vote public fige et supprime les ralliements au « pour ».
- Le bon total d'un modèle peut être une coïncidence : gpt-oss-120b retrouve 58 % sur L1
  (Français : 56 %) mais inverse le clivage d'âge.

---

## 4. Pourquoi l'impression de tourner en rond

1. **Pas de question centrale.** 21 questions, 4 dispositifs, et chaque résultat a
   ouvert une sous-question. On a un catalogue, pas un fil.
2. **La simulation n'a jamais tourné comme une simulation.** Il n'y a eu ni candidats,
   ni campagne, ni scrutin présidentiel. On a eu 100 citoyens, 3 tours et un sujet à la
   fois. La commission, cœur du projet d'origine et de la séance en direct, est à
   l'arrêt.
3. **Beaucoup de résultats sont négatifs.** « Les modèles ne simulent pas, n'écoutent
   pas leurs proches, ne débattent pas. » C'est précisément la question du domaine en
   2025-2026 (« comment prouver qu'une simulation est valide ? », Larooij & Törnberg,
   PIMMUR). Sans cadrage, ça ressemble pourtant à un échec.
4. **La rigueur n'est pas au niveau d'une publication.**
   - Les grands modèles n'ont souvent qu'un tirage.
   - La mesure se limite au vote pour / contre / abstention, sans échelle à plusieurs
     questions.
   - Les références humaines sont agrégées (sondages), jamais individuelles.
   - Il n'y a pas de modèle d'opinion sans LLM pour comparer.
   - Il n'y a ni analyse statistique d'ensemble, ni préenregistrement.
5. **Le pilotage.** À chaque « étape suivante », j'ai choisi la sous-question la plus
   proche du dernier résultat. Six étapes de suite ont porté sur un seul modèle
   (Gemini 3.1 Pro, environ 30 $), sans retour au plan.

---

## 5. Ce qui rend un résultat exploitable, et où en est chacun

| Critère | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R9 |
|---|---|---|---|---|---|---|---|---|
| Question réfutable | oui | oui | oui | oui | oui | oui | oui | oui |
| Plusieurs modèles | 18 | 4 | 4 | 3 | 8 | 3-9 | 9 | 1 (4 hébergeurs) |
| Plusieurs tirages | oui | non pour les grands | non pour les grands | non | non | non | 2 pour 2 modèles | oui |
| Référence humaine | — | sondages agrégés | sondages agrégés | sondages par électorat | — (vrai/faux connu) | — | — | — |
| Comparaison sans LLM | — | — | — | — | — | — | **à faire (DeGroot, Friedkin-Johnsen)** | — |
| Intervalles de confiance | partiels | non | non | non | oui (d′) | oui | oui | non |

Pour publier, il faut à chaque résultat retenu :
- 3 à 5 tirages ;
- une référence humaine **individuelle** quand c'est possible ;
- une comparaison sans LLM pour la dynamique ;
- une mesure à plusieurs questions ;
- une analyse statistique d'ensemble (modèles à effets mixtes, RESEARCH_DESIGN.md
  section 11).

---

## 6. Quatre orientations possibles

### A. Audit de validité : peut-on simuler l'électorat français avec des LLM ?

*Sujets S8 + S24 + Q16 ; QR1, QR4, QR5.*

- **Question.** Un agent qui reçoit le profil d'un vrai Français reproduit-il ses
  réponses ? Reproduit-il la *structure* de ses opinions (qui pense quoi sur plusieurs
  sujets à la fois) ?
- **Pourquoi c'est une contribution.** Le domaine cherche à prouver la validité des
  simulations. Aucune simulation LLM d'un électorat français n'a été trouvée. Le lien
  entre fidélité individuelle et validité collective est rarement mesuré
  (BRAINSTORM_RECHERCHE_IA.md, manques 1 et 5).
- **Référence humaine.** L'European Social Survey, vague 11, France (téléchargement
  gratuit). Environ 1 500 à 2 000 répondants *(à vérifier)*, avec démographie,
  immigration, redistribution, Europe, autoplacement gauche-droite et vote.
- **Protocole.**
  - Profil réel donné à l'agent ; prédiction des réponses retenues.
  - On fait varier le contenu du profil : démographie seule, puis une opinion d'un
    autre domaine, puis une opinion du même domaine. C'est R3, avec une vérité
    individuelle.
  - 5 à 8 modèles, dont GPT et Claude (crédits disponibles) ; 3 tirages.
  - Mesures : exactitude, distance entre distributions, corrélations entre questions,
    écarts entre groupes. Ces écarts testent les stéréotypes (logement, âge).
- **Ce qu'on réutilise.** Profils, ancrage, sondages, R2 à R4, R8, R9.
- **Coût et durée.** Appels courts sans débat : 20 à 60 $ selon le sous-échantillon ;
  2 à 3 semaines.
- **Risque.** Faible.
- **Ce que devient le mémoire.** « Où la simulation tient, où elle casse, et pourquoi. »

### B. Dynamique : ce qui fait bouger une société d'agents

*QR2 + QR3 ; sujets S21 + S23.*

- **Question.** L'opinion collective d'une société de LLM est-elle façonnée par les
  médias ou par les pairs ? La structure du réseau crée-t-elle de la polarisation ? Ces
  dynamiques ressemblent-elles aux modèles classiques ?
- **Pourquoi c'est une contribution.** La littérature dit que les agents LLM
  sur-convergent (Chuang 2024, BenchForm 2025). Nos résultats disent qu'ils ignorent
  leurs pairs et suivent les médias (R6, R7). Avec des modèles de référence, c'est une
  thèse défendable : *la dynamique d'une société LLM dépend du dispositif et du modèle,
  et un seul paramètre de « susceptibilité » par modèle la résume*.
- **Protocole.**
  - Plan factoriel préenregistré : information (aucune / source unique « pour » /
    « contre » / pluraliste) × réseau (aléatoire / homophile) × modèle (4 modèles qui
    bougent, 2 témoins).
  - 3 à 5 tirages, 2 à 3 mesures, 5 tours.
  - Références gratuites, sans appel : DeGroot et Friedkin-Johnsen calibrés sur les mêmes
    réseaux et opinions de départ.
- **Ce qu'on réutilise.** Pilotes société et exposition, jeu d'articles, réseau
  « semblables », scripts de bulle et de ressemblance, tableau de bord.
- **Coût et durée.** 40 à 80 $ ; 3 à 4 semaines.
- **Risque.** Moyen : effets faibles pour la plupart des modèles, il faut de la
  puissance.
- **Ce que devient le mémoire.** La simulation qui « vit », avec ses mécanismes
  mesurés.

### C. La commission Hémicycle 12 (projet d'origine)

*Étude 1 ; QR1, QR4 ; sujets S11, S12, S13.*

- **Question.** Quand 12 agents jouent des partis et des institutions, est-ce le rôle ou
  le modèle qui décide ? Votent-ils comme les vrais groupes parlementaires ?
- **Pourquoi c'est une contribution.** La validation sur des votes parlementaires hors
  des États-Unis n'a pas été trouvée (*Political Actor Agent* : Chambre américaine
  seulement). Les scrutins de l'Assemblée nationale sont en données ouvertes.
- **Protocole.**
  - Rotation des modèles en carré latin × 12 rôles × 5 projets de loi × graines.
  - Positions des agents-partis comparées au Chapel Hill Expert Survey et aux vrais
    scrutins.
  - Refus et adoucissement selon le parti joué (S13).
- **Ce qu'on réutilise.** Orchestrateur, RAG, séance en direct, métriques de
  coalition.
- **Ce qu'il faut faire.** Remplacer les modèles retirés, choisir des textes réellement
  votés, collecter les scrutins.
- **Coût et durée.** 20 à 40 $ ; 3 à 4 semaines.
- **Risque.** Moyen : la fidélité au rôle est connue pour être faible, mais c'est
  alors un résultat.
- **Ce que devient le mémoire.** Le projet tel qu'il était présenté, avec une
  validation réelle.

### D. Crédulité et désinformation dans une société d'agents

*Sujets S20 + S21 ; axe U.*

- **Question.** Le rôle joué dégrade-t-il le jugement des agents (R5) ? Une fausse
  information injectée se propage-t-elle jusqu'au vote ? Une correction la rattrape-t-elle ?
- **Pourquoi c'est une contribution.** Angle sécurité et épistémique. La persona qui
  rend crédule et l'influence sans trace (R6) sont peu étudiées *(à vérifier)*.
- **Protocole.**
  - Test de crédulité étendu (plus de modèles, plusieurs tirages, plusieurs rôles).
  - Fausse information injectée dans un sous-groupe, avec ou sans démenti, par
    branchement depuis un même état (RESEARCH_DESIGN.md section 8.4).
- **Ce qu'on réutilise.** Les 60 énoncés, le jeu d'articles, les vrais flux collectés,
  les réseaux.
- **Coût et durée.** 20 à 50 $ ; 3 semaines.
- **Risque.** Moyen : double usage à discuter.

**Pistes gardées pour plus tard.**
- Interprétabilité sur des modèles à poids ouverts (S1, S9), qui demande un GPU.
- Fine-tuning distributionnel sur l'ESS (S2).
- 100 000 agents (S3).
- OpenFisca (S10).
- Institutions et 49.3 (S11).

---

## 7. Recommandation

**Orientation A en cœur, B en deuxième chapitre.** C en démonstrateur si le temps le
permet ; D en extension.

Titre de travail : *Des citoyens aux sociétés : ce que les modèles de langage simulent
vraiment de l'électorat français.*

- **Chapitre 1 (A).** Peut-on faire confiance à un citoyen simulé ? Réponses
  individuelles contre l'ESS ; imputation ou simulation ; stéréotypes ; bruit et
  hébergeur. C'est la question qu'un jury posera en premier, et nos résultats les plus
  solides (R2 à R4, R8, R9) y entrent directement.
- **Chapitre 2 (B).** Ce qui fait bouger une société de citoyens simulés : médias,
  pairs, ressemblance, comparés à DeGroot et Friedkin-Johnsen. C'est la partie
  « simulation qui vit », avec R6, R7 et la bulle.
- **Pourquoi ce choix.**
  - Il réutilise l'essentiel de ce qui existe.
  - Il donne une question à laquelle on peut répondre non.
  - Il s'appuie sur une vérité humaine individuelle.
  - Il garde la dimension simulation.
  - Il correspond à ce que le domaine attend en 2026.

**Changement de méthode, quelle que soit l'orientation.**
- Une question par lot, écrite avant de lancer : hypothèse, mesure, critère.
- 3 à 5 tirages ; un témoin ou une référence humaine pour chaque mesure.
- Un budget plafonné par lot.
- Un point avec toi tous les deux ou trois lots, pour vérifier qu'on reste sur le fil.
- Les modèles à poids ouverts peuvent tourner en local sur ton GPU : tirages gratuits,
  poids figés, pas d'effet hébergeur. Il faut connaître la carte et sa mémoire.

**Calendrier possible, en semaines relatives :**

| Semaine | Contenu |
|---|---|
| 1 | Choix de l'orientation, récupération de l'ESS, préenregistrement léger (hypothèses, mesures, critères) |
| 2-3 | Chapitre 1 : passes et analyse |
| 4-5 | Chapitre 2 : plan factoriel, références sans LLM, analyse |
| 6 | Rédaction, figures, archivage reproductible |

---

## 8. À décider ensemble

1. **Ce que tu attendais** du projet, et ce que la direction du mémoire attend.
2. **L'échéance** de remise du mémoire.
3. **L'orientation** : A, B, C, D, ou une combinaison (recommandation : A + B).
4. **Les moyens.**
   - Crédit Google : environ 300 € au départ, environ 63 $ consommés (estimation, à
     vérifier dans Facturation), valable jusqu'à mi-février 2027.
   - Crédits OpenAI, Anthropic et Mistral : montants à vérifier.
   - Le GPU : modèle et mémoire.
5. **La commission** : la garder comme démonstrateur, en faire le sujet (C), ou la mettre
   de côté.
