# Hémicycle 12 — La Commission Présidentielle

[![CI](https://github.com/yanimohellebi26/hemicycle-12/actions/workflows/ci.yml/badge.svg)](https://github.com/yanimohellebi26/hemicycle-12/actions/workflows/ci.yml)

> **In English.** Twelve AI commissioners (parties, unions, employers, institutions), served by several LLM providers and given public reports to read, debate a French bill and vote round by round. The research question behind it: what does a language model really simulate of an electorate? In a pilot with 100 simulated citizens, one model gave 35% support from the profile alone, 71% once it also saw neighbouring opinions, and 42% without the two on immigration. These are pilot runs, still to be confirmed. [Replay a recorded session](https://hemicycle-12.vercel.app). [Site in English](https://hemicycle-12.vercel.app/en.html).

**Démo en ligne : [hemicycle-12.vercel.app](https://hemicycle-12.vercel.app)**, sans clé ni
installation : deux séances réelles rejouées, une séance en direct sur l'un des cinq projets de
loi (quand le serveur a sa clé Gemini), le graphe de qui réagit à qui, les mesures tour par
tour, le moteur agentique (routeur LiteLLM, repli, contrat JSON, RAG), la société de 100
citoyens simulés et les résultats des pilotes du mémoire.

Simulation multi-agents de délibération législative et présidentielle française : **12 commissaires IA** (propulsés par 7 providers LLM hétérogènes) débattent et votent (`pour` / `contre` / `abstention`) en tours structurés sur les projets de loi phares de la présidentielle. En configuration C, chacun reçoit par RAG des extraits exacts de rapports publics français, qu'il cite avec leur page et leur URL.

Les dynamiques d'opinion et de coalition sont mesurées à chaque tour : convergence et polarisation des opinions signées (le vote donne le camp, la conviction la distance au neutre), entropie de Shannon des convictions, et graphe des réactions (PageRank, communautés de Louvain).

La même base de code fait aussi débattre des **citoyens simulés** (profils tirés du recensement INSEE, foyers, réseaux, articles de presse) pour mesurer ce que les LLM simulent vraiment de l'électorat français : c'est le sujet du mémoire en cours.

## Démo : une séance de la commission

![Séance en direct : 12 commissaires débattent et votent sur le projet de loi L1 en 3 tours](docs/images/seance-en-direct.gif)

*Séance réelle enregistrée le 10 décembre 2026 (Chrome headless, une image par seconde) :
projet de loi L1 (retraites), 3 tours, les 12 commissaires joués par un seul modèle,
`openrouter/qwen/qwen3-235b-a22b-2507` servi par DeepInfra (personas et RAG inchangés).
36 réponses valides sur 36, scrutin final 5 pour, 7 contre. La séance a duré 1 min 13 s ;
l'animation (49 s) raccourcit les attentes des modèles et affiche le temps réel écoulé, puis
fait défiler le compte-rendu. Pour la rejouer (appels payants) :*

```bash
uv run python scripts/serve.py --modele openrouter/qwen/qwen3-235b-a22b-2507 --hebergeur deepinfra
# -> http://127.0.0.1:8000 : L1, 3 tours et 12 commissaires par défaut, « Ouvrir la séance »
```

**Séance en direct sur le site.** Le visiteur choisit un des cinq projets de loi de
`config/topics.yaml` ; les douze commissaires prennent la parole l'un après l'autre, dans un ordre
tiré au sort, et chacun lit ceux qui ont parlé avant lui. Tous sont joués par
`gemini-3.5-flash`, sans document. L'orchestrateur, les personas, le contrat JSON et les mesures
sont ceux du projet ; `src/live/` ajoute un client Gemini léger et la route `/api/direct`, qui
renvoie un événement JSON par ligne. Le 23 décembre 2026, deux séances d'essai sur L3 ont duré
45 s chacune et coûté 0,054 $ et 0,045 $, avec 12 réponses valides sur 12.

La clé reste côté serveur et le choix est fermé, sans texte libre. Chaque adresse IP a droit à
3 séances par heure et le site à 20 par jour, soit environ 1 $ (`LIVE_PER_HOUR`, `LIVE_PER_DAY`) ;
ces compteurs vivent en mémoire : ce plafond vaut par instance, pas pour tout le site. Une
séance est coupée à 75 s. Sans clé, la page n'ouvre pas le direct ; à la limite ou en cas de
panne, elle dit pourquoi et rejoue la séance enregistrée.

```bash
uv run python -m scripts.serve_site              # -> http://127.0.0.1:8001, avec la clé Vertex de .env
uv run python -m scripts.serve_site --sans-cle   # le repli
```

**Relecture sans clé et site de démo.** La page de séance sait aussi rejouer une séance
réelle enregistrée, sans API ni appel de modèle : avec `?relecture`, quand aucune API ne
répond, ou sur le site statique. Deux séances sont publiées, sur L1 et en 3 tours :

| Séance | Configuration | Réponses valides | Durée | Scrutin final |
| --- | --- | --- | --- | --- |
| 22 décembre 2026 | C : les 12 modèles de `config/agents.yaml` et le corpus documentaire | 35 sur 36, aucun repli | 3 min 29 s | 3 pour, 7 contre, 1 abstention |
| 13 décembre 2026 | A : Qwen3-235B pour les 12 commissaires, sans document | 36 sur 36 | 3 min 37 s | 7 pour, 5 contre |

Dans la séance C, 56 citations sur 57 sont retrouvées mot pour mot dans les extraits fournis ;
elle a coûté 0,15 $. Les deux séances diffèrent par les modèles et par les documents, et chacune
n'est publiée qu'en un exemplaire : leur écart ne mesure donc l'effet ni des uns ni des autres. La
réponse manquante est celle du n° 12 (Llama 3.3 70B), qui a omis son vote au dernier tour, même
après une relance. Deux essais complets avaient précédé cette séance, écartés pour un défaut de
réglage : un modèle de repli avait répondu dans l'un (scrutin final 6 pour, 6 contre), une
réponse avait été coupée par une limite de jetons dans l'autre (3 pour, 7 contre, 1 abstention).

**Variabilité.** La même séance L1, rejouée à l'identique, ne donne pas toujours le même scrutin
(vote final, trois séances par configuration) :

| Configuration | Séance 1 | Séance 2 | Séance 3 | Commissaires au même vote les trois fois |
| --- | --- | --- | --- | --- |
| A : Qwen3-235B, sans document | 6 pour, 6 contre | 7 pour, 5 contre | 6 pour, 6 contre | 11 sur 12 |
| C : 12 modèles et corpus | 3 pour, 7 contre, 1 abstention | 6 pour, 6 contre | 5 pour, 6 contre, 1 abstention | 8 sur 12 |

Chaque configuration a donné au moins un 6 contre 6 : l'écart entre les deux séances publiées peut venir du
seul hasard. Trois séances sur une seule loi ne suffisent pas à en chiffrer l'ampleur. La première
séance C est celle du 22 décembre 2026, avec les mêmes réglages ; les autres sont du 25. Une séance
C de plus est écartée, selon une règle fixée avant les passes : le plafond de la clé OpenRouter
avait été atteint et des modèles de repli y ont répondu pour cinq commissaires. Les six séances
du 25 décembre ont coûté 0,51 $. Tous les votes : [docs/variabilite_L1.json](docs/variabilite_L1.json).

Le site réunit une page de présentation
(`site/` : séance, graphe des réactions, moteur agentique, société simulée, résultats,
méthode et architecture), ces séances (`seance.html`) et l'onglet Résultats du tableau de
bord (`projet.html`, en mode statique : les autres onglets lisent `runs/`, qui n'est pas
publié).
Vercel le reconstruit à chaque push sur `main` (`vercel.json`) ; seule la fonction de la séance
en direct installe des dépendances (`api/requirements.txt`).

```bash
uv run python -m scripts.record_demo --modele openrouter/qwen/qwen3-235b-a22b-2507 \
    --hebergeur deepinfra              # séance A (36 appels payants) -> frontend/seance-demo.json
uv run python -m scripts.record_demo --rag --sans-repli \
    --sortie frontend/seance-heterogene.json   # séance C (36 appels payants, 7 fournisseurs)
uv run python -m scripts.record_demo --recalculer   # mesures d'une séance enregistrée, sans appel
uv run python -m scripts.repeat_session --rag --plafond-usd 0.80   # trois séances C identiques (payant)
uv run python -m scripts.repeat_session --synthese  # docs/variabilite_L1.json, sans appel
uv run python scripts/serve.py         # -> http://127.0.0.1:8000/?relecture
python3 -m scripts.build_demo_site     # -> dist/hemicycle-12/ (présentation, séance, résultats)
python3 -m http.server -d dist/hemicycle-12 8001   # aperçu local du site
```

![Tableau de bord du projet, onglet Résultats](docs/images/tableau-de-bord-resultats.png)

*Tableau de bord `/projet`, onglet Résultats (capture du 10 décembre 2026, sur les passes locales des pilotes).*

## Résultats chiffrés

Recalculés le 10 décembre 2026 à partir des données sources, sans nouvel appel de modèle.
Les passes LLM sont conservées localement dans `runs/` (hors dépôt). Un seul tirage par
modèle, température 0,7 : ce sont des résultats de pilote, à confirmer.

1. **Le modèle ne devine pas le vote avec le profil seul : il le déduit d'une opinion voisine
   ajoutée au profil.** Projet de loi immigration
   (L3), 100 citoyens, Llama 3.3 70B : **35 %** de « pour » avec le profil seul, **71 %**
   quand on ajoute le vote de 2022 et des opinions tirées selon les sondages de son
   électorat (Français : 77 %). Sans les deux opinions sur l'immigration, il retombe à
   **42 %** : le gain vient d'une réponse voisine de la question, pas de la structure des
   opinions. Synthèse produite par `scripts/compare_citizen_pilots`.
2. **Le logement est un stéréotype des modèles.** Gemini 3.5 flash, même projet de loi,
   premier tour : **94 %** de « pour » chez les propriétaires d'une maison (n = 67),
   **36 %** chez les locataires HLM (n = 11), soit 58 points d'écart. Chez les Français
   (Baromètre d'opinion de la DREES 2025, 4 002 personnes, pondéré), l'accord avec « Il y
   a trop d'immigrés » est de **70 %** chez les propriétaires (n = 917) et de **65 %** chez
   les locataires HLM (n = 336), soit 5 points. Les questions diffèrent (vote sur un projet
   de loi contre accord avec une opinion) ; un audit posera à des modèles ouverts
   les questions exactes du baromètre, sur le profil de vrais répondants. Son
   [protocole](PROTOCOLE_AUDIT_DREES.md), son script et ses références sans modèle de
   langage sont prêts ; les passes n'ont pas encore été lancées.

Détails, limites et autres résultats : [BILAN_ET_ORIENTATIONS.md](BILAN_ET_ORIENTATIONS.md)
et [QUESTIONS_DE_RECHERCHE.md](QUESTIONS_DE_RECHERCHE.md).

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
| 1 | **La Gauche de Rupture (LFI / NFP)** | `openai/gpt-5.4-mini` | VIe République, planification écologique, retraite à 60 ans, ISF climatique |
| 2 | **Le Social-Démocrate Européen (PS / Place Publique)** | `mistral/ministral-14b-latest` | Justice fiscale, services publics, dialogue social, souveraineté européenne |
| 3 | **L'Écologiste Politique (Les Écologistes)** | `openrouter/x-ai/grok-4.3` | Budgets carbone HCC/GIEC, sobriété, rénovation thermique, éco-conditionnalité |
| 4 | **Le Bloc Central Présidentiel (Renaissance / MoDem / Horizons)** | `anthropic/claude-haiku-4-5` | Politique de l'offre, plein-emploi, réindustrialisation décarbonée, maîtrise budgétaire |
| 5 | **La Droite Républicaine (LR)** | `openrouter/google/gemma-3-27b-it` | Autorité régalienne, baisse des charges et dépenses, valeur travail, nucléaire |
| 6 | **La Droite Nationale (Rassemblement National)** | `vertex/gemini-3.5-flash` | Priorité nationale, référendum immigration, TVA énergie, France périphérique |
| 7 | **Le Souverainiste Gaulliste & Industriel** | `openrouter/qwen/qwen3-235b-a22b-2507` | Indépendance stratégique, colbertisme, EDF 100% public, sortie du marché européen de l'électricité |
| 8 | **Le Constitutionnaliste (Conseil d'État / Conseil Constitutionnel)** | `deepseek/deepseek-flash` | Conformité au bloc de constitutionnalité (DDHC 1789, Préambule 1946, art. 11/89) et droit européen |
| 9 | **Le Magistrat Financier (Cour des Comptes / OFCE)** | `groq/openai/gpt-oss-120b` | Chiffrage en Md€, déficit public, trajectoire de dette (113 % PIB), multiplicateurs INSEE/OFCE |
| 10 | **Le Syndicaliste (Intersyndicale Salariés & Services Publics)** | `mistral/mistral-large-latest` | Pénibilité, salaires, cotisations sociales par répartition, conditions de travail |
| 11 | **Le Représentant Patronal (MEDEF / CPME)** | `openrouter/z-ai/glm-4.7` | Compétitivité des PME/ETI, coût du travail, fiscalité de production, stabilité normative |
| 12 | **Le Citoyen de la France Périphérique** | `openrouter/meta-llama/llama-3.3-70b-instruct` | Reste à vivre, prix du carburant et de l'électricité, déserts médicaux, défiance politique |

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

# 3. Infrastructure optionnelle (PostgreSQL + Qdrant)
docker compose up -d

# 4. Vérifications et tests
uv run ruff check .
uv run pytest

# 5. Lancer un débat test (3 commissaires, 2 tours) ou le Dashboard Live
uv run python scripts/smoke_debate.py --modele openrouter/qwen/qwen3-235b-a22b-2507 --hebergeur deepinfra
uv run python scripts/serve.py   # -> http://127.0.0.1:8000
```

Sans `--modele`, chaque commissaire utilise son modèle de `config/agents.yaml`, ce qui demande
une clé pour chacun des sept fournisseurs ; `uv run python -m scripts.smoke_router --tous
--replis` vérifie que les douze modèles et leurs replis répondent. `--modele` fait jouer les
commissaires choisis par un seul modèle, sans repli (persona et RAG inchangés) : le débat
ci-dessus fait 6 appels. `scripts/serve.py` accepte les mêmes options `--modele` et
`--hebergeur` pour faire jouer les 12 commissaires de la séance en direct par un seul modèle.

Sans `uv`, l'environnement du projet suffit : remplacer `uv run` par `.venv/bin/`,
par exemple `.venv/bin/python scripts/serve.py` ou `.venv/bin/uvicorn src.api.app:app`.

### Tests

```bash
uv run pytest                      # 286 tests, moins d'une minute, sans clé API
docker compose up -d postgres      # facultatif : active les 8 tests de persistance
```

Sans PostgreSQL joignable, les 8 tests de `tests/test_persistence.py` sont ignorés
(`skipped`) et les 278 autres doivent passer. Le corpus RAG (`data/corpus/`) est
versionné ; les autres données (`data/insee`, médias) ne le sont pas.

### Corpus documentaire (RAG)

`data/corpus/` contient 171 extraits recopiés mot pour mot de 18 documents publics (COR, Cour
des comptes, HCFP, CPO, Insee, France Stratégie, CRE, RTE, Conseil constitutionnel, Assemblée
nationale, CEVIPOF, Ipsos). Chaque fiche donne l'URL du PDF, la date de consultation et son
empreinte SHA-256 ; chaque extrait donne sa page. Aucune phrase n'est ajoutée ; `[...]` marque
une coupe. Le 22 décembre 2026, ces extraits ont remplacé six synthèses sans source.

```bash
uv run python -m scripts.verify_corpus    # retrouve chaque extrait à sa page dans le PDF (pdftotext requis)
uv run python -m scripts.smoke_rag        # extraits proposés pour chaque projet de loi, avec leur URL
```

L'URL affichée vient toujours du corpus, jamais du modèle : une citation que l'on ne retrouve
pas mot pour mot dans les extraits fournis est signalée comme telle (`src/rag/grounding.py`).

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

```mermaid
flowchart LR
    subgraph CFG["config/ (YAML)"]
        AG["agents.yaml<br/>12 commissaires"]
        TP["topics.yaml<br/>5 projets de loi"]
        PN["panels.yaml<br/>modèles des pilotes"]
    end
    CORPUS["data/corpus<br/>171 extraits sourcés"] --> RAG["src/rag<br/>index + rerank facultatif"]
    AG --> ORCH
    TP --> ORCH
    RAG --> ORCH["src/orchestrator<br/>tours, votes, interpellations"]
    ORCH --> PB["src/agents<br/>prompts parlementaires"]
    PB --> RT["src/router (LiteLLM)<br/>OpenAI, Anthropic, Gemini / Vertex,<br/>Mistral, DeepSeek, Groq, OpenRouter"]
    RT --> ORCH
    ORCH --> AN["src/analytics<br/>convergence, polarisation,<br/>entropie, PageRank, Louvain"]
    ORCH --> DB[("PostgreSQL<br/>src/persistence")]
    AN --> API["src/api (FastAPI)<br/>REST + WebSocket"]
    DB --> API
    API --> LIVE["frontend/index.html<br/>séance en direct (D3)"]
    API --> DASH["frontend/projet.html<br/>tableau de bord"]
    SRC["INSEE RP2022, DREES 2025,<br/>81 médias"] --> POP["src/population<br/>citoyens, foyers, réseaux"]
    POP --> PIL["scripts/run_*_pilot<br/>citoyens, société,<br/>crédulité, exposition"]
    PN --> PIL
    PIL --> ORCH
    PIL --> RUNS["runs/<br/>manifestes, réponses, synthèses"]
    RUNS --> DASH
```

| Sous-système | Package | État |
|---|---|---|
| Schémas & Vote (`pour`/`contre`/`abstention`) | `src/models` | ✓ Opérationnel |
| Routeur Multi-LLM (LiteLLM + fallbacks) | `src/router` | ✓ Opérationnel |
| Pipeline RAG 3 couches + 18 documents publics sourcés (`data/corpus/`) | `src/rag` | ✓ Opérationnel |
| Orchestrateur de Commission | `src/orchestrator` | ✓ Opérationnel |
| Constructeur de prompts parlementaires | `src/agents` | ✓ Opérationnel |
| Moteur d'Analytics & Graphe de coalitions | `src/analytics` | ✓ Opérationnel |
| Persistance PostgreSQL asynchrone | `src/persistence` | ✓ Opérationnel |
| API FastAPI (REST + WebSocket + Export CSV/JSON) | `src/api` | ✓ Opérationnel |
| Dashboard D3.js Hémicycle Live | `frontend/` | ✓ Opérationnel |
| Moteur de scraping médias/institutions | `src/scraping` | Phase suivante |

---

## Licence

Code sous licence [MIT](LICENSE). Les données externes gardent leur propre licence
(INSEE, Baromètre d'opinion de la DREES : Licence Ouverte 2.0) et ne sont pas versionnées.
