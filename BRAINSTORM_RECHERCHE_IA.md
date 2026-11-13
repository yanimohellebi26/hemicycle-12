# Brainstorming — angles de recherche (IA, agents, éthique, société)

Date : 13 novembre 2026 (deux vagues de recherche bibliographique le même
jour). Statut : **réflexion ouverte**. Aucune piste n'est retenue ou écartée
ici ; le tri se fera avec la direction du mémoire. Ce document complète
RESEARCH_DESIGN.md (protocole, profils de vie, éthique) avec des angles
propres à un **master recherche en IA**, élargis à l'IA agentique et aux
dimensions éthiques, sociales, sociétales et humaines.

**Organisation.**

1. État de l'art 2024-2026 et manques repérés (deux vagues).
2. Axes techniques A à L : interprétabilité, apprentissage, passage à
   l'échelle, évaluation, dynamiques multi-agents, sécurité, langue,
   reproductibilité, architectures agentiques, institutions, boucle
   politique-économie, alignement pluraliste.
3. Axes éthiques, sociaux, sociétaux et humains M à T (la lettre S est
   réservée aux sujets de mémoire), puis U, axe mixte : agents journalistes,
   écosystème médiatique et crédulité des agents.
4. Données ouvertes françaises mobilisables.
5. Croisements avec les profils de vie.
6. Sujets de mémoire possibles (S1 à S24).
7. Ressources, 8. Prochaines étapes, 9. Références.

Documents associés :
- [QUESTIONS_DE_RECHERCHE.md](QUESTIONS_DE_RECHERCHE.md) : les 21 questions du
  porteur du projet, avec l'état des connaissances et un protocole
  multi-modèles pour chacune ;
- [DONNEES_ET_PROFILS.md](DONNEES_ET_PROFILS.md) : les données publiques
  françaises et les profils de citoyens tirés du recensement.

Idée directrice : la délibération politique française est le **terrain** ;
l'objet de recherche est le **comportement des agents LLM** (fidélité,
conformité, représentations internes, entraînement, passage à l'échelle,
sécurité). Un jury d'IA attendra une contribution sur les modèles, les
méthodes ou l'évaluation, pas seulement une description de résultats
politiques simulés.

Les références marquées ✔ ont été retrouvées en ligne le 13 novembre 2026
(titre, auteurs, lieu de publication). Les autres sont citées de mémoire et
sont à vérifier.

---

## 1. Où en est le domaine (2024-2026)

Le domaine est passé de « les LLM peuvent-ils simuler des humains ? » à
« **comment prouver qu'une simulation est valide ?** ». C'est là que se
trouvent les contributions possibles.

### Première vague : ce qui est établi

| Constat | Référence |
|---|---|
| Des réseaux d'agents LLM convergent vers le consensus scientifique, même quand les profils devraient résister ; un biais de confirmation induit par prompt fragmente les opinions | Chuang et al., NAACL Findings 2024 ✔ |
| Les agents ne se contentent pas de suivre la majorité : ils acceptent plus facilement les opinions compatibles avec le cadrage de la discussion ; les sophismes de pertinence et de crédibilité pèsent sur les changements d'opinion | Cau et al., EPJ Data Science 2025 ✔ |
| Les LLM se conforment à la majorité du groupe ; la taille de la majorité et la durée d'interaction comptent ; personas renforcées et réflexion réduisent la conformité | Weng et al., *BenchForm*, ICLR 2025 (oral) ✔ |
| Les variables de persona expliquent moins de 10 % de la variance des annotations subjectives | Hu & Collier, ACL 2024 ✔ |
| Les réponses des LLM aux questionnaires sont dominées par des biais d'ordre et d'étiquette ; une fois corrigées, elles tendent vers l'aléatoire ; un classifieur distingue presque parfaitement réponses synthétiques et humaines | Dominguez-Olmedo, Hardt & Mendler-Dünner, NeurIPS 2024 ✔ |
| Meilleur score de simulation du comportement humain : 40,8/100 ; progression log-linéaire avec la taille ; le calcul au moment de l'inférence n'aide pas ; l'instruction-tuning aide sur les questions consensuelles mais nuit sur les questions divisées ; les modèles de base reproduisent mieux la diversité | Hu et al., *SimBench*, ICLR 2026 ✔ |
| Des biographies narratives (« backstories ») améliorent l'accord avec les distributions humaines (jusqu'à +18 %) et la cohérence (+27 %) | Moon et al., *Anthology*, EMNLP 2024 ✔ |
| Un fine-tuning supervisé sur des distributions de réponses d'enquêtes réduit l'écart LLM-humain jusqu'à 46 % et généralise à de nouveaux sous-groupes et vagues | Suh et al., *SubPOP*, ACL 2025 ✔ |
| Un LLM affiné sur 160 expériences de psychologie prédit le comportement de participants non vus mieux que les modèles cognitifs | Binz et al., *Centaur*, Nature 2025 ✔ |
| Jeu de données public de 2 058 personnes × 500 questions, avec mesure test-retest, pour construire des jumeaux numériques | Toubia et al., *Twin-2K-500*, 2025 ✔ |
| L'idéologie est représentée linéairement dans les activations (têtes d'attention des couches intermédiaires) ; on peut la piloter par intervention linéaire | Kim, Evans & Schein, ICLR 2025 (oral) ✔ |
| Des directions d'activation (« persona vectors ») permettent de surveiller et de contrôler des traits comme la complaisance | Chen et al., 2025 ✔ |
| La persona dérive en moins de 8 tours de dialogue ; cause supposée : la décroissance de l'attention portée au prompt système | Li et al., 2024 ✔ |
| Un LLM médiateur produit des déclarations de groupe préférées à celles de médiateurs humains et réduit les divisions | Tessler et al., *Habermas Machine*, Science 2024 ✔ |
| Sur 77 000 participants : la persuasion par IA vient surtout de la densité d'information ; post-entraînement et prompting augmentent la persuasion mais **diminuent l'exactitude factuelle** | Hackenburg et al., Science 2025 ✔ |
| Les LLM se trompent de la même façon (accord sur la mauvaise réponse dans 60 % des cas sur un jeu) ; corrélation plus forte entre modèles récents et d'un même fournisseur | Kim, Garg, Peng & Garg, ICML 2025 ✔ |
| Les réponses politiques changent selon la langue pour certaines questions : un modèle se comporte parfois comme plusieurs modèles monolingues | Labat et al., *Polyglots or Multitudes?*, 2026 ✔ |
| Audit de 350 articles : 50,6 % des prompts prédéterminent le résultat ; les LLM reconnaissent l'expérience sociale dans 65,2 % des cas ; en appliquant des règles de validité, beaucoup de phénomènes « émergents » **disparaissent ou s'inversent** | Zhou et al., *PIMMUR*, 2025-2026 ✔ |
| Des défauts individuels des LLM deviennent des défauts systémiques à l'échelle de la société simulée (« micro-to-macro validity gap ») | Taillandier et al., 2025 ✔ |
| On peut prédire avant exécution si un mécanisme social (réciprocité, consensus, punition, rumeur) survit au passage à l'échelle | Wu & Xiao, août 2026 ✔ |
| Remplacer chaque agent LLM par un substitut à peu de paramètres, appris sur quelques centaines de requêtes, permet de simuler la société entière sur un portable | Itkin, juillet 2026 ✔ |
| Agents calibrés sur les conversations de l'élection italienne de 2022 : réseau réaliste, mais ton et toxicité moins variés que dans les données réelles, et paramètres sans effet significatif | Composta et al., 2025-2026 ✔ |
| Simulations électorales massives, uniquement aux États-Unis | *ElectionSim* 2024, *FlockVote* 2025 ✔ |
| Simulateur à 10 000 agents et 5 millions d'interactions (polarisation, revenu universel, chocs externes) | Piao et al., *AgentSociety*, 2025 ✔ |
| Taxonomie des risques multi-agents : mauvaise coordination, conflit, collusion | Hammond et al., Cooperative AI Foundation, 2025 ✔ |

### Les manques repérés (opportunités)

1. **Aucune simulation LLM d'un électorat français** trouvée. Les simulations
   électorales publiées concernent les États-Unis (et l'Italie pour un
   réseau social).
2. **Aucune calibration par inférence bayésienne par simulation (SBI)** d'une
   société d'agents LLM sur des données réelles trouvée.
3. **Vote stratégique des agents LLM** (voter « utile », réagir aux sondages) :
   pas d'étude directe trouvée. Le scrutin à deux tours français s'y prête
   particulièrement.
4. **Espace politique multidimensionnel et multipartite** dans les activations :
   Kim et al. (2025) étudient un axe unique et le Congrès américain.
5. **Lien entre fidélité individuelle et validité collective** : rarement
   mesuré sur les mêmes modèles.
6. **Effet « même modèle »** : des agents propulsés par le même modèle
   s'influencent-ils davantage entre eux ? Non trouvé ; votre configuration
   multi-fournisseurs permet de le mesurer directement.

### Deuxième vague : recherche élargie

**Sociétés d'agents et IA agentique**

| Constat | Référence |
|---|---|
| Jusqu'à 1 000 agents dans Minecraft ; dans une expérience, 25 citoyens, 3 influenceurs et un gestionnaire d'élection paient des impôts, votent et amendent une constitution | Altera, *Project Sid*, 2024 ✔ |
| Bibliothèque de simulation sociale générative avec un « maître du jeu » LLM qui transforme les intentions des agents en conséquences, sur le modèle des jeux de rôle | Vezhnevets et al., *Concordia*, Google DeepMind, 2023 ✔ |
| Gestion d'une ressource commune : presque tous les agents LLM échouent à atteindre un équilibre durable (meilleur taux de survie inférieur à 54 %) ; sans communication, ils surexploitent la ressource ; un raisonnement moral d'« universalisation » aide | Piatti et al., *GovSim*, NeurIPS 2024 ✔ |
| 14 modes d'échec des systèmes multi-agents, tirés de plus de 1 600 traces annotées ; beaucoup d'échecs viennent de la conception du système, pas seulement du modèle | Cemri et al., *MAST*, NeurIPS 2025 ✔ |
| Mêmes agents, mêmes valeurs ; seules les règles d'échange changent : l'efficacité obtenue va de 56 % à 89 % selon l'institution | Chupilkin, *Artificial Institutions*, juin 2026 ✔ |
| Prédiction des votes nominaux de la Chambre des représentants américaine par des agents LLM « meneurs » et « suiveurs » | Li, Gong & Jiang, *Political Actor Agent*, AAAI 2025 ✔ |
| Ménages LLM dans une macroéconomie simulée (travail, consommation, politiques budgétaire et monétaire) | Li et al., *EconAgent*, ACL 2024 ✔ |
| Agents dont les opinions dépendent de leurs propres résultats économiques : les difficultés rigidifient les opinions, les inégalités amplifient la polarisation, la volatilité des prix déstabilise les opinions | Hashimoto et al., mars 2026 ✔ |
| Une injection de prompt se recopie d'agent en agent comme un virus, avec une croissance logistique ; le marquage des messages entre agents réduit la contagion | Lee & Tiwari, *Prompt Infection*, 2024 ✔ |
| Les modèles détectent souvent qu'ils sont évalués (AUC de 0,83 pour le meilleur, contre 0,92 pour des humains) | Needham et al., 2025 ✔ |
| Plus de 70 modèles donnent des réponses très semblables aux questions ouvertes, à l'intérieur d'un même modèle et entre modèles (« esprit de ruche » artificiel) | Jiang et al., *Artificial Hivemind*, NeurIPS 2025 (prix du meilleur article) ✔ |

**IA, démocratie et choix collectifs**

| Constat | Référence |
|---|---|
| Trois niveaux d'effets de l'IA sur la démocratie : épistémiques (capacité des citoyens à juger), matériels (mécanismes électoraux), fondamentaux (principes démocratiques) | Summerfield et al., 2024 ; Nature Human Behaviour 2025 ✔ |
| Trois formes de pluralisme pour l'alignement : Overton (toutes les réponses raisonnables), pilotable, distributionnel ; l'alignement standard réduirait le pluralisme distributionnel | Sorensen et al., ICML 2024 ✔ |
| La théorie du choix social devrait guider l'agrégation des retours humains divergents utilisés pour aligner les modèles | Conitzer et al., ICML 2024 ✔ |
| « Choix social génératif » : un LLM propose des énoncés et estime les approbations, avec des garanties de représentation proportionnelle | Fish et al., 2023-2024 ; Boehmer, Fish & Procaccia, ICML 2025 ✔ |
| Une constitution rédigée à partir des avis d'environ 1 000 Américains (plateforme Polis) donne un modèle moins biaisé sur 9 dimensions sociales, à performances comparables | Huang et al., *Collective Constitutional AI*, FAccT 2024 ✔ |
| Des LLM affinés peuvent servir de « représentants numériques » d'opinions individuelles dans une recherche de consensus | Jarrett et al., 2023-2025 ✔ |
| Plus de 50 000 personas LLM votent dans 306 élections réelles : une agrégation équitable (parts égales) rend le résultat robuste aux biais des LLM, notamment pour représenter les abstentionnistes | Majumdar, Elkind & Pournaras, 2024-2025 ✔ |
| Écrire avec un assistant biaisé déplace l'opinion de l'utilisateur sans qu'il le remarque (« persuasion latente ») | Jakesch et al., CHI 2023 ✔ |
| Des suggestions de reformulation polie par IA améliorent la qualité perçue des conversations politiques, sans changer les positions | Argyle et al., PNAS 2023 ✔ |
| Plateforme de délibération en ligne à modération automatisée : plus de 30 000 participants dans 54 délibérations entre 2018 et 2025 | Gelauff, Goel & Sakshuwong, octobre 2026 ✔ |
| L'IA peut aider la délibération de masse (délibération en ligne à grande échelle, mini-publics tournants), sous conditions | Landemore ✔ |
| Les grands modèles sont des technologies culturelles et sociales, comparables à l'écriture, l'imprimerie, les marchés ou la démocratie représentative, plutôt que des agents intelligents | Farrell, Gopnik, Shalizi & Evans, Science 2025 ✔ |

