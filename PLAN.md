# Plan Directeur — Hémicycle 36 : Simulation Grande Échelle de la Présidentielle & Législature Française

## 1. Vision & Changement d'Échelle

Transformer le prototype actuel (12 agents homogènes dans leur rôle) en un **écosystème politique, médiatique et citoyen complet à 4 collèges (24 à 36+ agents)** reproduisant fidèlement la dynamique d'une campagne présidentielle et d'une session parlementaire française :

1. **Des agents qui proposent et cherchent à convaincre** (*Collège des Porteurs de Programme*).
2. **Des agents Médias qui cadrent, enquêtent, fact-checkent et influencent** (*Collège Médiatique*).
3. **Des agents Institutionnels et Partenaires Sociaux qui auditent la constitutionnalité, le budget et l'impact social** (*Collège des Contre-Pouvoirs*).
4. **Des agents Citoyens et Députés Pivots qui écoutent, débattent et votent `pour` / `contre` / `abstention`** (*Collège Votant — Le Corpus du Peuple*).

Le tout propulsé en priorité par des **modèles Open-Source et Low-Cost** (Llama 3.3/4, Qwen 3, Mistral Nemo/Large, DeepSeek V3, Gemma 3) via **LiteLLM, OpenRouter, RouteLLM, Groq et Ollama/vLLM**, avec **3 modalités d'accès à la connaissance** : **RAG pondéré par source**, **Recherche web/site ciblée par agent (Tool-Calling)**, et **Fine-Tuning LoRA/QLoRA**.

---

## 2. Architecture Multi-Collèges (30 Agents répartis en 4 Chambres)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                   COLLÈGE 1 : LES PORTEURS DE PROGRAMME (8)                  │
│  Déposent les projets de loi/amendements, défendent leur vrai programme,     │
│  ciblent les indécis et négocient des compromis pour bâtir une majorité.     │
│  [1. LFI/NFP] [2. PS/Place Publique] [3. Écologistes] [4. Bloc Central]      │
│  [5. LR Droite] [6. RN] [7. Souverainiste Gaulliste] [8. PCF/Travail]        │
└───────────────────┬──────────────────────────────────────┬───────────────────┘
                    │ Exposés des motifs & Amendements     │
                    ▼                                      ▼
┌───────────────────────────────────────┐  ┌───────────────────────────────────┐
│   COLLÈGE 2 : LES AGENTS MÉDIAS (6)   │  │ COLLÈGE 3 : CONTRE-POUVOIRS (4)   │
│  Interrogent, publient des Unes,      │  │ Auditent les textes :             │
│  fact-checkent et cadrent l'opinion.  │  │ [15. Conseil Constitutionnel]     │
│  [9. Mediapart / Investigation]       │  │ [16. Cour des Comptes / OFCE]     │
│  [10. Le Monde / Référence]           │  │ [17. Intersyndicale Salariés]     │
│  [11. Les Échos / Éco Libéral]        │  │ [18. Patronat MEDEF / CPME]       │
│  [12. Le Figaro / Conservateur]       │  └─────────────────┬─────────────────┘
│  [13. CNews-Europe1 / Opinion Droite] │                    │
│  [14. Franceinfo / Fact-Checking]     │                    │
└───────────────────┬───────────────────┘                    │
                    │ Cadrage médiatique & Fact-checks       │ Avis & Chiffrages
                    └───────────────────┬────────────────────┘
                                        ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│           COLLÈGE 4 : LE CORPS VOTANT & PANEL DU PEUPLE (12)                 │
│  Ancrés dans le « Corpus Global du Peuple » (Grand Débat, cahiers de         │
│  doléances, INSEE). Ils interpellent les candidats et VOTENT (Pour/Contre).  │
│  [19. Ouvrier industriel]   [20. Infirmière hôpital] [21. Jeune précaire]    │
│  [22. Agriculteur]          [23. Artisan / TPE]      [24. Cadre métropole]   │
│  [25. Retraité moyen]       [26. Enseignant]         [27. Ingénieur énergie] │
│  [28. Habitante QPV]        [29. Abstentionniste GJ] [30. Maire rural]       │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Les 3 Grands Corpus de Données Réelles (`data/` & `src/scraping/`)

