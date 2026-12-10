# Hémicycle 12 — La Commission Présidentielle

[![CI](https://github.com/yanimohellebi26/hemicycle-12/actions/workflows/ci.yml/badge.svg)](https://github.com/yanimohellebi26/hemicycle-12/actions/workflows/ci.yml)

Simulation multi-agents de délibération législative et présidentielle française : **12 commissaires IA** (propulsés par 7 providers LLM hétérogènes), chacun ancré par un corpus de rapports institutionnels et économiques français via RAG, débattent et votent (`pour` / `contre` / `abstention`) en tours structurés sur les projets de loi phares de la présidentielle.

Les dynamiques d'opinion et de coalition sont analysées via un cadre mathématique combinant indice de convergence de DeGroot, entropie de Shannon, polarisation bimodale de Sarle et graphe d'influence (PageRank / communautés de Louvain).

---

## Pilote de population sans API

Un premier socle permet de dépasser les 12 agents de la configuration fournie.
Le pilote suivant utilise **des réponses synthétiques déterministes**, sans clé
API, sans appel de modèle et sans coût d'inférence. Il valide l'ordonnancement et
les exports ; ses votes ne constituent pas des résultats de recherche politique.

```bash
python -m scripts.pilot_population --agents 50 --rounds 3
python -m scripts.pilot_population --agents 1000 --rounds 3 --concurrency 20
python -m scripts.pilot_population --agents 10000 --rounds 3 --concurrency 20
# Injecter des réponses invalides chez un agent sur dix :
python -m scripts.pilot_population --agents 50 --rounds 3 --fail-every 10
```

Utiliser le Python de l'environnement installé (`.venv/bin/python` ou `uv run python`).
Chaque exécution écrit un manifeste avec empreintes du code et de la population,
un journal `rounds.jsonl` vidé sur disque à chaque tour, et un `report.json` dans
`runs/offline/<empreinte>/`. Un dossier déjà existant n'est jamais écrasé : changer
`--output` pour répéter exactement le même essai. Le manifeste rend la configuration
auditable ; la reprise automatique d'une exécution interrompue reste à développer.

Le pilote fixe huit voisins par agent (graphe dirigé aléatoire reproductible),
deux tours de mémoire et un horizon fixe. Il garde l'état complet en mémoire :
ce n'est pas encore un ordonnanceur distribué. `--max-calls` plafonne les appels
**synthétiques**, pas les dépenses des fournisseurs. Les budgets monétaires et
la validation des quotas restent nécessaires avant une grande expérience réelle.

Les erreurs sont désormais conservées dans `round.failures`, séparément des
bulletins valides dans `round.responses`. Les exports CSV incluent un statut et
un motif d'échec ; les observations manquantes n'ont ni vote ni conviction.
L'indice de convergence peut être nul au sens JSON (`null`) lorsqu'il est non
calculable ; son effectif apparié est exporté. Les transitions de vote ne relient
pas artificiellement deux tours séparés par une observation manquante.

Le prototype conserve son scrutin législatif. Le générateur de profils sociaux,
le scrutin présidentiel, le RAG par agent et le fine-tuning sont des étapes suivantes.
Voir [le protocole proposé](RESEARCH_DESIGN.md).

---

## Les 12 Commissaires (`config/agents.yaml`)

| # | Archétype | Modèle principal | Rôle dans la Commission |
|---|-----------|------------------|-------------------------|
| 1 | **La Gauche de Rupture (LFI / NFP)** | `gpt-5-mini` | VIe République, planification écologique, retraite à 60 ans, ISF climatique |
| 2 | **Le Social-Démocrate Européen (PS / Place Publique)** | `mistral/open-mistral-nemo` | Justice fiscale, services publics, dialogue social, souveraineté européenne |
| 3 | **L'Écologiste Politique (Les Écologistes)** | `openrouter/x-ai/grok-4.3` | Budgets carbone HCC/GIEC, sobriété, rénovation thermique, éco-conditionnalité |
| 4 | **Le Bloc Central Présidentiel (Renaissance / MoDem / Horizons)** | `anthropic/claude-haiku-4-5` | Politique de l'offre, plein-emploi, réindustrialisation décarbonée, maîtrise budgétaire |
| 5 | **La Droite Républicaine (LR)** | `groq/meta-llama/llama-4-scout-17b-16e-instruct` | Autorité régalienne, baisse des charges et dépenses, valeur travail, nucléaire |
| 6 | **La Droite Nationale (Rassemblement National)** | `gemini/gemini-2.5-flash` | Priorité nationale, référendum immigration, TVA énergie, France périphérique |
| 7 | **Le Souverainiste Gaulliste & Industriel** | `groq/qwen/qwen3-32b` | Indépendance stratégique, colbertisme, EDF 100% public, sortie du marché européen de l'électricité |
| 8 | **Le Constitutionnaliste (Conseil d'État / Conseil Constitutionnel)** | `deepseek/deepseek-chat` | Conformité au bloc de constitutionnalité (DDHC 1789, Préambule 1946, art. 11/89) et droit européen |
| 9 | **Le Magistrat Financier (Cour des Comptes / OFCE)** | `groq/llama-3.3-70b-versatile` | Chiffrage en Md€, déficit public, trajectoire de dette (113 % PIB), multiplicateurs INSEE/OFCE |
| 10 | **Le Syndicaliste (Intersyndicale Salariés & Services Publics)** | `mistral/mistral-large-latest` | Pénibilité, salaires, cotisations sociales par répartition, conditions de travail |
| 11 | **Le Représentant Patronal (MEDEF / CPME)** | `openrouter/z-ai/glm-4.7` | Compétitivité des PME/ETI, coût du travail, fiscalité de production, stabilité normative |
| 12 | **Le Citoyen de la France Périphérique** | `groq/llama-3.1-8b-instant` | Reste à vivre, prix du carburant et de l'électricité, déserts médicaux, défiance politique |

---

## Projets de loi présidentiels soumis au vote (`config/topics.yaml`)

- **L1 — Retraites & Financement social** : Abrogation de la retraite à 64 ans et retour à 60 ans (37,5 annuités), financée par +2 points de cotisations patronales et soumission des dividendes aux cotisations sociales.
- **L2 — Souveraineté énergétique** : Relance de 14 réacteurs EPR2, tarif réglementé indexé sur les coûts complets d'EDF hors marché européen de l'électricité et moratoire sur l'éolien.
- **L3 — Immigration & Conditionnalité** : Quotas migratoires annuels votés par le Parlement, conditionnement des prestations non contributives à 5 ans de résidence régulière et restriction du droit du sol.
- **L4 — ISF climatique & Réindustrialisation verte** : Impôt sur la Fortune Climatique (2 % à 3 % au-delà de 5 M€) et suppression des niches fossiles pour financer 30 Md€/an de rénovation thermique et d'usines vertes.
- **L5 — Réforme constitutionnelle (VIe République)** : Référendum d'Initiative Citoyenne (RIC dès 500 000 signatures), proportionnelle intégrale aux législatives et abrogation de l'article 49.3.

---

## Démarrage rapide

```bash
# 1. Installation (Python 3.12 via uv)
uv python install 3.12
uv sync

# 2. Clés API
cp .env.example .env         # renseigner les clés API des providers

# 3. Infrastructure optionnelle (PostgreSQL + Redis + Qdrant)
docker compose up -d

# 4. Vérifications et tests
uv run ruff check .
uv run pytest

# 5. Lancer un débat test (agents gratuits Groq par défaut) ou le Dashboard Live
uv run python scripts/smoke_debate.py
uv run python scripts/serve.py   # -> http://127.0.0.1:8000
```

Sans `uv`, l'environnement du projet suffit : remplacer `uv run` par `.venv/bin/`,
par exemple `.venv/bin/python scripts/serve.py` ou `.venv/bin/uvicorn src.api.app:app`.

### Tests

```bash
uv run pytest                      # 204 tests, une dizaine de secondes, sans clé API
docker compose up -d postgres      # facultatif : active les 8 tests de persistance
```

Sans PostgreSQL joignable, les 8 tests de `tests/test_persistence.py` sont ignorés
(`skipped`) et les 196 autres doivent passer. Le corpus RAG de test (`data/corpus/`,
6 fiches) est versionné ; les autres données (`data/insee`, médias) ne le sont pas.

### Tableau de bord du projet

Après le lancement du serveur, ouvrir http://127.0.0.1:8000/projet. Il lit les fichiers
locaux et comporte cinq onglets : vue d'ensemble, pilotes citoyens (suivi en direct et
synthèse des passes), population, programmes, médias. La séance de la commission en
direct reste sur http://127.0.0.1:8000/.

### Données et pilote citoyens

```bash
.venv/bin/python -m scripts.collect_media                      # nouveaux articles des 81 médias
.venv/bin/python -m scripts.build_population --menages 2000    # citoyens tirés du recensement INSEE
.venv/bin/python -m scripts.run_citizen_pilot --hors-ligne     # essai gratuit, sans appel aux API
.venv/bin/python -m scripts.run_citizen_pilot --budget-usd 5 --exclure gemini   # appels payants
.venv/bin/python -m scripts.run_citizen_pilot --panel petits_modeles --concurrence 12 # petits modèles, OpenRouter
.venv/bin/python -m scripts.run_citizen_pilot --panel elargi --ancrage vote2022  # profils + vote au 1er tour 2022
.venv/bin/python -m scripts.run_citizen_pilot --panel elargi --ancrage vote2022+opinions  # + opinions réelles de l'électorat
.venv/bin/python -m scripts.compare_citizen_pilots runs/pilote_citoyens/<passe1> runs/pilote_citoyens/<passe2>
.venv/bin/python -m scripts.run_society_pilot --hors-ligne     # foyers entiers : essai gratuit
.venv/bin/python -m scripts.run_society_pilot --sujet L3 --modeles qwen3-235b   # effet du foyer sur le vote (payant)
.venv/bin/python -m scripts.compare_society_pilots runs/pilote_societe/<passe1> runs/pilote_societe/<passe2>
.venv/bin/python -m scripts.run_society_pilot --depuis runs/pilote_societe/<passe> --mode-vote public --tours 5   # même tour 0, vote public
.venv/bin/python -m scripts.run_society_pilot --depuis runs/pilote_societe/<passe> --prolonger --tours 5      # suite des mêmes débats
.venv/bin/python -m scripts.compare_society_pilots --leviers runs/pilote_societe/<passe1> runs/pilote_societe/<passe2>
.venv/bin/python -m scripts.build_article_set                  # jeu d'articles choisis + chapôs de la collecte
.venv/bin/python -m scripts.run_credulity_pilot --hors-ligne   # test de crédulité : essai gratuit
.venv/bin/python -m scripts.run_credulity_pilot --modeles qwen3-235b gpt-oss-120b   # 60 énoncés x sources x profils (payant)
.venv/bin/python -m scripts.compare_credulity_pilots runs/pilote_credulite/<passe1> runs/pilote_credulite/<passe2>
.venv/bin/python -m scripts.run_exposure_pilot --hors-ligne    # exposition aux articles : essai gratuit
.venv/bin/python -m scripts.run_exposure_pilot --sujet L3 --modeles qwen3-235b --reference runs/pilote_societe/<passe>   # vote après lecture (payant)
.venv/bin/python -m scripts.compare_exposure_pilots runs/pilote_exposition/<passe1> runs/pilote_exposition/<passe2>
```

Les panels de modèles sont dans `config/panels.yaml` (`defaut` : grands modèles ;
`petits_modeles` : séries de tailles Llama, Gemma, Qwen, gpt-oss et Mistral, toutes chez un
seul hébergeur fixé via OpenRouter, plus deux modèles servis aussi par Groq). Les modèles
`vertex/<nom>` (Gemini 3.5 flash et flash-lite, panel `elargi`) passent par Vertex AI et sont
facturés au compte Google Cloud : `VERTEX_API_KEY` et `VERTEX_PROJECT` dans `.env`, par exemple
`--modeles gemini-3.5-flash gemini-3.5-flash-lite`. La synthèse
compare chaque modèle aux Français : sondages et abstention INSEE, sources dans
`config/reference_humaine.yaml`.

Le pilote « société » prend des foyers entiers du recensement. Le tour 0 est joué une fois,
puis le débat repart des mêmes opinions dans trois réseaux : `inconnus` (on ne lit jamais
son foyer), `foyer_anonyme` (on le lit sans le savoir), `foyer` (le lien est écrit, par
exemple « ta conjointe »). Voir `src/population/network.py` et `src/analytics/society.py`.

Le recensement (`RP2022_indcvi.zip`) se télécharge sur https://www.insee.fr/fr/statistiques/8647104
et se place dans `data/insee/rp2022/`.

---

## Architecture

| Sous-système | Package | État |
|---|---|---|
| Schémas & Vote (`pour`/`contre`/`abstention`) | `src/models` | ✓ Opérationnel |
| Routeur Multi-LLM (LiteLLM + fallbacks) | `src/router` | ✓ Opérationnel |
| Pipeline RAG 3 couches + Corpus français (`data/corpus/`) | `src/rag` | ✓ Opérationnel |
| Orchestrateur de Commission | `src/orchestrator` | ✓ Opérationnel |
| Constructeur de prompts parlementaires | `src/agents` | ✓ Opérationnel |
| Moteur d'Analytics & Graphe de coalitions | `src/analytics` | ✓ Opérationnel |
| Persistance PostgreSQL asynchrone | `src/persistence` | ✓ Opérationnel |
| API FastAPI (REST + WebSocket + Export CSV/JSON) | `src/api` | ✓ Opérationnel |
| Dashboard D3.js Hémicycle Live | `frontend/` | ✓ Opérationnel |
| Moteur de scraping médias/institutions | `src/scraping` | Phase suivante |