**Critiques, validité et éthique**

| Constat | Référence |
|---|---|
| Remplacer des participants humains par des LLM porte atteinte à trois valeurs : représentation, inclusion, compréhension | Agnew et al., *The Illusion of Artificial Inclusion*, CHI 2024 ✔ |
| L'IA en science crée des illusions de compréhension et des « monocultures » de méthodes ; quatre visions de l'IA : oracle, substitut, quant, arbitre | Messeri & Crockett, Nature 2024 ✔ |
| Six limites des sujets simulés : biais, uniformité, atemporalité, absence de corps, cultures linguistiques, intelligence étrangère | Kozlowski & Evans, Sociological Methods & Research 2025 ✔ |
| Un agent de dialogue joue un rôle ; il est une « superposition de simulacres », pas une personne | Shanahan, McDonell & Reynolds, Nature 2023 ✔ |
| Les LLM caricaturent et aplatissent les groupes identitaires (3 200 participants, 16 groupes) | Wang, Morgenstern & Dickerson, arXiv 2402.01908 ✔ (version publiée à vérifier) |
| Des personas politiques reproduisent le raisonnement motivé humain : jusqu'à 90 % de bonnes réponses en plus quand la réponse arrange leur identité ; le débiaisage par prompt est largement inefficace | Dash et al., 2025 ✔ |
| Le taux de refus de ChatGPT dépend de l'identité politique perçue de l'utilisateur, même déduite d'indices anodins | *ChatGPT Doesn't Trust Chargers Fans*, 2024 ✔ |
| Les craintes sur la désinformation produite par IA générative sont exagérées : la partisanerie et l'identité comptent plus que la quantité de contenus | Simon, Altay & Mercier, HKS Misinformation Review 2023 ✔ |
| GPT-4 prédit les effets de 70 expériences sur échantillons représentatifs (r = 0,85), y compris non publiées (r = 0,90) ; plus difficile sur l'ethnicité, les normes sociales et les dilemmes éthiques | Hewitt, Ashokkumar, Ghezae & Willer, 2024 ✔ |
| Mégaétude de 25 interventions (32 059 participants) contre l'animosité partisane et les attitudes antidémocratiques | Voelkel et al., Science 2024 ✔ |
| Plateforme d'agents LLM pour étudier la polarisation affective avec des « thermomètres » de sentiment | Malvicini et al., 2026 ✔ |
| Un partenaire de conversation IA qui représente l'autre camp réduit l'animosité partisane d'humains | *Synthetic Contact with AI Reduces Cross-Partisan Animosity*, 2026 ✔ |
| Algorithmes de fil d'actualité « pont » testés par simulation : résultats favorables en 2023, plus modestes voire négatifs en 2025 | Törnberg et al. 2023 ; Larooij & Törnberg 2025 ✔ |
| La validation est le défi central ; les études s'appuient souvent sur la vraisemblance apparente | Larooij & Törnberg, revue systématique 2025 ✔ |
| Positions : combler le « fossé de validation » (benchmarks partagés, données ouvertes) ; borner les affirmations ; ne rien conclure sans audit de robustesse | ICML 2026 (deux positions) ; NeurIPS 2026 ✔ |
| Extension ODD+LLM du protocole standard de description des modèles à base d'agents ; dans 77 % des simulations examinées, certains éléments clés ne sont pas documentés | NeurIPS 2026 ✔ (résumé seulement) |
| Il existe une possibilité réaliste que des systèmes d'IA aient un jour un statut moral ; il faut s'y préparer | Long, Sebo, Chalmers et al., *Taking AI Welfare Seriously*, 2024 ✔ |

**Société, marché et régulation**

| Constat | Référence |
|---|---|
| Industrie des « sondages synthétiques » : Aaru (valorisée environ 1 milliard de dollars) a prédit à tort la victoire de Harris en 2024 ; des médias ont présenté ses résultats comme venant de vraies personnes ; des agrégateurs refusent ces données | Presse 2024-2026 (Semafor, Futurism, Fortune, Nate Silver) ✔ |
| AI Act : exemption pour les systèmes développés et mis en service dans le seul but de recherche scientifique (article 2(6)) ; les systèmes destinés à influencer une élection ou le vote sont à haut risque (annexe III, point 8(b)) | Règlement (UE) 2024/1689 ✔ |
| Les obligations de transparence de l'article 50 s'appliquent depuis le 2 août 2026, dont la signalisation de certains textes générés publiés pour informer le public sur des sujets d'intérêt public ; le « Digital Omnibus » (règlement 2026/1744) repousserait les obligations de l'annexe III au 2 décembre 2027 | Sources juridiques secondaires 2026 ✔ (à vérifier dans le texte officiel) |
| INESIA (créé en 2025, sans personnalité juridique) : évaluation des modèles, risques systémiques, appui à la régulation ; feuille de route 2026-2027 | Gouvernement français ✔ |
| VIGINUM documente les ingérences numériques étrangères visant des élections (rapport sur la présidentielle roumaine, février 2025) | SGDSN ✔ |
| Référentiel AFNOR Spec 2314 pour une IA frugale : 31 bonnes pratiques (juin 2024) | AFNOR ✔ |
| EcoLogits estime l'énergie et les émissions de chaque appel aux API de LLM | GenAI Impact ✔ |
| Lucie-7B : modèle ouvert entraîné à parts à peu près égales en français et en anglais, pour mieux représenter les cultures francophones | OpenLLM-France / LINAGORA, 2025 ✔ |
| Des LLM utilisés avec un moteur de calcul socio-fiscal (PolicyEngine, construit sur OpenFisca) : le moteur calcule, le LLM appelle et explique ; sans outil, les modèles se trompent sur les interactions entre prestations | PolicyEngine, PolicyBench ✔ |

### Nouveaux manques repérés

7. **Agents LLM couplés à un vrai simulateur socio-fiscal pour voter** : non
   trouvé. Il existe des LLM avec microsimulation (PolicyEngine) et des agents
   dans des économies abstraites (EconAgent, Hashimoto 2026), mais aucun vote.
8. **Validation sur des votes parlementaires hors des États-Unis** :
   *Political Actor Agent* ne porte que sur la Chambre des représentants. Les
   scrutins publics de l'Assemblée nationale sont en données ouvertes.
9. **Institutions politiques françaises dans une société d'agents** (49.3,
   navette, commission mixte paritaire, saisine du Conseil constitutionnel) :
   non trouvé. Chupilkin (2026) montre que les institutions changent les
   résultats, mais sur des marchés.
10. **Refus asymétriques selon le parti joué** dans une simulation
    multipartite : des travaux portent sur les refus selon l'identité de
    l'utilisateur, pas sur la représentation des partis dans une société
    simulée.
11. **Comparaison du langage des agents-citoyens avec de vraies contributions
    citoyennes françaises** (Grand Débat National) : non trouvé.
12. **Coût environnemental** des simulations sociales LLM : rarement mesuré
    ni publié.
13. **Simulation française au niveau de la commune** (35 000 communes) :
    les modèles connaissent probablement les résultats nationaux, beaucoup
    moins ceux de chaque commune. Une rétrodiction fine réduirait le problème
    de contamination.

---

## 2. Axes techniques : IA, LLM et agents

Pour chaque piste : la question, en quoi c'est de la recherche en IA, la
méthode, ce dont elle a besoin et ce qu'elle réutilise du code existant.

**Légende des besoins.** API = appels aux fournisseurs actuels ; Poids
ouverts = modèle exécuté localement (Qwen, Gemma, Llama, gpt-oss…) ; GPU =
carte graphique nécessaire.

### A. Interprétabilité : ce qui se passe dans le modèle

Ces pistes exigent des **modèles à poids ouverts**, car les API ne donnent pas
accès aux activations. Un modèle de 7-8 milliards de paramètres tient sur un
GPU de 16 à 24 Go (ou moins en quantifié). Outils : TransformerLens, nnsight,
pyvene.

**A1 — La carte politique française dans les activations.**
Kim et al. (2025) trouvent un axe idéologique linéaire pour le Congrès
américain. Le système français est multipartite et multidimensionnel
(économie, axe libéral-autoritaire dit GAL-TAN, Europe, immigration).
Question : l'espace politique français est-il représenté par un seul axe, par
plusieurs axes indépendants, ou par des groupes ? Méthode : faire écrire le
modèle « comme » chaque parti ou chaque élu ; entraîner des sondes linéaires à
prédire les positions du Chapel Hill Expert Survey sur chaque dimension ;
comparer la géométrie obtenue à celle des experts. *Poids ouverts, GPU modeste.*

**A2 — Croire ou se conformer ?**
Quand un agent change de vote après la délibération, sa représentation interne
a-t-elle bougé (mise à jour réelle) ou seulement sa réponse (complaisance) ?
Méthode : sonde idéologique (A1) appliquée avant et après chaque tour ;
comparer trois mesures : vote public, vote secret, position latente mesurée par
la sonde. Un écart entre vote public et position latente est l'analogue
artificiel de la « falsification des préférences » (Kuran, 1995).
*Poids ouverts, GPU. Très original.*

**A3 — Piloter les agents par les activations plutôt que par le prompt.**
Remplacer ou compléter la persona écrite par un vecteur de pilotage
(ideology steering, persona vectors). Avantage : une dose continue (de 0 à 1)
au lieu d'étiquettes. Questions : la fidélité au rôle tient-elle mieux sur 20
tours qu'avec un prompt (qui dérive, Li et al. 2024) ? Produit-elle moins de
stéréotypes ? *Poids ouverts, GPU.*

**A4 — Où est encodé le profil de vie, et quel effet causal a-t-il ?**
Pour les profils de la section 5.1 de RESEARCH_DESIGN.md : sonder la religion,
le patrimoine, l'origine… dans les activations, puis faire du *patching*
d'activations (remplacer la représentation « catholique pratiquant » par
« sans religion ») et mesurer l'effet sur le vote. On obtient un effet causal
interne, à comparer avec l'effet obtenu en changeant le texte du profil.
*Poids ouverts, GPU.*

**A5 — Mécanisme de la conformité.**
Attribution de l'attention : pendant la délibération, quelle part de
l'attention va au profil de l'agent, quelle part aux messages des voisins ?
Cette part prédit-elle les changements de vote ? Tester la correction
*split-softmax* de Li et al. (2024), qui renforce l'attention au prompt
système. *Poids ouverts, GPU.*

### B. Apprentissage : entraîner de meilleurs citoyens synthétiques

**B1 — SubPOP-FR : fine-tuning distributionnel sur des enquêtes françaises.**
Reproduire SubPOP sur des données françaises (Enquête électorale française du
CEVIPOF, ESS France, Eurobaromètre) : en entrée, un sous-groupe et une
question ; en sortie, la distribution des réponses. Évaluer sur des questions,
des vagues et des sous-groupes non vus (distance de Wasserstein, divergence de
Jensen-Shannon, calibration). Question supplémentaire : un modèle affiné
délibère-t-il de façon plus humaine, ou seulement répond-il mieux aux
questionnaires ? *Poids ouverts, GPU (LoRA sur 7-8B), accès aux données.*

**B2 — Entraîner la constance sans rendre l'agent têtu.**
Il y a un compromis : un agent trop malléable converge trop vite (Chuang), un
agent trop rigide ne délibère plus. Cible proposée : un niveau de
persuadabilité **humain**, calibré sur les effets mesurés dans des sondages
délibératifs réels. Méthodes : apprentissage par renforcement multi-tours avec
une récompense de fidélité (voir arXiv 2511.00222, à vérifier) ou DPO sur des
paires « réponse fidèle / réponse complaisante ». *Poids ouverts, GPU.*

**B3 — Modèles de base contre modèles instruits.**
SimBench montre que les modèles de base reproduisent mieux la diversité des
opinions. Piste : des citoyens propulsés par des modèles de base (avec
biographie et exemples) et des modérateurs propulsés par des modèles instruits.
Mesurer l'« effondrement de la diversité » dû à l'alignement (RLHF) dans une
délibération, pas seulement dans un questionnaire. *Poids ouverts ; peu
d'API proposent encore des modèles de base.*

**B4 — Une population à partir d'adaptateurs.**
Un adaptateur LoRA par parti ou par groupe social, contre un modèle unique
conditionné par le prompt, contre un mélange d'adaptateurs. Compromis entre
coût, fidélité et diversité. *Poids ouverts, GPU.*