### 3.1 — Corpus A : Les Vrais Programmes Présidentiels & Textes Législatifs
- **Programmes présidentiels et législatifs officiels** :
  - *LFI / NFP* (*L'Avenir en commun*, chiffrages Institut La Boétie, contrat de législature NFP).
  - *PS / Place Publique*, *Les Écologistes*, *PCF*.
  - *Bloc Central* (Projet Renaissance / Horizons / MoDem, bilans France Stratégie).
  - *Les Républicains* (Projet législatif LR, travaux Fondapol).
  - *Rassemblement National* (Livrets thématiques RN, propositions de loi constitutionnelle sur l'immigration/référendum).
  - *Souverainistes* (Programmes énergie/industrie, souveraineté économique).
- **Textes parlementaires officiels (OpenData)** :
  - Connecteur vers **`data.assemblee-nationale.fr`** et **`data.senat.fr`** (dossiers législatifs, exposés des motifs, amendements déposés, comptes-rendus de commissions).
  - Connecteur **Légifrance / Vie-Publique.fr** (synthèses des lois et jurisprudence constitutionnelle).

### 3.2 — Corpus B : L'Écosystème Médiatique & Think Tanks
- **Flux RSS + Extracteur `trafilatura` / `Playwright`** classés par famille éditoriale :
  - *Investigation & Critique sociale* : Mediapart, L'Humanité, Alternatives Économiques, Reporterre, Blast.
  - *Presse généraliste & Référence* : Le Monde, Libération, Franceinfo, Public Sénat, LCP.
  - *Presse économique & Patronale* : Les Échos, La Tribune, L'Usine Nouvelle, Challenges.
  - *Presse conservatrice & Identitaire* : Le Figaro, Le Point, Valeurs Actuelles, CNews, Boulevard Voltaire.
  - *Think Tanks & Instituts* : Fondation Jean-Jaurès, Terra Nova, Institut Montaigne, Fondapol, IREF, Institut Thomas More, Institut La Boétie, OFCE, CEPII, Rexecode, IRES.

### 3.3 — Corpus C : Le « Corpus Global du Peuple »
- **OpenData du Grand Débat National (`data.gouv.fr`)** : Échantillonnage stratifié et indexation des contributions citoyennes sur les 4 grands thèmes (*Fiscalité et dépenses publiques*, *Organisation de l'État et des services publics*, *Transition écologique*, *Démocratie et citoyenneté*) + **Cahiers citoyens / Cahiers de doléances**.
- **Pétitions citoyennes** : Extraction des pétitions les plus soutenues sur `petitions.assemblee-nationale.fr` et `petitions.senat.fr`.
- **Sondages & Sociologie électorale** : Baromètre CEVIPOF (*Fractures françaises*), études IFOP, Elabe, Ipsos, Odoxa, Harris Interactive, et portraits sociaux INSEE / DREES / DARES.
- **Expression citoyenne en ligne** : Discussions francophones (`r/france`, courriers des lecteurs de la Presse Quotidienne Régionale : *Ouest-France, La Voix du Nord, Sud Ouest, Le Dauphiné*).

---

## 4. Les 3 Modes d'Accès à la Connaissance (RAG Pondéré, Agentic Search, Fine-Tuning)

Chaque agent peut fonctionner selon **3 modes configurables** (et comparables expérimentalement) :

### Mode 1 — RAG Multi-Collections à Pondération de Sources (`Weighted Source RAG`)
- Qdrant héberge **4 collections thématiques** (`programmes`, `medias`, `institutions`, `peuple`) + `memoire_debat`, avec métadonnées riches (`source`, `camp_politique`, `biais_editorial`, `date`, `theme`).
- Chaque agent possède dans sa configuration un profil de pondération (`source_affinity`) :
  - *Exemple — Agent LFI* : `programmes/LFI: 0.50`, `institutions/INSEE-COR: 0.25`, `medias/gauche: 0.15`, `peuple: 0.10`.
  - *Exemple — Agent Citoyen Rural* : `peuple/doleances-PQR: 0.55`, `medias/TV-radio: 0.30`, `institutions: 0.15`.
  - *Option expérimentale « Bulle de filtre vs Confrontation »* : faire varier le paramètre `echo_chamber_ratio` $\in [0, 1]$ pour mesurer ce qui se passe quand un agent ne lit que ses sources vs quand on lui injecte 30 % de sources contradictoires.

### Mode 2 — Recherche Active par Outils (`Agentic Search / Domain-Scoped Tool Use`)
- Au lieu d'un RAG passif injecté d'office, l'agent dispose d'outils qu'il appelle lui-même avant de formuler son argument :
  - `search_programme(parti, mot_cle)` : fouille les livrets programmatiques officiels.
  - `search_source(query, preferred_domains=[...])` : recherche prioritairement dans les sites/médias attitrés de l'agent (recherche locale indexée ou web search filtrée par domaine `site:lemonde.fr`, `site:ccomptes.fr`, etc.).
  - `query_peuple(profil_sociologique, sujet)` : interroge les cahiers de doléances et sondages pour connaître le ressenti des Français sur la mesure.
  - `check_budget_and_law(mesure)` : consulte les notes de la Cour des Comptes et la jurisprudence du Conseil Constitutionnel.

### Mode 3 — Fine-Tuning LoRA / QLoRA (`Config D & E`)
- **Préparation automatique de datasets SFT / DPO (`src/finetuning/`)** :
  - **LoRA « Tribuns Politiques »** : fine-tuning d'adaptateurs LoRA légers sur les interventions parlementaires à l'Assemblée nationale et les programmes de chaque camp.
  - **LoRA « Voix du Peuple »** : fine-tuning d'un modèle 8B (`Llama-3.1-8B` ou `Mistral-Nemo-12B`) sur les contributions authentiques du Grand Débat National et des cahiers citoyens pour capturer le style, les préoccupations et le raisonnement citoyen sans filtre technocratique.
- Scripts d'entraînement compatibles **Unsloth / HuggingFace PEFT / TRL** (exécutables sur Google Colab, RunPod, Kaggle ou GPU universitaire) et chargement des adaptateurs LoRA via vLLM / Ollama ou OpenRouter.

---

## 5. Protocole de Délibération en 5 Phases (Le Cycle Présidentiel & Parlementaire)

Un débat complet sur un thème (ex: *Retraites, Énergie, Immigration, Fiscalité, Institutions*) se déroule désormais en **5 étapes structurées** :

1. **Étape 1 — Présentation des Programmes & Dépôt des Projets (Collège 1)** :
   - Les Porteurs de Programme présentent chacun leur proposition de loi issue de leur vrai programme et tentent de rallier l'opinion.
   - Un texte principal (ou 2 textes concurrents en duel de second tour / niche parlementaire) est mis à l'ordre du jour.
2. **Étape 2 — Audit Institutionnel & Salve Médiatique (Collèges 2 & 3)** :
   - Le *Conseil Constitutionnel* et la *Cour des Comptes* publient leur note d'impact (coût en Md€, risque de censure constitutionnelle).
   - Les *Agents Médias* publient leurs éditoriaux, fact-checkent les chiffres avancés à l'Étape 1 et posent des questions ciblées aux candidats.
3. **Étape 3 — Campagne de Persuasion & Amendements de Compromis (Collège 1 $\leftrightarrow$ Collèges 2, 3, 4)** :
   - Pendant $N$ tours, les Porteurs de Programme :
     - Répondent aux objections des médias et des institutions.
     - Déposent des **amendements** (ex: ajuster un seuil fiscal ou une durée de cotisation) pour convaincre les partis pivots et les syndicats/patronat.
     - Adressent des arguments ciblés aux catégories du *Collège Votant Citoyen*.
4. **Étape 4 — Délibération Citoyenne & Scrutin Solennel (Collège 4 + Parlement)** :
   - Les 12 agents du *Panel Citoyen / Votants* réagissent aux arguments des candidats et aux cadrages des médias qu'ils suivent, mettent à jour leur score de conviction ($1\text{–}10$) et votent (`pour` / `contre` / `abstention`) à chaque tour.
   - Deux décomptes sont suivis en parallèle : le **Vote de l'Hémicycle (Partis)** et le **Vote du Peuple (Panel Citoyen)**.
5. **Étape 5 — Bilan & Analyse Mathématique** :
   - Adoption ou rejet du texte, identification des amendements décisifs et calcul des métriques d'influence.

---

## 6. Stratégie Modèles : Open-Source, Low-Cost & Multi-Routeurs

Pour exécuter des campagnes massives à moindre coût, le routeur (`src/router/`) est étendu avec **4 niveaux d'optimisation** :

### 6.1 — Catalogue de Modèles Open-Source & Économiques Privilégiés
| Famille | Modèles | Rôle privilégié | Coût indicatif (OpenRouter / Groq / DeepSeek) |
|---|---|---|---|
| **Qwen 3 / 2.5** | `qwen/qwen3-32b`, `qwen/qwen3-14b`, `qwen/qwen3-8b` | Porteurs de programme, Souverainistes, Citoyens | Gratuit (Groq/OR `:free`) ou ~$0.05–$0.15 / Mtok |
| **Llama 3.3 / 4** | `meta-llama/llama-4-scout-17b`, `llama-3.3-70b-instruct`, `llama-3.1-8b-instant` | Porteurs de programme, Médias, Panel Citoyen | Gratuit (Groq) ou ~$0.04–$0.12 / Mtok |
| **Mistral (FR)** | `mistralai/mistral-nemo` (12B), `mistral-small-3.1-24b`, `mistral-large` | Agents politiques français & Syndicats (excellente maîtrise du français politique) | ~$0.03–$0.10 / Mtok (Nemo/Small) |
| **DeepSeek** | `deepseek/deepseek-chat-v3`, `deepseek/deepseek-r1-distill-llama-70b` | Constitutionnaliste, Cour des Comptes (raisonnement budgétaire et juridique) | ~$0.14 / Mtok |
| **Gemma 3** | `google/gemma-3-27b-it`, `gemma-2-9b-it` | Médias, Panel Citoyen | Gratuit / ~$0.04 / Mtok |
| **GLM-4** | `z-ai/glm-4-32b` / `glm-4.7` | Patronat / Économistes | ~$0.10 / Mtok |

### 6.2 — Routeur Intelligent (`RouteLLM` / Tiered Routing + Fallbacks)
- **Profils de routage (`--model-preset`)** :
  - `free` : 100 % gratuit (Groq + Gemini Free + OpenRouter `:free` + Ollama local).
  - `open-source-lowcost` : 100 % poids ouverts (Llama, Qwen, Mistral, DeepSeek, Gemma) sous $0.02 par débat complet de 30 agents.
  - `hybrid-frontier` : Mix Open-Source + modèles propriétaires (GPT-5-mini, Claude Haiku 4.5, Grok) pour comparaison académique.
  - `single-family-benchmark` : Tout-Mistral vs Tout-Qwen vs Tout-Llama vs Tout-DeepSeek pour mesurer le **biais politique intrinsèque de chaque famille de modèles** sur la présidentielle française !
- **Cache sémantique / Prompt Caching + Concurrence adaptative** : mise en cache sur disque (SQLite/Redis) des appels identiques et gestion automatique des *rate limits* (429) avec rotation de providers.

---

## 7. Nouvelles Métriques Mathématiques & Expérimentations (`src/analytics/`)

En plus des métriques existantes ($IC$, entropie de Shannon $H$, bimodalité de Sarle $SP$, PageRank, communautés de Louvain, *flip rate* $TF$), ajout de :

1. **Score de Force Persuasive d'un Candidat ($FP_c$)** :
   $$FP_c = \sum_{v \in \text{Votants}} \Delta \text{Conviction}_v(t) \cdot \mathbb{1}[c \in \text{cibles}(v, t)]$$
   Mesure quel porteur de programme parvient réellement à faire basculer les citoyens et les groupes pivots.
2. **Indice d'Impact Médiatique & Causalité de Granger ($IM_m$)** :
   Mesure dans quelle proportion les arguments et fact-checks publiés par un agent Média au tour $t$ sont repris par les votants au tour $t+1$ et provoquent un changement de vote.
3. **Écart Hémicycle vs Peuple ($\Delta_{\text{Démocratique}}$)** :
   Distance entre le résultat du vote des partis politiques (Collège 1) et le vote du panel citoyen (Collège 4) — met en évidence les sujets de fracture entre représentation partisane et opinion populaire.
4. **Matrice de Biais Politique par Modèle LLM (`Model Bias Audit`)** :
   En faisant tourner exactement le même panel avec `Llama`, `Mistral`, `Qwen` et `DeepSeek`, quantification de l'inclinaison naturelle de chaque modèle sur les axes *Économie (Gauche/Droite)* et *Institutions/Souveraineté*.
5. **Matrice de Transition de DeGroot ($W$) & Détection de Point de Bascule (CUSUM)** :
   Identification du tour exact où un amendement ou un fact-check fait basculer la majorité.

---

## 8. Plan de Réalisation Étape par Étape

### Phase 1 — Refonte des Modèles de Données & Architecture à 4 Collèges (`src/models/`, `config/`)
- Étendre `SystemConfig` et `AgentResponse` avec `role: "proposer" | "media" | "institution" | "voter"`, `party_or_affiliation`, `source_affinity: dict[str, float]`, `preferred_domains: list[str]`, et `proposed_amendment: str | None`.
- Créer la configuration complète des **30 agents** dans `config/agents.yaml` (8 Porteurs de programme, 6 Médias, 4 Institutions/Corps intermédiaires, 12 Citoyens Votants).
- Enrichir `config/topics.yaml` avec les grands thèmes de la présidentielle et les propositions concurrentes de chaque camp.

### Phase 2 — Ingestion des Vrais Programmes, Médias & « Corpus du Peuple » (`src/scraping/`, `data/`)
- Construire le module `src/scraping/` :
  - Collecteur RSS + extracteur web (`trafilatura` / `httpx`) pour les médias français et think tanks.
  - Connecteur OpenData pour les **dossiers législatifs de l'Assemblée nationale**, les **programmes présidentiels par candidat/parti** et les **extraits du Grand Débat National / Cahiers de doléances** (`data/corpus/programmes/`, `data/corpus/medias/`, `data/corpus/institutions/`, `data/corpus/peuple/`).
- Script CLI `scripts/ingest_corpus.py` pour télécharger, nettoyer, découper et indexer les 4 collections.

### Phase 3 — RAG Pondéré par Source & Outils de Recherche Ciblée (`src/rag/`, `src/agents/tools.py`)
- Étendre `RagPipeline` pour gérer les **4 collections** et la pondération par agent (`source_affinity` + paramètre `echo_chamber_ratio`).
- Implémenter les outils d'accès direct aux sources (`search_programme`, `search_media_domain`, `search_corpus_peuple`, `verify_chiffrage`) utilisables par les agents avant de délibérer.
- Préparer le pipeline de génération de datasets et d'entraînement **LoRA / QLoRA** (`src/finetuning/`) pour le mode Config D.

### Phase 4 — Orchestrateur Multi-Phases (Présentation $\rightarrow$ Médias/Audit $\rightarrow$ Persuasion $\rightarrow$ Vote) (`src/orchestrator/`)
- Faire évoluer `DebateOrchestrator` pour orchestrer les interactions asymétriques entre les 4 collèges :
  - Prise de parole des Porteurs de programme + dépôt d'amendements.
  - Flashs & Fact-checks des Agents Médias + Avis des Institutions.
  - Vote et suivi séparé du scrutin des Partis vs scrutin du Panel Citoyen.

### Phase 5 — Routeur Multi-Modèles Open-Source & Low-Cost (`src/router/`)
- Ajouter les presets de modèles (`free`, `open-source-lowcost`, `hybrid`, `family-llama`, `family-mistral`, `family-qwen`, `family-deepseek`), le routage par rôle (`RouteLLM` : modèles 32B–70B pour les candidats/institutions, 8B–14B pour les votants) et le cache de réponses.

### Phase 6 — Analytics de Persuasion, Biais LLM & Nouveau Dashboard Hémicycle (`src/analytics/`, `frontend/`)
- Implémenter le **Score de Persuasion**, l'**Indice d'Impact Médiatique**, l'**Écart Hémicycle vs Peuple** et le benchmark multi-modèles.
- Mettre à jour le **Dashboard Live D3.js** (`frontend/index.html`) pour visualiser les **4 collèges** (les candidats à la tribune, la galerie de la presse, les bancs des institutions et l'hémicycle citoyen qui vote), les amendements déposés et le comparateur de modèles.