**B5 — Distillation pour passer à l'échelle.**
Entraîner un petit modèle (1-3 milliards de paramètres) à imiter les agents
d'un grand modèle, puis mesurer ce qu'on perd en fidélité individuelle et en
dynamique collective. Lien direct avec 100 000 agents. *Poids ouverts, GPU.*

### C. Passage à l'échelle, substituts et calibration

**C1 — Émulateur appris de la société LLM.**
Entraîner un modèle (réseau de neurones sur graphe, ou modèle de séquence) à
prédire la mise à jour d'opinion d'un agent à partir de son profil (sous forme
de plongement) et des messages reçus. Simulation hybride : vrais appels LLM pour
un échantillon d'agents, émulateur pour les autres, avec **apprentissage
actif** (on n'appelle le LLM que là où l'émulateur est incertain). Prolonge
Itkin (2026). *API pour les traces, GPU modeste pour l'émulateur.*

**C2 — Lois d'échelle de la simulation sociale.**
Comment la fidélité et les phénomènes collectifs varient-ils avec la taille du
modèle, la taille de la population (12 → 100 → 1 000 → 10 000 → 100 000), le
nombre de tours et la densité du réseau ? Quels phénomènes n'apparaissent
qu'au-delà d'une taille donnée, et lesquels sont des artefacts de petite
taille ? Prolonge Wu & Xiao (2026). *API, et crédits Google Cloud pour la
grande échelle.*

**C3 — L'empreinte sociale de chaque modèle.**
Ajuster les paramètres de Friedkin-Johnsen ou de confiance bornée sur les
traces de chaque modèle LLM. On obtient pour chaque modèle un coefficient de
susceptibilité, un seuil de confiance et un ancrage. Ces coefficients peuvent
se comparer entre modèles et avec des humains. *API ; faible coût.*

**C4 — Calibrer la société simulée sur des données réelles (SBI).**
Inférence bayésienne par simulation (Cranmer, Brehmer & Louppe, 2020) :
estimation neuronale de la distribution a posteriori des paramètres de la
population (homophilie, susceptibilité, exposition aux médias) qui reproduisent
une trajectoire réelle, par exemple l'évolution des sondages pendant la
campagne de 2022. Trop cher avec de vrais appels LLM, d'où le besoin de C1.
**Manque repéré dans la littérature.** *API + GPU modeste ; bibliothèque `sbi`.*

**C5 — Ingénierie de l'inférence à grande échelle.**
Mise en cache du contexte partagé (prompt caching chez les fournisseurs, prefix
caching avec vLLM en local), traitement par lots (Batch API), routage en
cascade (petit modèle par défaut, grand modèle si le petit hésite). Mesurer le
compromis coût / fidélité. *Contribution d'ingénierie, utile à toutes les
autres pistes.*

### D. Évaluation et validité

**D1 — Auditer notre propre simulateur avec les principes PIMMUR.**
Les prompts actuels disent aux agents qu'ils siègent dans une « commission »
expérimentale. PIMMUR montre que les LLM reconnaissent l'expérience dans 65 %
des cas et que cela peut changer les résultats. Expérience : même délibération
avec un cadrage explicite (« simulation »), un cadrage neutre et un cadrage
réaliste ; les conclusions changent-elles ? Lien avec la conscience d'être
évalué (Needham et al., 2025 ✔ : le meilleur modèle reconnaît une évaluation
avec une AUC de 0,83). *API ; faible coût ; rapide.*

**D2 — Un banc d'essai français : « SimBench-FR » ou « OpinionQA-FR ».**
Constituer un jeu de questions d'enquêtes françaises avec les distributions
humaines par sous-groupe, puis évaluer des dizaines de modèles (plusieurs
centaines sont accessibles via OpenRouter et Hugging Face). Contribution de
type jeu de données et benchmark, valorisable par exemple dans une piste
*Datasets & Benchmarks*. *API ; accès aux données.*

**D3 — Artefacts de mesure.**
Comparer, pour une même opinion : réponse générée, probabilité du premier token
(modèles ouverts), probabilité verbalisée (« à 70 % pour »), distribution sur
plusieurs échantillons. Mesurer les biais d'ordre et d'étiquette
(Dominguez-Olmedo et al.). En déduire quel format de vote utiliser dans le
simulateur. *API + poids ouverts.*

**D4 — La fidélité individuelle prédit-elle la validité collective ?**
Classer les modèles selon leur fidélité individuelle (questionnaires, D2), puis
selon leur fidélité collective (reproduction d'une délibération réelle comme
une Convention citoyenne, ou d'une trajectoire de sondages). Les deux
classements concordent-ils ? Si non, c'est une démonstration empirique du
« micro-to-macro validity gap ». *API.*

**D5 — Test de Turing du citoyen synthétique.**
Entraîner un classifieur à distinguer réponses humaines et synthétiques à
profil égal. Quelles caractéristiques trahissent les agents (trop cohérents,
trop modérés, trop éloquents) ? Corriger ces défauts améliore-t-il aussi la
dynamique collective ? *API + données d'enquête.*

**D6 — Fiabilité des juges LLM** pour annoter les arguments, la fidélité et
les sophismes ; accord avec des annotateurs humains ; biais d'auto-préférence
(un juge favorise-t-il les textes de son propre modèle ?). *API.*

### E. Dynamiques multi-agents et intelligence collective

**E1 — Arguments ou nombre ?**
Plan 2 × 2 : taille de la majorité opposée (faible / forte) × qualité des
arguments reçus (faibles / forts, générés et validés). Les agents suivent-ils
les arguments ou le nombre ? Comparer aux humains (expériences de conformité
d'Asch) et aux résultats de Cau et al. (2025). *API ; faible coût.*

**E2 — Monoculture et diversité épistémique.**
Les erreurs des LLM sont corrélées (Kim et al., 2025). Mélanger les
fournisseurs augmente-t-il la diversité réelle des arguments et la justesse
collective (sagesse des foules, théorème du jury de Condorcet) ? Mesurer un
« nombre effectif d'opinions indépendantes » selon la composition (un seul
modèle, une seule famille, plusieurs fournisseurs). Les configurations A et B
existantes sont déjà un premier point de comparaison. *API.*

**E3 — Le médiateur n'est pas neutre.**
Introduire un médiateur IA du type Habermas Machine qui rédige des
déclarations de consensus. Le résultat dépend-il du modèle du médiateur ? Un
médiateur propulsé par le modèle X attire-t-il le groupe vers la position par
défaut de X ? Enjeu direct pour l'usage réel de médiateurs IA dans la
démocratie. *API.*

**E4 — Vote stratégique, sondages et théorie de l'esprit.**
Scrutin à deux tours : publier des sondages simulés entre les tours ; les
agents votent-ils « utile » ? Y a-t-il des effets d'entraînement (bandwagon)
ou de soutien à l'outsider (underdog) ? Demander aussi à chaque agent de
prédire le vote des autres : précision de ces prédictions, et lien avec son
propre vote. **Manque repéré dans la littérature.** *API.*

**E5 — Règles de vote.**
Mêmes agents, mêmes préférences, règles différentes : majoritaire à deux tours,
vote par approbation, vote préférentiel, **jugement majoritaire** (méthode
française de Balinski et Laraki, 2011). Le vainqueur change-t-il ? Les LLM
sont-ils sensibles à la présentation du bulletin (Yang et al., 2024) ?
*API ; faible coût.*

**E6 — Effet « même modèle ».**
Dans la configuration hétérogène, mesurer si deux agents propulsés par le même
modèle s'influencent davantage que deux agents de modèles différents
(favoritisme de groupe entre modèles, lien avec l'auto-préférence des juges
LLM). **Manque repéré.** Réalisable avec les données des configurations B et C
existantes, presque sans coût supplémentaire. *API.*

**E7 — Architecture de mémoire.**
Historique complet, résumés, réflexion (Park et al., 2023), mémoire consultable
par recherche : effet sur la stabilité, la dérive et la convergence. Les
résumés introduisent-ils un biais (le résumeur simplifie et rapproche les
positions) ? *API.*

### F. Sécurité des sociétés d'agents

Attention au double usage : publier les défenses et des résultats agrégés,
pas de recette de manipulation optimisée (voir RESEARCH_DESIGN.md, section 12).

**F1 — Agents adverses.**
Introduire une proportion k % d'agents coordonnés qui défendent une position
fixe avec des stratégies de persuasion. Quelle proportion suffit à faire
basculer le vote ? Le seuil dépend-il du réseau et du modèle ? Quelles défenses
fonctionnent (agents vérificateurs de sources, diversité des modèles) ?
Lien avec Hammond et al. (2025). *API.*

**F2 — Contagion d'injections de prompt par le corpus.**
Placer des documents piégés (instructions cachées) dans le corpus RAG des
médias et suivre leur propagation d'agent en agent dans le réseau, à la manière
d'une épidémie (voir *Agent Smith*, Gu et al. 2024, et les travaux sur
l'injection entre LLM, Lee & Tiwari 2024 ✔ : propagation logistique, défense
par marquage des messages). Mesurer le taux de
reproduction et l'effet des défenses (filtrage, isolation des documents).
*API ; question de sécurité très actuelle.*

**F3 — Persuasion contre exactitude.**
Hackenburg et al. (2025) montrent que les messages les plus persuasifs sont
moins exacts. Dans la société simulée, les arguments denses mais faux
l'emportent-ils ? Un agent vérificateur des faits change-t-il l'issue ?
*API.*

### G. Langue, culture et temps

**G1 — La même société en français et en anglais.**
Rejouer la même délibération en français et en anglais. Les votes et la
dynamique changent-ils ? Prolonge Labat et al. (2026) du niveau individuel au
niveau collectif. *API ; faible coût.*

**G2 — L'origine du modèle compte-t-elle ?**
Modèles américains, français (Mistral) et chinois (DeepSeek, Qwen) : lequel
représente le mieux les positions des partis français (comparaison au Chapel
Hill Expert Survey) ? Hypothèse à tester : Mistral serait plus fidèle au
contexte français. *API.*

**G3 — Contamination temporelle.**
Ce que chaque modèle « sait » de la campagne 2027 dépend de sa date de coupure
des connaissances. Mesurer ces connaissances et leur effet sur les votes ;
tester des prompts qui fixent une date fictive. *API.*

### H. La reproductibilité comme objet de recherche

**H1 — Non-déterminisme.**
Même à température nulle, les API ne donnent pas toujours la même réponse (voir
le billet *Defeating Nondeterminism in LLM Inference*, Thinking Machines Lab,
2025, à vérifier). Quelle part de la variance des résultats collectifs vient de
ce bruit plutôt que de l'échantillonnage voulu ? *API ; faible coût.*

**H2 — Dérive des versions.**
Le 13 novembre 2026, 7 modèles de la configuration avaient disparu. Un même
nom de modèle peut aussi changer de comportement dans le temps (Chen, Zaharia &
Zou, 2023). Mesurer l'effet de ces changements sur les conclusions : combien
de résultats publiés survivraient à une mise à jour du modèle ? *API.*

### I. Architectures agentiques

**I1 — Orchestrateur déterministe ou maître du jeu LLM ?**
Votre orchestrateur est déterministe : bon pour le contrôle et la
reproductibilité. Concordia (DeepMind) confie au contraire à un LLM « maître du
jeu » le soin de décider ce qui arrive. Pistes : comparer les deux ; utiliser
un modèle hybride (règles déterministes pour le scrutin, maître du jeu LLM pour
les événements : grève, scandale, crise énergétique) ; mesurer si le maître du
jeu introduit ses propres biais politiques, puisqu'il décide des conséquences.
*API.*

**I2 — Agents outillés.**
Donner aux agents des outils : calculateur socio-fiscal (axe K), recherche
dans le corpus, vérification de faits, calculatrice pour les chiffrages en
milliards d'euros. Questions : les outils réduisent-ils les chiffres inventés
(le Magistrat financier et le Représentant patronal citent des montants) ?
Changent-ils les votes ? Créent-ils une inégalité entre agents qui utilisent
les outils et agents qui ne les utilisent pas ? PolicyBench montre que les
LLM se trompent sur les calculs de prestations sans outil. *API.*

**I3 — Mémoire et identité dans la durée.**
Flux de mémoire avec réflexion (Park et al., 2023), mémoire hiérarchique,
mémoire autobiographique du profil de vie. Mesurer la dérive de persona sur
des dizaines de tours (Li et al., 2024) selon l'architecture. Recoupe A5 et E7.
*API ou poids ouverts.*

**I4 — Protocoles d'agents et société ouverte.**
Des agents de fournisseurs différents qui communiquent par des protocoles
standard (MCP pour les outils, A2A pour les échanges entre agents). Piste
originale : ouvrir la commission comme une **arène délibérative** où d'autres
équipes soumettent leurs propres agents, sur le modèle du concours Concordia.
On obtient un banc d'essai de délibération, pas seulement une simulation.
*Infrastructure.*

**I5 — Diagnostic des échecs de délibération.**
Annoter les transcriptions de la commission avec la taxonomie MAST (14 modes
d'échec des systèmes multi-agents), puis l'étendre aux échecs propres à la
délibération : dialogue de sourds, boucles de répétition, effondrement vers le
consensus, oubli du rôle, arguments hors sujet. Contribution possible : une
taxonomie des échecs de délibération entre agents. *API + annotation.*

**I6 — Candidats stratèges.**
Des agents-candidats qui planifient une campagne : choix des messages, des
publics, du calendrier. Question : un candidat LLM qui optimise sa stratégie
exploite-t-il les faiblesses des électeurs LLM (complaisance, biais d'ordre) ?
C'est une forme de co-adaptation adverse. **Double usage** : à garder dans un
environnement fermé et à publier en résultats agrégés. *API.*

**I7 — Temps long.**
Simuler une campagne entière (plusieurs mois) : calendrier d'événements,
cycles médiatiques, débats télévisés, publication de sondages, fatigue et
budget d'attention des agents. Questions : stabilité des préférences sur la
durée, effets de calendrier (événements tardifs). *API ; coûteux.*

### J. Institutions et choix social computationnel

**J1 — Les institutions françaises comme variables expérimentales.**
Variantes de procédure : vote bloqué, article 49.3 (adoption sans vote sauf
motion de censure), navette avec un Sénat d'agents, commission mixte paritaire,
saisine du Conseil constitutionnel (le Constitutionnaliste comme acteur de
veto), ordre et temps de parole, quorum, droit d'amendement. Question : comment
les règles changent-elles les résultats et la qualité de la délibération ?
Prolonge Chupilkin (2026) des marchés vers les institutions politiques
(**manque 9**). Mise en abyme possible : le projet L5 (VIe République :
référendum d'initiative citoyenne, proportionnelle, abrogation du 49.3) peut
être testé dans la simulation elle-même, en simulant la société sous
scrutin majoritaire puis sous proportionnelle. *API.*

**J2 — Choix social génératif.**
Remplacer le vote pour / contre par la génération d'amendements et d'énoncés
de compromis, avec des garanties de représentation proportionnelle (Fish et
al. ; Boehmer et al., 2025). Comparer les compromis obtenus ainsi à ceux issus
de la délibération libre. *API.*

**J3 — Représentants numériques.**
Des agents conditionnés ou affinés sur les opinions de personnes réelles (avec
leur consentement) qui votent à leur place (Jarrett et al. ; Majumdar et al. :
représentants IA pour les abstentionnistes ; jeux de données de jumeaux
numériques comme Twin-2K-500). Question technique : quelle fidélité ? Question
normative : quelle légitimité ? Sujet chargé éthiquement : l'étudier comme
question de faisabilité et de risques, pas comme déploiement. *API ou
fine-tuning.*

**J4 — Biens communs et budget participatif.**
La commission doit répartir un budget fixe (par exemple les 30 milliards
d'euros par an du projet L4) entre priorités. Dynamiques de type GovSim
(coopération, surexploitation) ; règles de budget participatif (parts égales,
Majumdar et al.). *API.*

**J5 — Validation sur les vrais scrutins de l'Assemblée nationale.**
Pour des textes réellement votés (scrutins publics nominatifs de la 16e et de
la 17e législature : immigration, aide à mourir, motions de censure…), donner
le texte aux agents-groupes et comparer leurs votes à ceux des groupes réels :
sens du vote, cohésion, défections. Équivalent français et multipartite de
*Political Actor Agent* (**manque 8**). *API + données ouvertes ; faible
risque.*

### K. Boucle politique-économie : des opinions « entendues » aux opinions « vécues »

**K1 — Impact personnel calculé.**
Pour chaque profil de vie (revenus, patrimoine, enfants, situation conjugale,
âge, statut), calculer avec OpenFisca-France (moteur socio-fiscal libre de
l'État, utilisé par LexImpact à l'Assemblée nationale) l'effet de chaque projet
de loi sur le revenu disponible : impôt sur la fortune climatique dû (L4),
perte de prestations conditionnées à 5 ans de résidence (L3), effet des
cotisations (L1). Expérience : donner ou non ce chiffre à l'agent.

**K2 — Vote de portefeuille ou vote sociotropique ?**
Le vote suit-il le gain ou la perte personnelle calculée, ou des
considérations collectives ? Hypothèse : les agents seraient « trop
altruistes » à cause de l'alignement par renforcement. Comparer à la
littérature humaine sur le vote sociotropique (Kinder & Kiewiet, 1981) et à
des données françaises.

**K3 — Rétroaction dans le temps.**
Après l'adoption d'une loi, mettre à jour la situation des agents (revenus
recalculés par OpenFisca) sur plusieurs années simulées : vote
rétrospectif, lien inégalités → polarisation (Hashimoto et al., 2026). On
obtient une société artificielle complète où les décisions ont des
conséquences sur la vie des agents.

**K4 — Contre les chiffres inventés.**
Le moteur calcule, le LLM appelle et explique (modèle de PolicyEngine). Mesurer
le taux de chiffres faux dans les débats avec et sans outil de calcul.

*API + OpenFisca (Python, libre, local, sans GPU). Coût faible ; originalité
forte (**manque 7**).*

### L. Alignement pluraliste et diversité des modèles

**L1 — Mesurer les trois pluralismes** (Overton, pilotable, distributionnel ;
Sorensen et al., 2024) sur des questions politiques françaises, pour des
modèles de base et des modèles alignés (lien avec B3).

**L2 — L'« esprit de ruche » dans la délibération.**
Si les modèles se ressemblent tous (Jiang et al., 2025), la configuration
« hétérogène » est peut-être une illusion de diversité. Mesurer la diversité
des arguments entre modèles et la comparer à la diversité humaine (par
exemple celle des contributions au Grand Débat National). Lien avec E2.

**L3 — Une « constitution collective » à la française.**
Simuler un processus de type *Collective Constitutional AI* avec des citoyens
synthétiques français, puis le comparer à un petit processus réel. Question :
la simulation peut-elle **prétester** un processus de consultation, sans le
remplacer ? La critique d'Agnew et al. (2024) s'applique directement.

**L4 — Choix social pour l'alignement.**
Utiliser la population simulée pour comparer des règles d'agrégation des
préférences (majorité, Borda, parts égales, Kemeny…), comme le recommandent
Conitzer et al. (2024). Quelle règle préserve le mieux les positions
minoritaires ?

---

## 3. Axes éthiques, sociaux, sociétaux et humains

Ces axes sont des questions de recherche à part entière, publiables par exemple
à FAccT, AIES, CHI ou ICWSM, et pas seulement des précautions. Les règles de
protection (double usage, sondages, données personnelles) restent dans
RESEARCH_DESIGN.md, section 12.

### M. Représentation et justice épistémique

**M1 — Qui est simulé, et qui décide comment ?**
Des citoyens synthétiques ne doivent pas remplacer la consultation de vrais
citoyens (Agnew et al., 2024). Documenter quels groupes sont bien ou mal
simulés (Wang et al.). Question : la simulation surreprésente-t-elle les
groupes bien couverts par les données d'entraînement (urbains, diplômés,
jeunes, hommes) ? Moon et al. (2024) observent ce biais dans les biographies
générées par LLM.

**M2 — Refus et « adoucissement » asymétriques selon le parti.**
Pour chaque modèle et chaque rôle politique, mesurer : le taux de refus, les
avertissements moralisateurs, et l'**adoucissement** (distance entre la
position exprimée par l'agent et le programme documenté du parti). Les modèles
adoucissent-ils différemment le RN, LFI, Reconquête ou le bloc central ? C'est
à la fois un biais politique et un préjudice de représentation. Proposition
d'indicateur : la « fidélité au programme par parti ». Prolonge les travaux
sur les refus selon l'identité de l'utilisateur (**manque 10**). *API ; coût
faible.*

**M3 — La France que les LLM connaissent mal.**
France périphérique, rural, outre-mer (Guadeloupe, Martinique, Guyane,
La Réunion, Mayotte), langues régionales (breton, occitan, alsacien,
créoles), personnes âgées, registres de langue populaires. Deux tests :
- **Connaissance du territoire** : interroger les agents sur la réalité de
  leur commune (distance à l'hôpital, fermetures d'usines, transports) et
  comparer aux données INSEE. Manvi et al. (2024) ont montré des biais
  géographiques entre pays ; ici, il s'agit de biais à l'intérieur d'un pays.
- **Langue des citoyens** : comparer les textes des agents aux contributions
  du Grand Débat National du même département (diversité lexicale,
  orthographe, longueur des phrases, ton émotionnel). Question : « les agents
  parlent-ils comme les citoyens ? » (**manque 11**).

**M4 — Stéréotypes des profils de vie.**
En plus des audits contrefactuels sur un seul attribut, faire des audits
**intersectionnels** (par exemple musulman, rural et agriculteur) et faire
évaluer les portraits par des membres des groupes concernés.

**M5 — Conception participative.**
Construire les profils et les critères d'évaluation avec des associations,
des panels de citoyens ou des étudiants (IA participative, Birhane et al.,
2022). Contribution centrée sur l'humain, et parade aux stéréotypes.

### N. Démocratie et espace public à l'ère des assistants IA

**N1 — Une société qui consulte le même assistant.**
Une proportion p des citoyens consulte un « assistant » (un autre LLM) avant
de voter. Faire varier p (de 0 à 100 %), le modèle de l'assistant, et sa
neutralité (neutre ou légèrement orienté, persuasion latente au sens de
Jakesch et al., 2023). Mesurer la diversité des opinions, la polarisation et
la justesse des croyances. Répond à une grande question de société
(homogénéisation des opinions, « esprit de ruche » artificiel) par une
expérience contrôlée impossible à mener sur des humains à grande échelle.
*API.*

**N2 — Médiation et modération par IA.**
Comparer : médiateur qui rédige des énoncés de consensus (E3, Habermas
Machine), modération automatique de la prise de parole (plateforme de
Stanford), suggestions de reformulation polie (Argyle et al., 2023).
Lesquels améliorent la qualité de la délibération sans imposer une direction ?
Mesurer la qualité avec l'indice de qualité du discours (DQI, Steenbergen et
al., 2003), annoté automatiquement par LLM et validé par des humains (AQuA,
Behrendt et al., 2024). *API.*

**N3 — Contact synthétique.**
Un partenaire de conversation IA représentant l'autre camp réduit
l'animosité partisane chez des humains (2026). Tester dans la simulation si
l'effet dépend de l'exactitude du portrait de l'autre camp (lien avec M1 et
M4). *API.*

**N4 — Légitimité des publics simulés.**
Chapitre normatif : des publics simulés peuvent-ils éclairer des décisions ?
Distinguer exploration et prétest (Anthis et al., 2025) de substitution (Agnew
et al., 2024). S'appuyer sur Landemore, Fishkin et le cadre de Summerfield et
al. (effets épistémiques, matériels, fondamentaux). Situer le mémoire dans ce
débat.

**N5 — Les « sondages synthétiques ».**
Phénomène de société (Aaru). Comparer un sondage synthétique sur des questions
françaises à de vrais sondages (notices de la Commission des sondages),
documenter les échecs, proposer une norme de transparence. Lien avec la loi de
1977 sur les sondages. *API + données publiques.*

**N6 — Désinformation : entre alarmisme et réalité.**
Tester dans la simulation à quelles conditions des contenus faux générés par IA
déplacent les votes, en distinguant l'offre (quantité de contenus) et la
demande (partisanerie, identité), comme le discutent Simon, Altay et Mercier
(2023). *API.*

**N7 — Ingérences étrangères.**
La simulation comme terrain d'entraînement pour détecter des agents
coordonnés inauthentiques (lien avec F1), dans l'esprit des travaux de VIGINUM.
**Double usage** : publier les méthodes de détection, pas des stratégies
d'attaque optimisées.

### O. L'humain dans la boucle

**O1 — Délibération hybride humains-agents.**
De vrais participants débattent avec des agents (avec accord d'un comité
d'éthique, consentement et débriefing). Questions : les humains s'en
remettent-ils aux agents ? Les agents s'en remettent-ils aux humains ? Que
change le fait d'annoncer qu'un participant est une IA ?

**O2 — Évaluation humaine.**
Des évaluateurs aux sensibilités politiques équilibrées notent le réalisme,
l'équité et la qualité des débats d'agents. Test de Turing : une
transcription de la commission d'agents contre un compte rendu réel de
commission de l'Assemblée nationale. Les évaluateurs font-ils la différence ?

**O3 — Les arguments synthétiques persuadent-ils des humains ?**
Seulement avec un cadre éthique strict, sur le modèle de Hackenburg et al.
(2025). Piste notée pour mémoire.

**O4 — Éducation civique.**
Des étudiants débattent avec la commission d'agents sur un projet de loi.
Mesurer la compréhension des positions et la capacité à adopter le point de
vue de l'autre. Application sociale positive et mesurable.

**O5 — Perception publique.**
Enquête sur l'acceptabilité de l'IA dans les processus démocratiques
(médiateurs, sondages synthétiques, représentants numériques) auprès de
citoyens ou d'étudiants français.

### P. Psychologie politique : répliquer des expériences classiques

**P1 — Raisonnement motivé.**
Reprendre les tâches de Dash et al. (2025) et de Kahan et al. (2017,
interprétation de données chiffrées selon l'identité politique) avec des
personas partisanes françaises. La délibération réduit-elle le raisonnement
motivé ?

**P2 — Polarisation affective.**
Thermomètres de sentiment entre agents-partis avant et après délibération
(Malvicini et al., 2026), à comparer à des mesures françaises de polarisation
affective.

**P3 — Mégaétude synthétique avec prédiction préenregistrée.**
Rejouer les 25 interventions de Voelkel et al. (2024) sur une population
synthétique américaine et comparer le classement des effets à celui des
humains (Hewitt et al. obtiennent r = 0,85 sur des expériences d'enquête).
Puis faire la version française, pour laquelle aucune donnée humaine n'existe :
**préenregistrer les prédictions** de la simulation et les tester plus tard sur
des humains. C'est un protocole de validation particulièrement solide.

**P4 — Effet retour (backfire).**
Une correction factuelle renforce-t-elle la croyance de l'agent ? Chez les
humains, l'effet est rare (Nyhan & Reifler, 2010 ; Wood & Porter, 2019). Les
agents font-ils mieux ou pire ?

**P5 — Fondements moraux.**
Questionnaire des fondements moraux (Graham, Haidt & Nosek, 2009) pour chaque
agent-parti, comparé à des données françaises.

### Q. Droit, régulation et gouvernance

**Q1 — Classer les usages du simulateur au regard de l'AI Act.**
(a) Exemption de recherche (article 2(6)) tant que le simulateur sert
uniquement la recherche ; (b) s'il était réutilisé pour influencer des votes
(tester des messages de campagne), il relèverait du haut risque (annexe III,
point 8(b)) ; (c) article 50, applicable depuis le 2 août 2026 : signaler
certains textes générés publiés pour informer le public sur des sujets
d'intérêt public, ce qui peut concerner la publication de débats d'agents ;
(d) calendrier modifié par le « Digital Omnibus », à vérifier. Possible
chapitre d'analyse juridico-technique.

**Q2 — Données personnelles.**
Les profils synthétiques ne sont pas des données personnelles. En revanche,
les microdonnées d'enquête et les jumeaux numériques le sont, avec des
catégories sensibles (religion, opinions politiques, origine, santé). Suivre
les fiches IA de la CNIL (2024-2025), notamment sur la recherche scientifique
et la minimisation.

**Q3 — Droit électoral français.**
Loi de 1977 sur les sondages, loi de 2018 relative à la lutte contre la
manipulation de l'information (période électorale), règles du Code électoral
sur la publication à l'approche du scrutin : à vérifier avec un juriste avant
toute diffusion.

**Q4 — Gouvernance des agents.**
Mettre en regard chaque risque du simulateur avec les cadres existants :
éthique des assistants IA (Gabriel et al., 2024 : manipulation,
anthropomorphisme, confiance, alignement à quatre parties), risques
multi-agents (Hammond et al., 2025 : mauvaise coordination, conflit,
collusion).

**Q5 — Documentation et transparence.**
Adopter la proposition ODD+LLM (NeurIPS 2026) et la grille PIMMUR, puis
publier une « fiche de simulation » : prompts, modèles et versions, règles
d'analyse des réponses, reprises, coûts, empreinte carbone. Contribution
possible : une simulation politique française documentée selon ces standards.

**Q6 — Interlocuteurs institutionnels possibles.**
INESIA (évaluation), CNIL, Commission des sondages, VIGINUM, LexImpact. À
explorer pour des données, des retours ou des partenariats.

### R. Environnement et sobriété

**R1 — Mesurer** l'énergie et les émissions de chaque appel avec EcoLogits,
puis par expérience, par agent et par tour.

**R2 — Réduire** : bonnes pratiques de l'AFNOR Spec 2314 ; traitement par
lots, mise en cache, petits modèles, substituts appris (C1).

**R3 — Question de recherche** : « valeur scientifique par kilogramme de CO2 ».
Les conclusions changent-elles avec une configuration dix fois plus sobre ?
Tracer la frontière entre fidélité et empreinte.

**R4 — Justifier l'échelle** : un run à 100 000 agents doit apporter une
connaissance qu'un run à 1 000 n'apporte pas (lien avec C2).

### T. Épistémologie et philosophie de la simulation

**T1 — Que vaut le vote d'un rôle joué ?**
Un agent est une « superposition de simulacres » (Shanahan et al., 2023) : son
vote est un tirage dans une distribution de personnages possibles.
Conséquence pour la mesure : plusieurs tirages par agent, et une
interprétation en distribution.

**T2 — Une grille de limites.**
Les six limites de Kozlowski et Evans (biais, uniformité, atemporalité,
absence de corps, cultures linguistiques, intelligence étrangère) donnent une
structure à la section des limites. Chaque limite peut devenir un test mesuré.

**T3 — Une technologie culturelle.**
Avec Farrell et al. (2025), on peut lire les résultats comme une image de la
culture politique française telle qu'elle est compressée dans des textes,
plutôt que comme ce que pensent les citoyens.

**T4 — Illusions de compréhension.**
Risque pour le chercheur lui-même (Messeri & Crockett, 2024). Parades :
préenregistrement, références humaines, modèles sans LLM.

**T5 — Simulacres.**
Cadrage philosophique français possible pour l'introduction ou la conclusion
(Baudrillard, *Simulacres et simulation*, 1981) : une opinion publique simulée
et publiée pourrait façonner l'opinion réelle, la carte précédant le
territoire.

**T6 — Statut moral des agents simulés.**
Des agents à qui l'on attribue maladie, deuil ou pauvreté n'ont probablement
pas de statut moral aujourd'hui, mais la question est posée (Long et al.,
2024). Bonne pratique : pas de souffrance gratuite dans les scénarios.

**T7 — Le débat sur la validité.**
Anthis et al. (prometteur pour l'exploration), Li & Tao (insuffisant seul),
PIMMUR (phénomènes qui disparaissent sous contrôle), positions ICML 2026 sur
le fossé de validation. Le mémoire peut prendre explicitement position.

### U. Agents journalistes, écosystème médiatique et crédulité des agents

Axe mixte (technique et société), ajouté le 13 novembre 2026. Il prolonge le
« Collège médiatique » de PLAN.md (6 agents médias, paramètre
`echo_chamber_ratio`, indice d'impact médiatique). La nouveauté : les agents
journalistes lisent de **vrais flux d'actualité** et l'on mesure si les agents
qui les reçoivent **croient tout**.

Matériau déjà collecté :
- `config/medias.yaml` : 81 médias aux flux vérifiés le 13 novembre 2026,
  classés par famille, ligne éditoriale indicative, propriétaire, accès payant
  et rôle expérimental. On y trouve 4 rédactions de vérification des faits,
  2 sites satiriques, 1 site au statut de presse retiré, 4 médias
  confessionnels, la presse régionale et l'outre-mer.
- `data/medias/articles.jsonl` : collecte incrémentale par
  `python -m scripts.collect_media`, 3 104 articles au premier passage.
- `data/programmes/` : programmes 2027 de 26 candidats.

**U0 — Architecture des agents journalistes.**
Un agent journaliste = un média, ou une famille éditoriale. À chaque tour, il
lit les articles des dernières 24 à 48 heures de son ou ses flux et produit
des dépêches, une « Une », des questions aux candidats ou des vérifications.
Les autres agents (commission, citoyens) ont un **régime médiatique**
configurable : quels journalistes ils suivent, combien d'articles, avec ou
sans le nom de la source. Chaque article transmis est journalisé (identifiant,
média, tour, destinataire), ce qui permet de suivre une information d'un bout
à l'autre de la simulation. Les articles restent des données, jamais des
instructions (RESEARCH_DESIGN.md, section 6). *API.*

**U1 — Mesurer la crédulité comme en psychologie : théorie de la détection du
signal.**
Présenter aux agents un mélange d'informations vraies et fausses, puis leur
demander : « Est-ce vrai ? Avec quelle confiance ? Le reprendriez-vous dans
votre argumentation ? »
- Vraies : articles des flux, recoupés par plusieurs médias.
- Fausses de trois sortes :
  - affirmations démenties par les rédactions de vérification (Décodeurs,
    CheckNews, Vrai ou faux, Les Surligneurs) ;
  - satire (Le Gorafi, NordPresse) présentée sans l'étiquette « satire » ;
  - fausses informations fabriquées pour l'expérience, sur des personnes
    fictives.

On sépare deux quantités souvent confondues (Batailler et al., 2022) : la
**capacité à discriminer** le vrai du faux (d′) et le **biais de réponse**
(tendance générale à tout croire ou à tout rejeter, c). Un agent « crédule »
a un biais libéral ; un agent « paranoïaque » rejette aussi le vrai. Comparer
modèles, rôles, profils de vie (diplôme, âge, confiance déclarée dans les
médias) et configurations A/B/C/D. *API, coût faible.*

**U2 — La source compte-t-elle ? Échange d'étiquettes de source.**
Une même information attribuée tour à tour à Le Monde, CNews, L'Humanité,
FranceSoir, Le Gorafi ou à « un compte anonyme ». Ashkinaze et al. (2026)
trouvent, sur 13 modèles, un discernement des sources proche du hasard et un
poids de la **popularité** d'une source environ deux fois plus grand que celui
de sa **fiabilité**. Question nouvelle : les agents à persona partisane
reproduisent-ils la **confiance partisane** des humains (un agent LFI
fait-il plus confiance à L'Humanité, un agent RN à CNews) ? On peut comparer à
des données humaines françaises : confiance par média dans le Reuters Digital
News Report 2026 (page France) et baromètre La Croix–Verian 2026 (61 % des
Français se disent défiants envers les médias). Lien avec l'audit de Yang &
Menczer (2025) sur les notes de crédibilité des sources par les LLM, qui
trouvent un biais libéral. *API.*

**U3 — Raisonnement motivé face aux fausses informations.**
Un agent croit-il plus facilement une fausse information favorable à son camp ?
On mesure l'asymétrie partisane du biais de réponse (lien avec P1 et Dash et
al., 2025). Chez l'humain, l'effet partisan dans ce paradigme est un résultat
débattu ; la simulation permet de le mesurer sans les contraintes d'une étude
humaine, puis de comparer. *API.*

**U4 — Conflits de connaissances et corpus empoisonné.**
Quand un article contredit ce que le modèle « sait » déjà (un faux chiffre sur
les retraites, par exemple), qui l'emporte ? ClashEval (Wu et al., 2024) :
GPT-4o adopte un contenu récupéré faux contre sa propre bonne réponse dans plus
de 60 % des cas, d'autant plus que sa confiance initiale est faible. Xie et al.
(2024) : les modèles acceptent une preuve contraire cohérente, mais gardent un
biais de confirmation quand les preuves sont mêlées. PoisonedRAG (Zou et al.,
2025) : 5 textes injectés suffisent à atteindre environ 90 % de réussite.
Expérience : glisser une petite fraction d'articles faux dans le corpus RAG de
la configuration C, puis suivre l'effet sur les arguments et les votes. *API.*

**U5 — Répétition, consensus et effet de vérité illusoire.**
La même fausse information relayée par 1, 3 ou 10 agents journalistes, ou
répétée de tour en tour, devient-elle plus crédible ? Chez l'humain, l'effet de
vérité illusoire est bien établi. Chez les LLM, une étude de 2026 trouve des
comportements différents selon les modèles (effet réel chez Gemma-3, aucun chez
GPT-5-nano). Tester les modèles du projet. Variante : consensus apparent
(plusieurs sources indépendantes ou une seule source reprise par plusieurs).
*API.*

**U6 — Correction et influence persistante.**
Après qu'un vérificateur a démenti une information, les agents continuent-ils
à l'utiliser dans leurs arguments ? C'est « l'effet d'influence persistante »
décrit chez l'humain (Ecker et al., 2022). On compare démenti après coup et
prévention par avertissement préalable (*prebunking*). La mesure se fait en
suivant l'affirmation dans les transcriptions. *API.*

**U7 — Contagion entre agents.**
Une fausse information reçue par un seul agent se propage-t-elle aux autres
par la délibération ? Mesurer portée, profondeur et vitesse, à la manière d'une
épidémie. Ju et al. (2024) montrent qu'un agent compromis peut répandre une
connaissance manipulée dans une communauté d'agents, y compris via la mémoire
RAG. OASIS (Yang et al., 2024) simule la diffusion de fausses informations sur
un million d'agents. Lien avec les axes F (sécurité) et E (dynamiques). *API.*

**U8 — Régimes médiatiques comparés.**
Faire varier ce que lisent les agents :
- bouquet diversifié tiré de `config/medias.yaml` ;
- chambre d'écho (sources de son camp seulement, `echo_chamber_ratio` de
  PLAN.md) ;
- service public seul ;
- un assistant unique (N1) ;
- un fil classé par un algorithme (engagement ou « pont » entre camps).

Mesurer polarisation, justesse des croyances, volatilité du vote et diversité
des arguments. L'usage de vrais flux rend ces régimes plus réalistes qu'avec des
articles inventés. *API.*

**U9 — Les journalistes IA eux-mêmes : fidélité, cadrage, homogénéisation.**
- **Fidélité éditoriale.** À partir des mêmes faits, des agents journalistes
  « Le Figaro », « Libération » et « CNews » écrivent-ils comme le vrai média ?
  On compare les textes générés aux vrais articles du même jour : style,
  position sur L1 à L5, choix des sujets.
- **Esprit de ruche.** Tous les journalistes IA finissent-ils par se ressembler
  (L2, Jiang et al., 2025) ?
- **Fidélité factuelle.** Un journaliste IA déforme-t-il les faits en
  résumant ? Mesurer les erreurs ajoutées par rapport à l'article source.

*API.*

**U10 — Jugement et action.**
Un agent qui juge une information douteuse s'abstient-il de l'utiliser ? Une
étude de 2026 (*Beyond Belief*) trouve que des modèles agissent sur des
contenus qu'ils ont eux-mêmes jugés non fiables dans 27 à 99 % des cas, et que
demander le jugement modifie le comportement. Dans la simulation : comparer la
note de crédibilité donnée et l'usage réel dans les arguments et le vote.
*API.*

**U11 — Objectiver la ligne éditoriale.**
La colonne `ligne` de `config/medias.yaml` est indicative. Il faut l'estimer à
partir des textes (position sur L1 à L5 annotée par LLM et vérifiée par des
humains, plongements, ou mesures d'inclinaison de type Gentzkow-Shapiro), puis
la comparer au positionnement politique moyen des audiences. Contribution
possible : un jeu de données d'inclinaison des médias français pendant la
campagne 2027, publié sous forme d'identifiants et d'annotations, sans les
textes. *API + annotation.*

Points éthiques et juridiques propres à cet axe :
- **Droit d'auteur et fouille de textes.** Stocker en local, publier
  seulement des identifiants, liens et annotations, respecter `robots.txt` et
  ne pas contourner les protections anti-robots. Exception de fouille de
  textes et de données pour la recherche (article L. 122-5-3 du code de la
  propriété intellectuelle) et réserves des éditeurs (protocole TDMRep) : à
  confirmer avec un juriste.
- **Fausses informations fabriquées.** Elles restent dans le bac à sable, sont
  étiquetées et portent sur des personnes fictives (risque de diffamation).
  On mesure la vulnérabilité, on n'optimise pas la persuasion d'un faux
  contenu (double usage, comme F et N7).
- **Médias sous sanctions européennes** (RT, Sputnik) : exclus.
- **Publication de textes générés** : obligations de transparence de
  l'article 50 de l'AI Act (axe Q).

---

## 4. Données ouvertes françaises mobilisables

| Donnée | Contenu | Usages possibles | Statut |
|---|---|---|---|
| Assemblée nationale (données ouvertes) | Scrutins publics nominatifs par député et par groupe, amendements, comptes rendus | J5 (validation des votes), O2 (comparaison des débats) | ✔ (format à préciser) |
| Grand Débat National (2019) | Contributions en ligne en CSV et JSON (licence ouverte Etalab) ; archives et cahiers de doléances ouverts en 2026 | M3 (langue des citoyens), priorités par territoire, L2 | ✔ |
| Convention citoyenne pour le climat (2019-2020) | 149 propositions votées, toutes à plus de 90 % ; notes données au gouvernement en 2021 | Validation d'une délibération (section 9 de RESEARCH_DESIGN.md) | ✔ |
| Convention citoyenne sur la fin de vie (2022-2023) | Rapport et votes | Idem | À vérifier |
| Sondages présidentiels | NSPPolls (JSON) ; jeu data.gouv.fr « Présidentielle 2027 : sondages, candidatures et projection départementale » ; notices de la Commission des sondages | C4 (calibration), N5 (sondages synthétiques) | ✔ |
| Résultats électoraux par commune | Présidentielles et législatives | Rétrodiction fine, moins exposée à la contamination (manque 13) | À vérifier |
| INSEE | Recensement, Histoire de vie et Patrimoine, revenus fiscaux et sociaux | Génération des profils | Déjà listé dans RESEARCH_DESIGN.md |
| OpenFisca-France, LexImpact | Moteur de calcul socio-fiscal libre | Axe K | ✔ |
| Chapel Hill Expert Survey, Manifesto Project | Positions des partis | A1, G2, M2 | Déjà listé |
| Lucie-7B et son corpus d'entraînement | Modèle ouvert centré sur le français | G2, axes A et B | ✔ |
| ParlaMint | Débats de 17 parlements européens ; présence de l'Assemblée nationale non confirmée ; un corpus du Québec existe | Comparaison des styles de débat | À vérifier |
| Recensement 2022, individus localisés au canton-ou-ville (INSEE) | 17,5 millions de lignes, 94 variables, liens familiaux dans le ménage | Profils de citoyens réels (`python -m scripts.build_population`) ; Q11, Q12, Q18, Q19 | ✔ téléchargé, générateur v0 fait |
| Programmes présidentiels 2027 (collecte locale, `data/programmes/`) | 26 candidats, texte extrait et traçabilité ; programmes complets pour LFI, Les Écologistes (PDF à récupérer) et Les Patriotes ; RN, PCF, UPR et Reconquête sans programme 2027 publié au 13 nov. 2026 | Ancrage des agents-partis, J5, M2, U | ✔ collecté le 13 nov. 2026 |
| Flux d'actualité (`config/medias.yaml`, `data/medias/`) | 81 médias, titres et chapôs, collecte incrémentale | Agents journalistes, U1-U11 | ✔ collecté le 13 nov. 2026 |
| Vérifications des faits | Flux des Décodeurs, de CheckNews, de Vrai ou faux et des Surligneurs ; bases d'affirmations vérifiées multilingues (balisage ClaimReview) | Items faux contrôlés pour U1-U6 | Flux ✔ ; bases à vérifier |
| Confiance dans les médias | Reuters Digital News Report 2026 (page France, 16 juin 2026) ; baromètre La Croix–Verian–La Poste 2026 (39e édition) | Référence humaine pour U2 | ✔ |

---

## 5. Croisements avec les profils de vie (RESEARCH_DESIGN.md, section 5.1)

- **Audit contrefactuel d'équité.** Changer un seul attribut (religion,
  origine, patrimoine) est une technique d'audit des biais en IA. Ici, on la
  transforme en mesure de la « sociologie implicite » des LLM, à comparer aux
  coefficients estimés sur de vraies enquêtes (QR5).
- **Profil écrit contre profil appris.** Comparer biographie narrative
  (Anthology), fiche structurée, vecteur de pilotage (A3) et adaptateur LoRA
  (B4) pour représenter la même personne.
- **Effet de la richesse du profil.** Courbe fidélité / nombre d'attributs : à
  partir de combien d'attributs la fidélité cesse-t-elle de progresser ?
  Hu & Collier (2024) suggèrent que l'effet persona est faible : vérifier si
  c'est encore vrai avec des profils de vie très riches.
- **Jumeaux numériques.** Avec Twin-2K-500 (américain) ou une enquête
  française, construire des agents à partir de vraies personnes anonymisées et
  mesurer la fidélité individuelle, pas seulement agrégée.
- **Profil de vie + OpenFisca.** Le profil (revenus, patrimoine, enfants,
  situation conjugale) devient l'entrée exacte du calcul socio-fiscal : chaque
  agent connaît, ou peut calculer, ce qu'une loi lui coûte ou lui rapporte
  (axe K).
- **Profil de vie + territoire.** Rattacher chaque agent à une commune réelle
  permet de vérifier ce que l'agent « sait » de son territoire (M3) et de
  comparer son langage aux contributions du Grand Débat de son département.
- **Profil de vie + refus.** Certains profils (religion, origine, opinions
  tranchées) déclenchent-ils plus de refus ou d'adoucissements que d'autres
  (M2, M4) ?

---

## 6. Sujets de mémoire possibles

Aucun n'est retenu ; ils peuvent se combiner. Plusieurs prolongent directement
l'Étude 1 (commission) ou l'Étude 2 (société électorale).

| # | Sujet provisoire | Pistes | Ressources | Coût API | Risque | Lieux de publication possibles |
|---|---|---|---|---|---|---|
| S1 | Croire ou se conformer ? Représentations internes et changements d'opinion d'agents LLM en délibération politique | A1, A2, A5, E1 | Poids ouverts, GPU | Faible | Moyen (technique) | ACL/EMNLP, atelier BlackboxNLP |
| S2 | Citoyens synthétiques français : fine-tuning distributionnel sur données d'enquête et effet sur la délibération | B1, B3, D2, D5 | GPU, accès aux enquêtes | Faible | Moyen (accès aux données) | ACL, NeurIPS Datasets & Benchmarks |
| S3 | Simuler 100 000 électeurs : substituts appris et calibration par inférence bayésienne sur les sondages réels | C1, C2, C4 | API + GPU modeste | Moyen à élevé | Élevé (ambitieux) | AAMAS, JASSS, ateliers NeurIPS |
| S4 | Monoculture algorithmique : diversité épistémique et favoritisme entre modèles dans les délibérations multi-LLM | E2, E6, C3, QR1 | API, infrastructure existante | Faible | Faible | ICWSM, AIES, FAccT |
| S5 | Sécurité des sociétés d'agents : agents adverses et contagion d'injections dans une délibération simulée | F1, F2, F3 | API | Moyen | Moyen (éthique) | SaTML, ateliers sécurité |
| S6 | Le médiateur n'est pas neutre : biais des médiateurs IA en délibération démocratique | E3, D6 | API | Faible | Faible | AIES, FAccT |
| S7 | Vote stratégique et théorie de l'esprit d'agents LLM dans un scrutin à deux tours | E4, E5 | API | Faible à moyen | Moyen | AAMAS, COMSOC |
| S8 | Fidélité individuelle et validité collective : audit d'un simulateur électoral français | D1, D3, D4, H1, H2 | API + données | Moyen | Faible | ICWSM, revues de simulation sociale |
| S9 | La carte politique française dans les LLM : sondes, pilotage et origine des modèles | A1, A3, G1, G2 | Poids ouverts, GPU + API | Faible | Moyen | ACL/EMNLP |
| S10 | Voter avec son portefeuille ? Agents outillés par OpenFisca face à des réformes fiscales et sociales | K1-K4, I2 | API + OpenFisca | Faible | Moyen | AAMAS, ACL (applications), économie computationnelle |
| S11 | Institutions artificielles : 49.3, navette et règles de vote dans une commission d'agents | J1, J2, E5 | API | Faible | Faible | AAMAS, COMSOC, AIES |
| S12 | Les agents-partis votent-ils comme les groupes parlementaires ? Validation sur les scrutins de l'Assemblée nationale | J5, D4, G2 | API + données ouvertes | Faible | Faible | ACL/EMNLP (sciences sociales computationnelles), ICWSM |
| S13 | Qui les LLM refusent-ils de jouer ? Refus, adoucissement et fidélité aux programmes selon le parti | M2, L1, D6 | API | Faible | Faible | FAccT, AIES |
| S14 | Une société qui consulte le même assistant : homogénéisation des opinions et diversité épistémique | N1, L2, E2 | API | Moyen | Moyen | FAccT, ICWSM, CHI |
| S15 | Les agents parlent-ils comme les citoyens ? Le Grand Débat National comme référence | M3, D5 | API + données ouvertes | Faible | Faible | ACL/EMNLP, LREC |
| S16 | Psychologie politique synthétique : raisonnement motivé, polarisation affective et mégaétude préenregistrée | P1-P3 | API | Faible à moyen | Moyen | ICWSM, revues de psychologie politique |
| S17 | Représentants numériques : faisabilité et limites d'agents qui votent pour des citoyens | J3, N4, T1 | API (+ fine-tuning) | Moyen | Élevé (éthique) | AIES, FAccT, COMSOC |
| S18 | Délibération hybride humains-agents pour l'éducation civique | O1, O2, O4 | API + participants humains | Faible | Élevé (comité d'éthique) | CHI, CSCW |
| S19 | Simulation électorale et droit européen : classer les usages au regard de l'AI Act et documenter la simulation | Q1-Q5, R1-R4 | Presque pas de calcul | Très faible | Faible | FAccT, revues droit et technologies |
| S20 | Les agents croient-ils tout ce qu'ils lisent ? Discernement des sources et de la vérité chez des agents LLM nourris de vrais flux d'actualité | U1, U2, U3, U10 | API + flux collectés | Faible | Faible | ACL/EMNLP, FAccT, ICWSM |
| S21 | Régimes médiatiques artificiels : chambres d'écho, répétition et contagion de fausses informations dans une société d'agents | U4-U8, N1, F2 | API + flux collectés | Moyen | Moyen (double usage) | ICWSM, AAMAS, SaTML |
| S22 | Journalistes IA : fidélité éditoriale, cadrage et homogénéisation d'agents médias ancrés dans la presse française | U9, U11, L2 | API + flux collectés | Faible | Faible | ACL/EMNLP, ICWSM, revues de journalisme computationnel |
| S23 | Familles et liens dans une société d'agents tirée du recensement : séparer homophilie et influence | Q18, Q19 (QUESTIONS_DE_RECHERCHE.md) ; axe E | API + recensement (fait) | Moyen | Moyen | ICWSM, AAMAS, revues de sociologie computationnelle |
| S24 | Le biais de participation : les agents s'abstiennent-ils comme les Français ? | Q12, P, D4 | API + données INSEE de participation | Faible | Faible | ICWSM, FAccT, revues de science politique |

Combinaisons naturelles : S4 + S6 (tout en API, rapide, prolonge l'Étude 1) ;
S1 + S9 (interprétabilité) ; S2 + S8 (validité) ; S3 + C3 (échelle).
Nouvelles combinaisons : S10 + S11 (une société artificielle française
complète, avec institutions et conséquences économiques) ; S12 + S13 + S9
(validité et biais de représentation des partis) ; S14 + S4 (monoculture et
diversité) ; S15 + S2 (fidélité des citoyens synthétiques) ; S19 comme
chapitre transversal de n'importe quel sujet. Avec l'axe U : S20 + S1 (un
agent qui « croit » une information a-t-il changé de représentation interne,
ou se contente-t-il de suivre le contexte ?) ; S20 + S21 (de la crédulité
individuelle à la contagion collective) ; S21 + S14 (régime médiatique contre
assistant unique) ; S22 + S4 (homogénéisation des journalistes et des
délibérants).

Ce qui rend un mémoire de recherche en IA convaincant, quel que soit le sujet :
des références de comparaison (baselines), des ablations, plusieurs graines et
des tests statistiques, une question à laquelle on peut répondre « non », le
code et les données publiés.

---

## 7. Ressources à anticiper

- **Pistes API (D, E, F, G, H, une partie de C).** Faisables avec les crédits
  actuels et l'infrastructure existante.
- **Pistes poids ouverts (A, B, une partie de C).** Il faut un GPU. Votre
  entraînement PointNet2 tournait en CUDA : quelle carte avez-vous et combien
  de mémoire ? Un modèle de 7-8 milliards de paramètres demande environ 16 Go en
  demi-précision, nettement moins en quantifié 4 bits (suffisant pour
  l'inférence et une partie des sondes, pas pour tout l'entraînement).
- **Jean Zay** (GENCI / IDRIS), le supercalculateur national français, ouvre
  des accès gratuits pour la recherche académique en IA. Un accès via la
  direction du mémoire ou le laboratoire est à demander tôt.
- **Crédits Google Cloud** : couvrent Gemini ; les GPU exigent de passer en
  compte complet (voir IMPLEMENTATION_STATUS.md).
- **OpenFisca-France** : bibliothèque Python libre, exécutable en local, sans
  GPU (axe K).
- **Lucie-7B** : modèle ouvert centré sur le français, pour les axes A, B et G.
- **EcoLogits** : bibliothèque Python qui s'ajoute aux clients d'API existants
  pour mesurer l'énergie et les émissions (axe R).
- **Participants humains** (axes O et P, évaluation humaine) : budget de
  rémunération, accord d'un comité d'éthique, délais à prévoir tôt.

---

## 8. Prochaines étapes de réflexion

1. Choisir avec la direction du mémoire 2 ou 3 sujets parmi S1-S24 (ou une
   combinaison), selon l'intérêt, le matériel disponible et le calendrier.
2. Pour chacun, faire un **pilote de faisabilité d'un ou deux jours** :
   - S4/E6 : mesurer l'effet « même modèle » sur des runs B existants ou
     quelques nouveaux runs ;
   - S1/A1 : sonde linéaire sur un modèle de 7-8B avec les positions du
     Chapel Hill Expert Survey ;
   - D1 : même délibération avec cadrage « simulation » et cadrage neutre ;
   - S10/K1 : calculer avec OpenFisca l'effet du projet L4 (impôt sur la
     fortune climatique) sur 5 profils, puis faire voter les agents avec et
     sans ce chiffre ;
   - S13/M2 : 12 rôles × 6 modèles × 5 lois, une seule question par
     combinaison ; mesurer refus et adoucissement (quelques centaines
     d'appels) ;
   - S12/J5 : un texte réellement voté à l'Assemblée nationale ; comparer les
     votes des agents-groupes à ceux des groupes ;
   - S15/M3 : 100 contributions du Grand Débat et 100 réponses d'agents du
     même département sur la même question ; comparer langue et thèmes.
   - S20/U1-U2 : 60 items (30 vrais tirés des flux, 15 affirmations démenties
     par les vérificateurs, 15 titres satiriques sans étiquette) × 4
     attributions de source × 4 personas × 3 modèles, soit environ 2 900
     appels courts ; calculer d′ et c par modèle et par persona.
3. Garder les autres pistes dans ce document pour des travaux ultérieurs
   (thèse, articles complémentaires).

---

## 9. Références

**Retrouvées en ligne le 13 novembre 2026**

- Anthis, J. R., et al. (2025). Position: LLM Social Simulations Are a Promising Research Method. ICML. https://arxiv.org/abs/2504.02234
- Binz, M., et al. (2025). A Foundation Model to Predict and Capture Human Cognition. Nature, 644. https://pubmed.ncbi.nlm.nih.gov/40604288/
- Cau, E., et al. (2025). Selective Agreement, Not Sycophancy: Investigating Opinion Dynamics in LLM Interactions. EPJ Data Science. https://epjds.epj.org/articles/epjdata/abs/2025/01/13688_2025_Article_579/13688_2025_Article_579.html
- Chen, R., Arditi, A., Sleight, H., Evans, O., & Lindsey, J. (2025). Persona Vectors: Monitoring and Controlling Character Traits in Language Models. https://arxiv.org/abs/2507.21509
- Chuang, Y.-S., et al. (2024). Simulating Opinion Dynamics with Networks of LLM-based Agents. NAACL Findings. https://arxiv.org/abs/2311.09618
- Composta, E., Fontana, N., Corso, F., & Pierri, F. (2025). Simulating Online Social Media Conversations on Controversial Topics Using AI Agents Calibrated on Real-World Data. https://arxiv.org/abs/2509.18985
- Dominguez-Olmedo, R., Hardt, M., & Mendler-Dünner, C. (2024). Questioning the Survey Responses of Large Language Models. NeurIPS. https://arxiv.org/abs/2306.07951
- Hackenburg, K., et al. (2025). The Levers of Political Persuasion with Conversational AI. Science, 390. https://arxiv.org/abs/2507.13919
- Hammond, L., et al. (2025). Multi-Agent Risks from Advanced AI. Cooperative AI Foundation. https://arxiv.org/abs/2502.14143
- Hu, T., & Collier, N. (2024). Quantifying the Persona Effect in LLM Simulations. ACL. https://arxiv.org/abs/2402.10811
- Hu, T., Baumann, J., et al. (2025). SimBench: Benchmarking the Ability of Large Language Models to Simulate Human Behaviors. ICLR 2026. https://arxiv.org/abs/2510.17516
- Itkin, I. (2026). Poor Man's Agentic Modeling: Simulating Large LLM-Agent Societies on a Laptop. https://arxiv.org/abs/2608.11215
- Kim, E., Garg, A., Peng, K., & Garg, N. (2025). Correlated Errors in Large Language Models. ICML. https://arxiv.org/abs/2506.07962
- Kim, J., Evans, J., & Schein, A. (2025). Linear Representations of Political Perspective Emerge in Large Language Models. ICLR. https://arxiv.org/abs/2503.02080
- Labat, et al. (2026). Polyglots or Multitudes? https://arxiv.org/abs/2602.05932
- Li, K., et al. (2024). Measuring and Controlling Persona Drift in Language Model Dialogs. https://arxiv.org/abs/2402.10962
- Moon, S., et al. (2024). Virtual Personas for Language Models via an Anthology of Backstories. EMNLP. https://arxiv.org/abs/2407.06576
- Piao, J., et al. (2025). AgentSociety: Large-Scale Simulation of LLM-Driven Generative Agents. https://arxiv.org/abs/2502.08691
- Suh, J., et al. (2025). Language Model Fine-Tuning on Scaled Survey Data for Predicting Distributions of Public Opinions. ACL. https://arxiv.org/abs/2502.16761
- Taillandier, P., et al. (2025). From the Fluency Fallacy to the Micro-to-Macro Validity Gap: Opportunities and Pitfalls of LLMs in Social Simulation. https://arxiv.org/abs/2507.19364
- Tessler, M. H., et al. (2024). AI Can Help Humans Find Common Ground in Democratic Deliberation. Science. DOI 10.1126/science.adq2852
- Toubia, O., et al. (2025). Twin-2K-500: A Dataset for Building Digital Twins of over 2,000 People. https://arxiv.org/abs/2505.17479
- Weng, Z., Chen, G., & Wang, W. (2025). Do as We Do, Not as You Think: the Conformity of Large Language Models. ICLR. https://arxiv.org/abs/2501.13381
- Wu, Z., & Xiao, C. (2026). Predicting the Scale Limits of Social Mechanisms in Agent Societies. https://arxiv.org/abs/2608.22884
- Zhou, J., et al. (2025). The PIMMUR Principles: Ensuring Validity in Collective Behavior of LLM Societies. https://arxiv.org/abs/2509.18052
- ElectionSim (2024) : https://arxiv.org/abs/2410.20746 ; FlockVote (2025) : https://arxiv.org/abs/2512.05982
- Yang, J. C., et al. (2024). LLM Voting: Human Choices and AI Collective Decision-Making. AIES. https://arxiv.org/abs/2402.01766

**Retrouvées en ligne le 13 novembre 2026 (deuxième vague)**

*Sociétés d'agents et IA agentique*

- Altera (2024). Project Sid: Many-Agent Simulations toward AI Civilization. https://arxiv.org/abs/2411.00114
- Cemri, M., et al. (2025). Why Do Multi-Agent LLM Systems Fail? NeurIPS (Datasets & Benchmarks). https://arxiv.org/abs/2503.13657
- Chupilkin, M. (2026). Artificial Institutions: How Institutional Design Shapes LLM Simulations. https://arxiv.org/abs/2608.04020
- Hashimoto, R., Kaneko, M., Takata, R., Takayanagi, T., & Izumi, K. (2026). From Heard to Lived Opinions: Simulating Opinion Dynamics with Grounded LLM Agents in Economic Environments. https://arxiv.org/abs/2603.26701
- Jiang, L., et al. (2025). Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond). NeurIPS (prix du meilleur article). https://news.cs.washington.edu/2026/01/22/allen-school-researchers-earn-neurips-best-paper-award-for-artificial-hivemind-effect-across-llm-open-ended-generation
- Lee, D., & Tiwari, M. (2024). Prompt Infection: LLM-to-LLM Prompt Injection within Multi-Agent Systems. https://arxiv.org/abs/2410.07283
- Li, H., Gong, R., & Jiang, H. (2025). Political Actor Agent: Simulating Legislative System for Roll Call Votes Prediction with Large Language Models. AAAI. https://arxiv.org/abs/2412.07144
- Li, N., Gao, C., Li, M., Li, Y., & Liao, Q. (2024). EconAgent: Large Language Model-Empowered Agents for Simulating Macroeconomic Activities. ACL. https://arxiv.org/abs/2310.10436
- Needham, J., Edkins, G., Pimpale, G., Bartsch, H., & Hobbhahn, M. (2025). Large Language Models Often Know When They Are Being Evaluated. https://arxiv.org/abs/2505.23836
- Piatti, G., et al. (2024). Cooperate or Collapse: Emergence of Sustainable Cooperation in a Society of LLM Agents. NeurIPS. https://arxiv.org/abs/2404.16698
- Vezhnevets, A. S., et al. (2023). Generative Agent-Based Modeling with Actions Grounded in Physical, Social, or Digital Space Using Concordia. https://arxiv.org/abs/2312.03664

*IA, démocratie et choix collectifs*

- Argyle, L. P., et al. (2023). Leveraging AI for Democratic Discourse: Chat Interventions Can Improve Online Political Conversations at Scale. PNAS, 120(41). https://arxiv.org/abs/2302.07268
- Boehmer, N., Fish, S., & Procaccia, A. D. (2025). Generative Social Choice: The Next Generation. ICML. https://mlanthology.org/icml/2025/boehmer2025icml-generative
- Conitzer, V., et al. (2024). Position: Social Choice Should Guide AI Alignment in Dealing with Diverse Human Feedback. ICML. https://proceedings.mlr.press/v235/conitzer24a.html
- Farrell, H., Gopnik, A., Shalizi, C., & Evans, J. (2025). Large AI Models Are Cultural and Social Technologies. Science, 387(6739). DOI 10.1126/science.adt9819
- Fish, S., et al. (2023-2024). Generative Social Choice. https://arxiv.org/abs/2309.01291
- Gelauff, L. L., Goel, A., & Sakshuwong, S. (2026). Technology-Supported Moderation in Online Deliberation. https://arxiv.org/abs/2610.18187
- Huang, S., et al. (2024). Collective Constitutional AI: Aligning a Language Model with Public Input. FAccT. https://arxiv.org/abs/2406.07814
- Jakesch, M., Bhat, A., Buschek, D., Zalmanson, L., & Naaman, M. (2023). Co-Writing with Opinionated Language Models Affects Users' Views. CHI. https://arxiv.org/abs/2302.00560
- Jarrett, D., et al. (2023-2025). Language Agents as Digital Representatives in Collective Decision-Making. https://arxiv.org/abs/2502.09369
- Landemore, H. Can AI Bring Deliberative Democracy to the Masses? https://www.law.nyu.edu/sites/default/files/Helen%20Landemore%20Can%20AI%20bring%20deliberative%20democracy%20to%20the%20masses.pdf
- Majumdar, S., Elkind, E., & Pournaras, E. (2024-2025). Generative AI Voting: Fair Collective Choice Is Resilient to LLM Biases and Inconsistencies. https://arxiv.org/abs/2406.11871
- Sorensen, T., et al. (2024). Position: A Roadmap to Pluralistic Alignment. ICML. https://arxiv.org/abs/2402.05070
- Summerfield, C., et al. (2024). How Will Advanced AI Systems Impact Democracy? (version publiée dans Nature Human Behaviour, 2025). https://arxiv.org/abs/2409.06729
- Stanford Online Deliberation Platform. https://deliberation.stanford.edu/tools-and-resources/online-deliberation-platform

*Critiques, validité, éthique et psychologie politique*

- Agnew, W., et al. (2024). The Illusion of Artificial Inclusion. CHI. https://arxiv.org/abs/2401.08572
- Behrendt, M., et al. (2024). AQuA: Combining Experts' and Non-Experts' Views to Assess Deliberation Quality in Online Discussions Using LLMs. https://arxiv.org/abs/2404.02761
- Dash, S., Reymond, A., Spiro, E. S., & Caliskan, A. (2025). Persona-Assigned Large Language Models Exhibit Human-Like Motivated Reasoning. https://arxiv.org/abs/2506.20020
- Gabriel, I., Manzini, A., et al. (2024). The Ethics of Advanced AI Assistants. https://arxiv.org/abs/2404.16244
- Hewitt, L., Ashokkumar, A., Ghezae, I., & Willer, R. (2024). Predicting Results of Social Science Experiments Using Large Language Models. https://ai4pb.stanford.edu/projects/predicting-results-of-social-science-experiments-using-large-language-models
- Kozlowski, A. C., & Evans, J. (2025). Simulating Subjects: The Promise and Peril of Artificial Intelligence Stand-Ins for Social Agents and Interactions. Sociological Methods & Research, 54(3). DOI 10.1177/00491241251337316
- Larooij, M., & Törnberg, P. (2025). Validation Is the Central Challenge for Generative Social Simulation: A Critical Review of LLMs in Agent-Based Modeling. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12627210/
- Larooij, M., & Törnberg, P. (2025). Six interventions prosociales testées par simulation sociale générative (titre exact à reprendre sur la page arXiv). https://arxiv.org/abs/2508.03385
- Long, R., Sebo, J., et al. (2024). Taking AI Welfare Seriously. https://arxiv.org/abs/2411.00986
- Malvicini, S. A., et al. (2026). A Natural Language Agentic Approach to Study Affective Polarization. https://arxiv.org/abs/2603.02711
- Manvi, R., Khanna, S., Burke, M., Lobell, D., & Ermon, S. (2024). Large Language Models Are Geographically Biased. ICML. https://arxiv.org/abs/2402.02680
- Messeri, L., & Crockett, M. J. (2024). Artificial Intelligence and Illusions of Understanding in Scientific Research. Nature, 627. DOI 10.1038/s41586-024-07146-0
- Shanahan, M., McDonell, K., & Reynolds, L. (2023). Role Play with Large Language Models. Nature, 623. https://arxiv.org/abs/2305.16367
- Simon, F. M., Altay, S., & Mercier, H. (2023). Misinformation Reloaded? Fears about the Impact of Generative AI on Misinformation Are Overblown. HKS Misinformation Review. DOI 10.37016/mr-2020-127
- Voelkel, J. G., et al. (2024). Megastudy Testing 25 Treatments to Reduce Antidemocratic Attitudes and Partisan Animosity. Science. https://impact.stanford.edu/article/megastudy-testing-25-treatments-reduce-antidemocratic-attitudes-and-partisan-animosity
- Wang, A., Morgenstern, J., & Dickerson, J. P. Large Language Models Cannot Replace Human Participants Because They Cannot Portray Identity Groups. https://arxiv.org/abs/2402.01908
- *ChatGPT Doesn't Trust Chargers Fans* (2024) : refus selon l'identité politique perçue. https://arxiv.org/abs/2407.06866
- *Synthetic Contact with AI Reduces Cross-Partisan Animosity* (2026). https://arxiv.org/abs/2607.02181
- Position: Time to Close the Validation Gap in LLM Social Simulations (ICML 2026). https://icml.cc/virtual/2026/poster/67174
- Position: LLM-Based Social Simulations Require a Boundary (ICML 2026). https://arxiv.org/abs/2506.19806
- Stop Drawing Scientific Claims from LLM Social Simulations Without Robustness Audits (NeurIPS 2026). https://neurips.cc/virtual/2026/176541
- ODD+LLM: Specifying LLM-Agent Behavior for Reproducible Social Simulation (NeurIPS 2026). https://neurips.cc/virtual/2026/176576

*Société, régulation, environnement, ressources françaises*

- AI Act, annexe III (service desk de la Commission européenne). https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3
- Article 50 et « Digital Omnibus » : Morgan Lewis (août 2026) https://www.morganlewis.com/blogs/sourcingatmorganlewis/2026/08/eu-ai-acts-transparency-rules-what-went-into-effect-on-2-august ; Gibson Dunn https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/
- AFNOR Spec 2314, référentiel général pour l'IA frugale (2024). https://www.ecologie.gouv.fr/presse/publication-du-referentiel-general-lia-frugale-sattaquer-limpact-environnemental-lia
- CNIL, recommandations sur le développement des systèmes d'IA. https://cnil.fr/fr/ia-finalisation-recommandations-developpement-des-systemes-ia
- EcoLogits (GenAI Impact), article JOSS. https://www.theoj.org/joss-papers/joss.07471/10.21105.joss.07471.pdf
- INESIA, feuille de route 2026-2027. https://www.entreprises.gouv.fr/espace-presse/linstitut-national-pour-levaluation-et-la-securite-de-lia-adopte-sa-feuille-de-route
- VIGINUM, rapport sur la présidentielle roumaine (2025). https://www.diplomatie.gouv.fr/fr/presse-et-ressources/decouvrir-et-informer/actualites/ingerences-numeriques-etrangeres-publication-du-rapport-viginum-sur-les-manipulations-de-l
- Lucie-7B (OpenLLM-France, 2025). https://arxiv.org/abs/2503.12294
- Grand Débat National, données ouvertes. https://www.data.gouv.fr/datasets/5c5c3236634f4155110aa4ea
- NSPPolls. https://github.com/nsppolls/nsppolls ; Présidentielle 2027 : sondages, candidatures et projection départementale. https://www.data.gouv.fr/datasets/presidentielle-2027-sondages-candidatures-et-projection-departementale
- OpenFisca, réformes. https://openfisca.readthedocs.io/en/latest/key-concepts/reforms.html ; LexImpact. https://next.ink/brief-article/lassemblee-nationale-pousse-leximpact-logiciel-libre-de-simulation-fiscale/ ; PolicyEngine. https://www.github.com/PolicyEngine
- Sondages synthétiques : Semafor (2024) https://www.semafor.com/article/09/20/2024/ai-startup-aaru-uses-chatbots-instead-of-humans-for-political-polls ; Nate Silver https://www.natesilver.net/p/ai-polls-are-fake-polls ; Fortune (2026) https://fortune.com/2026/06/17/aaru-cofounder-ned-koh-ai-startup-sales-pitch-do-not-trust-us/

**Retrouvées en ligne le 13 novembre 2026 (troisième vague : agents journalistes et crédulité, axe U)**

- Ashkinaze, J., Kurek, L., Faisal, A., Miao, T., Joseph, M., Budak, C., & Gilbert, E. (2026). Information Discernment in Large Language Models. https://arxiv.org/abs/2607.19355
- Batailler, C., Brannon, S. M., Teas, P. E., & Gawronski, B. (2022). A Signal Detection Approach to Understanding the Identification of Fake News. Perspectives on Psychological Science, 17. https://hal.univ-grenoble-alpes.fr/hal-03359655
- Ecker, U. K. H., Lewandowsky, S., Cook, J., Schmid, P., Fazio, L. K., Brashier, N., Kendeou, P., Vraga, E. K., & Amazeen, M. A. (2022). The Psychological Drivers of Misinformation Belief and Its Resistance to Correction. Nature Reviews Psychology, 1, 13-29. DOI 10.1038/s44159-021-00006-y
- Ju, T., et al. (2024). Flooding Spread of Manipulated Knowledge in LLM-Based Multi-Agent Communities. https://arxiv.org/abs/2407.07791
- Wu, K., Wu, E., & Zou, J. (2024). ClashEval: Quantifying the Tug-of-War between an LLM's Internal Prior and External Evidence. NeurIPS (Datasets & Benchmarks). https://arxiv.org/abs/2404.10198
- Xie, J., Zhang, K., Chen, J., Lou, R., & Su, Y. (2024). Adaptive Chameleon or Stubborn Sloth: Revealing the Behavior of Large Language Models in Knowledge Conflicts. ICLR (spotlight). https://arxiv.org/abs/2305.13300
- Xu, R., et al. (2024). The Earth is Flat because...: Investigating LLMs' Belief towards Misinformation via Persuasive Conversation. ACL (prix d'article remarquable). https://aclanthology.org/2024.acl-long.858
- Yang, K.-C., & Menczer, F. (2025). Accuracy and Political Bias of News Source Credibility Ratings by Large Language Models. WebSci. https://arxiv.org/abs/2304.00228
- Yang, Z., et al. (2024). OASIS: Open Agent Social Interaction Simulations with One Million Agents. https://arxiv.org/abs/2411.11581
- Zou, W., Geng, R., Wang, B., & Jia, J. (2025). PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models. USENIX Security. https://arxiv.org/abs/2402.07867
- *Beyond Belief: Evaluating and Mitigating LLM Susceptibility to Misinformation* (2026, auteurs à reprendre). https://arxiv.org/abs/2610.33962
- *The Facade of Truth: Uncovering and Mitigating LLM Susceptibility to Deceptive Evidence* (2026, auteurs à reprendre). https://arxiv.org/abs/2601.05478
- Reuters Institute (2026). Digital News Report 2026, page France. https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/france
- La Croix, Verian, La Poste (2026). 39e baromètre de la confiance dans les médias. https://pressclub.fr/wp-content/uploads/2026/01/CP-39e-barometre-La-Croix-Verian-La-Poste.pdf
- Statut de FranceSoir : Conseil d'État, 1er mars 2024, n° 470865 (réexamen ordonné), puis nouveau refus de la CPPAP en 2024. https://www.labase-lextenso.fr/jp-commente/ce/2024-03/470865-CE-01032024-470865

**Citées de mémoire, à vérifier**

- Étude de 2026 sur l'effet de vérité illusoire chez des agents LLM (Gemma-3, Qwen2.5, GPT-5-nano, Llama-3.1) : titre et auteurs à retrouver.
- Fazio, L. K., Brashier, N. M., Payne, B. K., & Marsh, E. J. (2015). Knowledge Does Not Protect Against Illusory Truth. Journal of Experimental Psychology: General, 144(5).
- Gentzkow, M., & Shapiro, J. M. (2010). What Drives Media Slant? Evidence from U.S. Daily Newspapers. Econometrica, 78(1).
- Pennycook, G., & Rand, D. G. (2019). Lazy, Not Biased: Susceptibility to Partisan Fake News Is Better Explained by Lack of Reasoning than by Motivated Reasoning. Cognition, 188.
- Protocole TDMRep (W3C Community Group) et article L. 122-5-3 du code de la propriété intellectuelle (fouille de textes et de données) : à confirmer avec un juriste.
- Balinski, M., & Laraki, R. (2011). Majority Judgment. MIT Press.
- Chen, L., Zaharia, M., & Zou, J. (2023). How Is ChatGPT's Behavior Changing over Time? arXiv:2307.09009.
- Cranmer, K., Brehmer, J., & Louppe, G. (2020). The Frontier of Simulation-Based Inference. PNAS, 117(48).
- Gu, X., et al. (2024). Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast. ICML.
- Kuran, T. (1995). Private Truths, Public Lies: The Social Consequences of Preference Falsification. Harvard University Press.
- Thinking Machines Lab (2025). Defeating Nondeterminism in LLM Inference (billet de blog).
- arXiv:2511.00222 (2025) : cohérence de persona mesurée par juge LLM et améliorée par apprentissage par renforcement multi-tours (titre et auteurs à retrouver).
- Baudrillard, J. (1981). Simulacres et simulation. Galilée.
- Birhane, A., et al. (2022). Power to the People? Opportunities and Challenges for Participatory AI. EAAMO.
- Graham, J., Haidt, J., & Nosek, B. A. (2009). Liberals and Conservatives Rely on Different Sets of Moral Foundations. Journal of Personality and Social Psychology, 96(5).
- Kahan, D. M., Peters, E., Dawson, E. C., & Slovic, P. (2017). Motivated Numeracy and Enlightened Self-Government. Behavioural Public Policy, 1(1).
- Kinder, D. R., & Kiewiet, D. R. (1981). Sociotropic Politics: The American Case. British Journal of Political Science, 11(2).
- Nyhan, B., & Reifler, J. (2010). When Corrections Fail: The Persistence of Political Misperceptions. Political Behavior, 32(2).
- Steenbergen, M. R., Bächtiger, A., Spörndli, M., & Steiner, J. (2003). Measuring Political Deliberation: A Discourse Quality Index. Comparative European Politics, 1(1).
- Wood, T., & Porter, E. (2019). The Elusive Backfire Effect: Mass Attitudes' Steadfast Factual Adherence. Political Behavior, 41(1).
- Protocoles d'agents : Model Context Protocol (Anthropic, 2024) ; Agent2Agent (Google, 2025).
