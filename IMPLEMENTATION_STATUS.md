# Premier jalon — 13 novembre 2026

## Réalisé

- Suppression du plafond de 12 dans les identifiants, les destinataires et le
  seuil de convergence. La configuration d'exemple reste à 12 participants.
- Validation des populations non vides, des identifiants uniques et des seuils
  compatibles, y compris avant la création des tâches API.
- Exécution par lots bornés, horizon fixe optionnel, voisinage reproductible et
  historique limité optionnels. Tous les participants d'un tour voient seulement
  les tours antérieurs, indépendamment de leur ordre d'exécution dans les lots.
- Erreurs distinctes des abstentions, export de leur motif et comptage séparé.
- Statistiques de convergence appariées par identifiant et changements de vote
  calculés uniquement sur des tours consécutifs observés.
- Gestion des indices non calculables dans les exports, agrégations et interface.
- Masquage du champ vote dans le transcript en mode secret. Cela ne constitue
  pas un filtre sémantique sur les déclarations libres des agents.
- Pilote hors API : population technique, budget d'appels synthétiques,
  manifeste avec empreintes, journal par tour, rapport et refus d'écrasement.
- Environnement Python 3.12 installé ; extra SQLAlchemy asyncio déclaré.

## Vérification

- Suite pytest : 110 tests réussis, 8 ignorés car PostgreSQL est indisponible.
- `ruff check .` : aucune erreur.
- `git diff --check` : aucune erreur d'espacement.
- 1 000 agents × 3 tours : 3 000 réponses, 0 manquante, maximum 2 717 caractères
  de prompt ; rapport `runs/offline/ebd18f1b2d8ac970/report.json`.
- 10 000 agents × 3 tours : 30 000 réponses, 0 manquante, maximum 2 739 caractères
  de prompt ; rapport `runs/offline/7b7487cc6c242902/report.json`.
- Tests additionnels : erreurs injectées, panne du routeur, concurrence bornée,
  reproductibilité des fichiers, refus d'écrasement et validation des populations.

Ces essais utilisent des réponses déterministes fabriquées par le logiciel.
Ils ne mesurent ni la qualité des débats, ni le débit des fournisseurs, ni les
coûts d'une expérience LLM. Aucun appel d'inférence payant n'a été lancé.
Le modèle de persistance JSON conserve les nouveaux champs par construction et
le round-trip JSON est testé ; l'intégration PostgreSQL reste à vérifier.

## Prochain jalon

1. Registre de modèles avec capacités et paramètres effectifs, budget monétaire
   bloquant et politique explicite de replis pour les expériences contrôlées.
2. Profils synthétiques sociaux/personnalités séparés de l'affectation des modèles.
3. Accès documentaire par agent, corpus figés et provenance des extraits.
4. Rôles candidats/citoyens/information et scrutin présidentiel distinct du
   scrutin législatif actuel.
5. Pilote avec de vrais modèles sur un petit panel et mesure du coût avant montée
   en charge ; persistance vérifiée, reprise et quotas partagés ensuite.

Limites actuelles : état complet en mémoire, journal par tour sans reprise
automatique, analyses de graphes existantes non dimensionnées pour les grands
réseaux denses, tableau de bord historique adapté aux petits panels. Le pilote
de charge n'exécute pas ces analyses de graphe ni le rendu du tableau de bord.
Les tests de charge ne justifient donc pas encore une expérience complète à
10 000 agents LLM.

## Fournisseurs et crédits — état au 13 novembre 2026

Vérifié par un appel minimal à chaque fournisseur (coût négligeable).

| Fournisseur | État | Remarque |
|---|---|---|
| DeepSeek | Crédit : 1,89 $ | Modèles : `deepseek-flash`, `deepseek-v4-pro` |
| OpenRouter | Crédit : 2,49 $ sur 5 $ | Modèles `:free` souvent saturés (429) |
| OpenAI | Crédit disponible, montant non lisible par API | 5 000 req/min, 2 M tokens/min |
| Anthropic | Crédit disponible, montant non lisible par API | 10 000 req/min, 12 M tokens/min |
| Mistral | Crédit disponible, montant non lisible par API | 3 000 req/min, 2 M tokens/min |
| Gemini | Fonctionne (offre actuelle) | `gemini-2.5-flash-lite` fermé aux nouveaux utilisateurs |
| Groq | Offre gratuite | 8 000 tokens/min : insuffisant pour des débats |
| HuggingFace | Compte gratuit, jeton « read » | Crédits gratuits très faibles |
| Cerebras | **Sans crédit** (HTTP 402) | Inutilisable sans recharge |

### Modèles de `config/agents.yaml` qui n'existent plus

À remplacer avant tout run réel :

| Modèle actuel | Remplacement proposé |
|---|---|
| `groq/llama-3.1-8b-instant` | `groq/openai/gpt-oss-20b` |
| `groq/llama-3.3-70b-versatile` | `groq/openai/gpt-oss-120b` |
| `groq/meta-llama/llama-4-scout-17b-16e-instruct` | `groq/qwen/qwen3.8-27b` |
| `groq/qwen/qwen3-32b` | à choisir hors Cerebras (sans crédit) |
| `groq/gemma2-9b-it` | `gemini/gemma-4-31b-it` |
| `mistral/open-mistral-nemo` | `mistral/ministral-14b-latest` |
| `deepseek/deepseek-chat`, `openrouter/deepseek/deepseek-chat-v3-0324:free` | `deepseek/deepseek-flash` |

Vu les limites de Groq, ses agents devraient plutôt passer sur Mistral,
DeepSeek ou OpenAI.

### Crédits Google Cloud : Gemini par Vertex AI (17 novembre 2026)

- Essai gratuit Google Cloud **activé le 17/11/2026** : 300 €, valables 90 jours (jusqu'à mi-février 2027).
- **La clé AI Studio (`GEMINI_API_KEY`) ne peut pas utiliser ce crédit.** La documentation de facturation d'AI Studio l'exclut pour les comptes ouverts après le 2 mars 2026.
  - Relier le projet de la clé au compte d'essai l'a laissée en offre gratuite.
  - Une nouvelle clé est tombée en prépayé à 0 € (HTTP 402).
- **Voie retenue : Vertex AI**, produit Google Cloud couvert par le crédit.
  - Projet `avid-sunset-515018-h0`, région `global`.
  - API « Agent Platform API » (ex-Vertex AI API) activée.
  - Clé `VERTEX_API_KEY` liée au compte de service `hemicycle-vertex-314@…`, qui a le rôle `roles/aiplatform.user`.
  - La règle d'organisation `iam.managed.disableServiceAccountApiKeyCreation` est levée sur ce projet seulement.
- Modèles servis en `global` le 17/11/2026 : gemini-3.5-flash, gemini-3.5-flash-lite, gemini-3-flash-preview, gemini-3.1-pro-preview. Les Gemini 2.x renvoient 404, comme les régions us-central1 et europe-west1.
- Capacité partagée, sans quota fixe : les rafales reçoivent des 429 qui passent en quelques secondes.
- **Vérification à faire** : que le crédit est bien débité. La facturation Google a environ 24 h de retard (Facturation → Crédits).
- Prérequis avant 100 000 agents :
  - mesurer le coût réel par appel sur un run de 10 000 agents ;
  - état hors mémoire et reprise des runs interrompus ;
  - prédiction par lots de Vertex, environ moitié prix.

## Gemini par Vertex AI dans le routeur — 17 novembre 2026

- **Code.**
  - `src/router/litellm_router.py` : un modèle `vertex/<nom>` passe par le client Gemini de LiteLLM, pointé sur l'adresse Vertex du projet. La requête et l'en-tête `x-goog-api-key` sont les mêmes ; le coût est calculé sur le barème Gemini. Les modèles Vertex ont au moins 6 tentatives, avec une attente plafonnée à 60 s. Une clé ou un projet manquant échoue tout de suite, sans relance. `served_by` vaut `vertex`.
  - `src/settings.py` : `VERTEX_API_KEY`, `VERTEX_PROJECT`, `VERTEX_LOCATION` (défaut `global`).
  - `SystemConfig.reasoning_effort` et `PanelModel.effort_raisonnement` : budget de raisonnement caché. Il est transmis à LiteLLM et apparaît dans l'identifiant du modèle (`#raisonnement-minimal`).
  - `config/panels.yaml`, panel `elargi` : `gemini-3.5-flash` (effort `minimal`, 1 500 jetons, sinon il raisonne jusqu'à couper sa réponse) et `gemini-3.5-flash-lite`.
  - Espacement de 0,5 s entre deux appels Vertex dans les pilotes (`MIN_INTERVAL_S`), désormais appliqué aussi au test de crédulité.
- **Vérification réelle** (vote d'une citoyenne sur L3, 10 appels par modèle) : 10 JSON complets sur 10 pour chaque modèle.
  - gemini-3.5-flash : environ 0,0009 $ par appel, deux 429 repris ;
  - gemini-3.5-flash-lite : environ 0,0002 $ par appel, aucun 429.
- **Tests** : 5 tests ajoutés dans `tests/test_router.py`. Suite complète : 185 réussis, 8 ignorés.

## Données collectées — 13 novembre 2026

- **Programmes présidentiels 2027.** `data/programmes/` (local, ignoré par git) :
  - fichiers d'origine dans `raw/`, texte extrait dans `texte/` (format du corpus RAG), `manifest.json` et `README.md` ;
  - 26 candidats ; programme 2027 complet pour LFI (*L'Avenir en commun*, 5e éd.), les Écologistes et Les Patriotes ;
  - les autres candidats n'ont publié qu'un programme partiel, des propositions ou un document ancien ;
  - **à faire à la main** : le PDF des Écologistes (site protégé, Internet Archive limitait les requêtes), voir le README.
- **Médias.** Collecte incrémentale des nouveaux articles (titres et chapôs) :
  - `config/medias.yaml` recense 81 médias aux flux vérifiés ;
  - `src/scraping/media.py` contient le collecteur, `scripts/collect_media.py` la commande, `tests/test_media_scraping.py` 5 tests hors ligne ;
  - premier passage : 3 104 articles de 80 médias ; Sud Ouest est passé derrière une protection anti-robots entre le test et la collecte.
- **Flux cassés dans `config/sources.yaml`** (test du 13 nov. 2026) :
  - Les Échos : 403 ;
  - Vie-publique : l'URL ne renvoie pas un flux ;
  - Conseil constitutionnel et blog de l'OFCE : 404 ;
  - Fondation Jean-Jaurès : rien de publié depuis sept. 2024.
  - Remplacements trouvés : Cour des comptes `https://www.ccomptes.fr/fr/rss/general`, Haut Conseil pour le Climat `https://www.hautconseilclimat.fr/feed/`.

## Population de citoyens — 13 novembre 2026

- **Source.** Recensement INSEE 2022, fichier « individus localisés au canton-ou-ville » :
  - `data/insee/rp2022/RP2022_indcvi.zip` (531 Mo, SHA-256 `437d1432…3bddf3c`) et son dictionnaire `varmod_indcvi_2022.csv` ;
  - local, ignoré par git ;
  - page : https://www.insee.fr/fr/statistiques/8647104.
- **Code.**
  - `src/population/census.py` : lecture en flux et tirage pondéré de ménages entiers ;
  - `src/population/profiles.py` : profils et liens familiaux ;
  - `src/population/render.py` : fiche et récit, sans LLM ;
  - `scripts/build_population.py` : la commande ;
  - `tests/test_population_profiles.py` : 4 tests hors ligne.
- **Premier tirage.**
  - `python -m scripts.build_population --menages 2000 --graine 42` donne 2 000 ménages, 4 239 personnes et 3 098 électeurs potentiels ;
  - 82 s et 80 Mo de mémoire ;
  - écart au recensement inférieur à 0,04 (distance de variation totale) sur les 10 variables comparées.
- **Reste à faire.**
  - appariement statistique : revenu, patrimoine, religion, valeurs, vote 2022 ;
  - réseau hors ménage (mode territorial) ;
  - vieillissement de 2022 à 2027 ;
  - branchement des profils sur `SystemConfig` et l'orchestrateur.
  - Voir `DONNEES_ET_PROFILS.md`.

## Profils branchés dans l'orchestrateur — 13 novembre 2026

- **Nouveau cadre** `DebateConfig.frame` :
  - valeurs `"commission"` (défaut, inchangé) ou `"panel_citoyen"` ;
  - en mode citoyen, le prompt présente un groupe de discussion de citoyens tirés au sort avant un référendum ;
  - les intervenants s'appellent « Participant » dans le compte rendu ;
  - l'abstention est définie comme « ne pas aller voter ou voter blanc ».
- **`src/population/agents.py`** :
  - un citoyen devient un agent, son récit (sans LLM) sert de prompt système (version `citoyen-v1`, empreinte dans le manifeste) ;
  - tirage des électeurs par quotas âge x diplôme, un par ménage ;
  - affectation équilibrée des modèles pour les runs mixtes ;
  - **aucun modèle de repli** : une panne est une réponse manquante, jamais une substitution.
- **`scripts/run_citizen_pilot.py`** :
  - contrôle préalable de chaque modèle ;
  - un run homogène par modèle, puis un run mixte ;
  - suivi du coût par run, appels Gemini espacés (offre gratuite) et plafond de budget ;
  - option `--hors-ligne` gratuite.
- **Sorties** : `runs/pilote_citoyens/<horodatage>/`, avec `rapport.md`, `reponses.csv`, `resume.json`, `manifest.json`.
- **Analyse** dans `src/analytics/citizen_pilot.py`.
- **Tests** : `tests/test_citizen_pilot.py`, 5 tests dont un pilote complet hors ligne. La suite complète passe (124 réussis, 8 ignorés).

## Pilote citoyens : résultats du 13 novembre 2026

- **Plan** :
  - 24 électeurs tirés par quotas âge x diplôme dans `data/population/france_2000m_g42` ;
  - mesure L1 (retraite à 60 ans) ;
  - 3 tours, vote secret, température 0,7, sans RAG ;
  - un run par modèle avec tous les citoyens joués par ce modèle, plus un run mixte.
- **Passes** : `runs/pilote_citoyens/20261113_205332` (1,38 $) et `20261113_210709` (1,73 $), soit 3,11 $ au total.
- **Modèles écartés** :
  - gemini-2.5-flash : offre gratuite plafonnée à 20 requêtes par jour, d'où `--exclure gemini` ;
  - mistral-large-latest dans la passe 1 : il raisonne en interne, la limite de 900 jetons produisait des réponses vides ; corrigé à 4 000 jetons pour la passe 2.
- **Synthèse** (`runs/pilote_citoyens/synthese_20261113_213245.md`) :
  - accord moyen entre deux tirages du **même** modèle : 0,885 ;
  - accord moyen entre deux modèles **différents** : 0,62 ;
  - société mixte : 87,5 % des citoyens votent comme le même modèle dans une société homogène.
- **Votes finaux** (deux passes réunies, pour / contre / abstention) :

  | Modèle | Pour | Contre | Abstention |
  |---|---|---|---|
  | gpt-5-mini | 42 | 6 | 0 |
  | glm-4.7 | 38 | 9 | 1 |
  | deepseek-flash | 36 | 11 | 1 |
  | mistral-large (passe 2 seulement) | 21 | 3 | 0 |
  | claude-haiku-4-5 | 6 | 33 | 9 |

- **Lecture** : pilote de faisabilité (24 citoyens, une mesure, deux tirages). Ce sont des signaux à confirmer, pas des résultats. Voir QUESTIONS_DE_RECHERCHE.md, « Premiers signaux ».

## Tableau de bord web — 13 novembre 2026

- **Lancement** : `.venv/bin/uvicorn src.api.app:app` (ou `uv run …`), puis http://127.0.0.1:8000/projet.
- **Pages** :
  - `frontend/projet.html` : cinq onglets (vue d'ensemble, pilotes citoyens, population, programmes, médias) ;
  - la séance en direct reste sur `/`.
- **API en lecture seule** : `src/api/project.py`, routes `/api/vue-ensemble`, `/api/pilotes[/{nom}]`, `/api/syntheses[/{nom}]`, `/api/populations[/{nom}[/citoyens]]`, `/api/programmes`, `/api/medias[/articles]`. Les noms de fichiers sont vérifiés (pas de remontée de dossier).
- **Suivi en direct** : un pilote en cours écrit `plan.json` au départ, puis un fichier `<run>.rounds.jsonl` par run, tour par tour. La page relit toutes les 10 secondes.
- **Visualisations** :
  - votes pour (bleu), contre (orange), abstention (gris), palette validée pour les daltoniens en clair et en sombre ;
  - infobulles au survol et au clavier, tableau sous chaque graphique.
- **Tests** : `tests/test_project_api.py`, 10 tests. Suite complète : 134 réussis, 8 ignorés.

## Petits modèles et référence humaine — 14 novembre 2026

- **Panels configurables** : `config/panels.yaml`, option `--panel` de `scripts/run_citizen_pilot.py`.
  - `defaut` : les grands modèles du 13 novembre.
  - `petits_modeles` : 14 modèles à poids ouverts en séries de tailles (Llama 8B/70B, Gemma 4B/12B/27B, Qwen 14B/32B/235B, gpt-oss 20B/120B, Mistral 12B/24B).
- **Hébergeur fixé** :
  - via OpenRouter, avec `provider.order` et `allow_fallbacks: false` (champ `provider_routing` de `SystemConfig`) ;
  - l'hébergeur qui a réellement servi chaque appel est noté (`servi_par` dans le manifeste) ;
  - 100 % des appels ont été servis par l'hébergeur demandé.
- **Passes** :
  - `runs/pilote_citoyens/20261113_231213` (13 modèles + run mixte, 1 065 appels, 0,30 $) ;
  - `20261113_232740` (Mistral Small 24B seul : limite de débit au premier contrôle, 0,015 $) ;
  - `20261113_233929` (second tirage des 14 modèles + run mixte, 1 137 appels, 0,31 $).
  - gemma-3-4b est écarté de la synthèse dans les deux tirages (moins de 80 % de réponses finales, à cause de JSON invalides).
- **Référence humaine** (`config/reference_humaine.yaml`, `src/analytics/human_baseline.py`) :
  - sondages Elabe et Fondation Jean-Jaurès pour L1 à L5, avec la question exacte, les dates, le lien et le niveau de correspondance (« approchée » ou « composante ») ;
  - abstention INSEE par âge et diplôme (Insee Première n° 1929) ;
  - PDF copiés dans `data/reference/sondages/brut/`.
- **Synthèse des 5 passes** : `runs/pilote_citoyens/synthese_20261113_235247.md`. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Petits modèles et écart aux Français ».
  - Nouvelles sections : écart aux Français, taille par famille, mêmes poids chez deux hébergeurs.
  - Le tableau de bord affiche ces vues dans la carte de synthèse.
- **Tests** : `tests/test_human_baseline.py` (7 tests) et 2 tests de routeur. Suite complète : 143 réussis, 8 ignorés.

## Pilote élargi, étape 1 — 14 novembre 2026

- Panel `elargi` (`config/panels.yaml`), 100 citoyens, `--voisins 23`, 3 tours, L1 et L3.
- **Passes L1** : `runs/pilote_citoyens/20261114_010859` (6 modèles, 0,68 $), `20261114_095136` et `20261114_095831` (3 petits modèles, 0,12 $ chacune).
- **Passes L3** : `20261114_013501` (deepseek-flash, 0,30 $), `20261114_100343` (5 modèles OpenRouter, 0,34 $), `20261114_101851` et `20261114_102314` (3 petits modèles, 0,11 $ chacune).
- **Synthèses** : `synthese_20261114_102737_L1.md` et `synthese_20261114_102737_L3.md`. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Pilote élargi ».
- **Correctifs** :
  - aucun dossier de passe n'est créé quand aucun modèle ne répond ;
  - le nom des synthèses porte la mesure (`synthese_<horodatage>_<sujets>`) et deux synthèses lancées dans la même seconde ne s'écrasent plus.
- La clé OpenRouter du projet a désormais un plafond de 15 $ (`/api/v1/key` pour le reste disponible).

## Étape 2 et ancrage politique — 14 novembre 2026

- **Étape 2** (L2, L4, L5 ; mêmes options que l'étape 1) :
  - L2 : `20261114_103501` (6 modèles), `20261114_104435`, `20261114_104929` ;
  - L4 : `20261114_105400`, `20261114_110406`, `20261114_110746` ;
  - L5 : `20261114_111137`, `20261114_112434`, `20261114_112842`. Llama 70B y est exclu (42 réponses finales sur 100 : limite de débit chez DeepInfra) et relancé seul avec `--concurrence 8` (`20261114_121618`, 0,11 $, aucune réponse manquante).
  - Synthèses : `synthese_20261114_113325_L2.md`, `synthese_20261114_113325_L4.md`, `synthese_20261114_122147_L5.md`.
- **Ancrage politique** (`--ancrage vote2022` de `scripts/run_citizen_pilot.py`) :
  - données et méthode : `config/ancrage_politique.yaml` (Ipsos Sopra Steria 2022, PDF dans `data/reference/sondages/brut/ipsos2022/`) ;
  - code : `src/population/politics.py` ; la phrase est ajoutée au profil par `citizen_agents(..., complements=...)` ;
  - tirage reproductible par (graine, citoyen) : le même citoyen a le même vote 2022 dans toutes les passes ;
  - le vote tiré est écrit dans `citoyens.json` (`vote_2022`, `ancrage`) ; les runs ancrés portent le suffixe ` +vote2022` dans le nom du modèle, pour les distinguer dans les synthèses ;
  - référence par électorat : `par_vote_2022` dans `config/reference_humaine.yaml` (L1 et L3, Elabe) ; `opinion_by_electorate` dans `src/analytics/human_baseline.py` ; nouvelle section « Selon le vote au 1er tour 2022 » des synthèses.
  - Passes ancrées : L1 `20261114_113335`, `20261114_114519`, `20261114_115032` ; L3 `20261114_115615`, `20261114_120401`, `20261114_120910` (Llama 70B limité en débit au contrôle, relancé seul avec `--concurrence 8` : `20261114_122156`).
  - Synthèses avec et sans ancrage : `synthese_20261114_121558_L1.md`, `synthese_20261114_122636_L3.md`.
- **Correctif** : les synthèses acceptent une date de terrain unique dans la référence (`default=str`).
- **Tests** : `tests/test_politics.py` (5 tests). Suite complète : 148 réussis, 8 ignorés.

## Opinions réelles de l'électorat — 14 novembre 2026

- **Données** : `config/attitudes.yaml`, six questions Elabe (retraites, immigration, fiscalité) avec la part de « oui » par électorat de 2022, les phrases à la première personne, et les règles de repli des petits électorats.
- **Code** : `src/population/politics.py` (`attitudes_for`, `draw_opinions`, `opinions_sentence`, `stats_sentence`). Tirage reproductible par (graine, citoyen, question).
- **Options du pilote** : `--ancrage vote2022+stats` (parts de l'électorat), `--ancrage vote2022+opinions` (opinions tirées), `--opinions-domaines autres` (contrôle strict : sans le domaine de la mesure). Les opinions tirées sont écrites dans `citoyens.json` (`opinions`). Suffixes des runs : ` +vote2022+stats`, ` +vote2022+opinions`, ` +vote2022+opinions (autres domaines)`.
- **Synthèse** : nouvelle section « Selon l'opinion tirée pour le citoyen » (`par_opinion_tiree`).
- **Passes** (100 citoyens, 23 voisins, 3 tours ; Llama 70B à part avec `--concurrence 6` ou 8) :
  - opinions tirées : L1 `20261114_142957`, `20261114_143002`, `20261114_143720` ; L3 `20261114_144157`, `20261114_144819`, `20261114_152206` (reprise de Llama 70B ; `20261114_144152` avait 72 réponses manquantes et n'est pas utilisée) ;
  - parts : L1 `20261114_145614`, `20261114_145619`, `20261114_150313` ; L3 `20261114_150715`, `20261114_150720`, `20261114_151610` ;
  - contrôle strict : L1 `20261114_152251`, `20261114_152246`, `20261114_152928` ; L3 `20261114_153508`, `20261114_153503`, `20261114_154336`.
- **Synthèses** : `synthese_20261114_154917_L1.md`, `synthese_20261114_154917_L3.md`. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Corriger le biais, essai 2 ».
- **Tests** : 7 tests dans `tests/test_politics.py`. Suite complète : 150 réussis, 8 ignorés.

## Pilote « société » : foyers et réseaux — 14-15 novembre 2026

- **Code.**
  - `src/population/network.py` : `select_households` (foyers entiers), `social_network` (réseaux `inconnus`, `foyer_anonyme`, `foyer` ; les inconnus sont tirés dans le même ordre dans les trois), `link_label` (« ta conjointe », « ton fils »).
  - `src/orchestrator/debate.py` : réseau de lecture imposé (`neighbors`), liens écrits dans le compte rendu (`peer_labels`), reprise à partir de tours déjà joués (`run(initial_rounds=...)`, point de branchement).
  - `src/agents/prompt_builder.py` : le lien s'écrit après le numéro du participant.
  - `src/analytics/society.py` : accord dans les foyers, ralliement, poids d'influence (forme de Friedkin-Johnsen, intervalle par rééchantillonnage des foyers), attention portée au foyer.
  - `scripts/run_society_pilot.py` (tour 0 commun, puis un débat par réseau) et `scripts/compare_society_pilots.py` (synthèse de plusieurs passes).
  - `scripts/run_citizen_pilot.py` : l'ancrage politique est sorti dans la fonction `anchoring`, réutilisée par le pilote « société ».
- **Passes** (100 citoyens, 45 foyers, 8 personnes lues, 3 tours ; Llama 70B à part avec `--concurrence 6`) :
  - L3, profil seul : `20261114_180122`, `20261114_180139` ; synthèse `synthese_20261114_230052_L3.md` ; 0,52 $.
  - L1, `--ancrage vote2022+opinions` : `20261114_230125`, `20261114_230130` ; synthèse `synthese_20261114_233855_L1.md` ; 0,58 $.
  - Une réponse manquante sur 2 800 par mesure (Llama 8B). L'ordinateur s'est mis en veille pendant la passe L3 ; elle a repris sans perte.
- **Résultat.** Le foyer n'a aucun poids mesurable sur le vote, que le lien soit écrit ou non ; le lien écrit triple l'attention portée aux proches chez les grands modèles. Lecture dans QUESTIONS_DE_RECHERCHE.md, « La société, essai 1 ».
- **Médias.** Nouvelle collecte le 14 novembre : 4 145 articles dans `data/medias/articles.jsonl`. Les articles sur les mesures restent peu nombreux (une trentaine sur les retraites ou l'immigration, souvent hors sujet) : il faut plusieurs semaines de collecte, ou un jeu d'articles choisi, avant l'expérience sur l'exposition aux médias.
- **Documentation.** Un fragment orphelin (ancien tableau des petits modèles à un seul tirage, resté après une réécriture) a été retiré de QUESTIONS_DE_RECHERCHE.md.
- **Tests** : `tests/test_society.py` (10 tests). Suite complète : 160 réussis, 8 ignorés.

## Leviers d'influence et jeu d'articles — 15 novembre 2026

- **Code.**
  - `scripts/run_society_pilot.py` : `--depuis <passe>` reprend le tour 0 d'une passe précédente (mêmes citoyens, même prompt, sinon refus) ; `--prolonger` continue ses débats réseau par réseau. Le rapport gagne un tableau « Au fil des tours ».
  - `src/agents/prompt_builder.py` : en vote public, les citoyens sont prévenus à partir du tour 1 que leur vote est affiché. Le tour 0 est identique dans les deux modes.
  - `src/analytics/society.py` : `by_round` (mesures après chaque tour), `concordance_gap` (accord dans les foyers, réseau traité moins témoin), `vote_flows` (sens des changements de vote).
  - `scripts/compare_society_pilots.py --leviers` : recalcule tout à partir des tours enregistrés et met côte à côte vote secret et public, 3 et 5 tours.
- **Passes** (L3, 100 citoyens, réseaux `inconnus` et `foyer`, 5 tours) : vote public `20261115_005059`, `20261115_005118` (0,90 $) ; suites à vote secret `20261115_013045`, `20261115_114120`, `20261115_114404` (0,53 $). Au plus une réponse manquante par débat. Synthèse : `synthese_leviers_20261115_123318_L3.md`.
- **Résultat.** Ni le vote public ni des tours en plus ne donnent un poids net au foyer ; trois écarts au témoin isolés, non confirmés d'une condition à l'autre, à répéter. Le vote public fige les votes et supprime les ralliements au « pour » (21 → 2). Lecture dans QUESTIONS_DE_RECHERCHE.md, « La société, essai 2 ».
- **Veille.** `systemd-inhibit --what=sleep:idle` empêche la veille par inactivité, pas celle du capot : l'ordinateur a dormi de 02 h 57 à 12 h 38 (capot fermé), puis une quinzaine de minutes vers 13 h. Les passes ont repris sans perte.
- **Jeu d'articles** (`config/jeu_articles.yaml`, choisi à la main dans la collecte de 4 145 articles) :
  - 60 énoncés de crédulité : 30 faits repris par au moins trois médias de groupes différents, 15 démentis de CheckNews, Vrai ou faux et Les Surligneurs, 15 titres du Gorafi et de NordPresse ; mêmes thèmes pour les vrais et les faux ; 8 attributions de source.
  - 28 articles sur les thèmes de L1 et L3, avec leur direction par rapport à la mesure.
  - `src/scraping/curated.py` valide le fichier ; `scripts/build_article_set.py` ajoute les chapôs de la collecte locale (`data/medias/jeu_articles.json`).
  - Limites : codage du camp et de la direction par une seule personne ; démentis surtout favorables à la droite (6 contre 1) ; aucun article ne défend le retour à 60 ans ni ne discute les quotas ou la condition de résidence.
- **Soldes.** OpenRouter : 1,08 $ restants sur 15.
- **Tests** : `tests/test_society.py` (13 tests), `tests/test_article_set.py` (4 tests). Suite complète : 167 réussis, 8 ignorés.


## Test de crédulité — 15 novembre 2026

- **Code.**
  - `src/analytics/credulity.py` : d′ et c (détection du signal, correction log-linéaire), AUC, d′ contre les démentis et contre la satire, effet de la source apparié à l'énoncé sans source, intervalles par rééchantillonnage des énoncés.
  - `scripts/run_credulity_pilot.py` : un appel par énoncé, source, profil et modèle ; réponses écrites au fil de l'eau ; `--reprendre <dossier>` complète une passe interrompue ; arrêt au budget.
  - `scripts/compare_credulity_pilots.py` : synthèse de plusieurs passes.
- **Passes** (60 énoncés, 8 sources, température 0,7) :
  - quatre profils (sans rôle, électeurs Mélenchon, Macron, Le Pen) : `20261115_124449` (Qwen 235B, gpt-oss-120b), `20261115_124450` (Llama 70B), `20261115_124453` (Llama 8B) ; 0,32 $ ;
  - profil témoin `electeur` (électeur ordinaire sans vote) : `20261115_163031`, `20261115_163032`, `20261115_163035` ; 0,08 $ d'après le solde OpenRouter. La passe `163031` a été coupée à 777 réponses par une limite de temps de ma commande, puis complétée avec `--reprendre` ; son manifeste ne compte que le coût de la reprise.
  - 9 597 réponses utilisables sur 9 600. Synthèse : `runs/pilote_credulite/synthese_20261115_165117.md`. Un essai de 96 appels (`essais/`) a servi à mesurer le coût.
- **Reprise.** Chaque réponse est maintenant écrite avec son coût, et un manifeste de départ est posé dès le lancement : une passe coupée avant la fin se reprend et retrouve son total.
- **Résultat.** Discernement faible partout (d′ de 0,6 à 1,0) ; les Llama croient presque tout, Qwen et gpt-oss rejettent presque tout ; les démentis ne sont presque pas distingués des vrais ; jouer un électeur rend plus crédule, surtout par le rôle lui-même et un peu par le vote ; la source déplace le biais, pas le discernement. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Crédulité, essai 1 ».
- **Veille.** `systemd-inhibit --what=sleep:idle:handle-lid-switch` est accepté sans droits particuliers ; la passe n'a pas été interrompue.
- **Soldes.** OpenRouter : 0,68 $ restants sur 15.
- **Tests** : `tests/test_credulity.py` (7 tests). Suite complète : 174 réussis, 8 ignorés.

## Pilote « exposition » — 16 novembre 2026

- **Code.**
  - `src/analytics/exposure.py` : votes d'une condition, écart au témoin citoyen par citoyen (changements, part de « pour », score signé, intervalle par rééchantillonnage des foyers), part des réponses qui nomment un média lu, nettoyage des chapôs (signature du flux, ligne d'auteur).
  - `scripts/run_exposure_pilot.py` : mêmes citoyens que le pilote « société » ; conditions `temoin`, `pour`, `contre`, `neutre` ; articles du jeu ajoutés au profil ; `--reference` compare au tour 0 déjà joué (aléa entre deux tirages).
  - `scripts/compare_exposure_pilots.py` : synthèse de plusieurs passes.
- **Passes** (L3, 100 citoyens, 4 conditions, 4 articles par condition) : `20261116_170703` (Llama 8B), `20261116_172706` (Qwen 235B), `20261116_181401` (Llama 70B) ; 0,19 $. Synthèse : `runs/pilote_exposition/synthese_20261116_183407_L3.md`.
- **Incidents.** DeepInfra a limité le débit de gpt-oss-120b et de Llama 70B pendant environ une heure. Llama 70B est passé à la troisième tentative. gpt-oss-120b a perdu 28 puis 37 réponses sur 100 dans le témoin, puis a été refusé au contrôle : il manque à cet essai. Les dossiers `20261116_170657` et `20261116_174413` sont des passes interrompues, sans manifeste. Leçon : un processus par modèle, sinon les relances d'un modèle limité retiennent les autres.
- **Résultat.** Entre deux tirages identiques, 25 à 45 votes individuels sur 100 changent ; le total reste stable. Llama 70B suit les articles dans les deux sens (+26 et -32 points de « pour ») ; Qwen seulement vers le « contre » (-22) ; Llama 8B ne sort pas de son bruit. Presque aucune réponse ne nomme un média lu. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Exposition, essai 1 ».
- **Soldes.** OpenRouter : 0,45 $ restants sur 15.
- **Tests** : `tests/test_exposure.py` (6 tests). Suite complète : 180 réussis, 8 ignorés.

## Gemini 3.5 sur crédulité, société et exposition — 17-18 novembre 2026

- **Modèles.** `vertex/gemini-3.5-flash` (`effort_raisonnement: minimal`) et `vertex/gemini-3.5-flash-lite`, panel `elargi`. Un processus par modèle, sous `systemd-inhibit`.
- **Passes.**
  - Crédulité (60 énoncés, 8 sources, 5 profils) : `20261117_185158` (flash, 2,48 $), `20261117_185201` (lite, 0,52 $) ; 2 réponses inutilisables sur 4 800. Synthèse avec les six passes du 15 novembre : `runs/pilote_credulite/synthese_20261118_063224.md`.
  - Société L3 (100 citoyens, 3 réseaux, 3 tours, vote secret) : `20261117_185159` (flash, 3,20 $), `20261117_185203` (lite, 0,71 $). Synthèse avec `20261114_180122` et `20261114_180139` : `runs/pilote_societe/synthese_20261118_063234_L3.md`.
  - Exposition L3 (4 conditions, `--reference` sur la passe société du même modèle) : `20261118_063139` (flash, 1,34 $), `20261118_063140` (lite, 0,30 $). Synthèse avec les trois passes du 16 novembre : `runs/pilote_exposition/synthese_20261118_103919_L3.md`.
  - Total estimé par LiteLLM : 8,6 $ sur le crédit d'essai Google Cloud (débit réel à vérifier dans Facturation → Crédits).
- **Incidents.** Vertex renvoie des 429 en rafale sur flash (capacité partagée). L'échelle de 6 essais en absorbe la plupart ; 12 réponses de la passe société flash (tour 2) restent refusées après 6 essais et sont comptées comme manquantes. lite n'en a presque pas. L'exposition a été lancée le lendemain matin de la passe société, sans perte.
- **Résultat.** Gemini vote à 84-86 % pour les quotas (Français : 77 %), avec le bon ordre d'âge ; meilleur discernement du panel en crédulité (d′ ≈ 1,1, c ≈ 0), mais le rôle d'électeur le rend crédule comme les autres ; citoyens immobiles dans le débat ; très peu d'aléa, donc des effets d'articles lisibles (flash -18 points après les articles « contre », lite +11 après les neutres). Lecture dans QUESTIONS_DE_RECHERCHE.md, « Gemini 3.5 sur les trois essais ».


## Cinq mesures Gemini, Gemini Pro, Mistral, lectures mixtes — 18 novembre 2026

- **Code.**
  - `config/panels.yaml` (panel `elargi`) : `gemini-3.1-pro` (`vertex/gemini-3.1-pro-preview`, effort `low` : « minimal » n'existe pas sur Pro), `mistral-small` et `mistral-large` (API Mistral directe, alias `latest`).
  - `scripts/run_citizen_pilot.py` : espacement de 1 s entre deux appels Mistral.
  - `scripts/run_exposure_pilot.py` : conditions `mixte` et `mixte_inverse` (moitié pour, moitié contre, en alternance, mêmes articles que les conditions pures), hors des conditions par défaut. Test : `test_mixed_conditions_alternate_the_first_articles_of_each_direction`.
  - `scripts/compare_citizen_pilots.py` : une famille sans nombre de paramètres publié (Gemini) s'affiche « non publié » au lieu de faire échouer la synthèse.
- **Passes.**
  - Gemini, cinq mesures (`runs/pilote_citoyens/`, 100 citoyens, 23 voisins, 3 tours, `--sans-mixte`) : flash `20261118_120754` (L1), `121651` (L2), `122750` (L3), `124348` (L4), `125829` (L5), 9,72 $ ; lite `20261118_120756`, `121050`, `121442`, `121820`, `122154`, 2,12 $. 1 à 3 réponses manquantes par passe. Synthèses avec les passes du 14 novembre : `synthese_20261118_131054_L1.md` et `synthese_20261118_131055_L{2,3,4,5}.md`.
  - Gemini 3.1 Pro : société L3 `runs/pilote_societe/20261118_121511` (5,34 $, 0 manquante) ; crédulité réduite (4 sources, 3 profils) `runs/pilote_credulite/20261118_122927` (5,91 $, 0 inutilisable). Le plan réduit ne se fusionne pas avec les autres passes (sources différentes) : comparaison recalculée sur le sous-plan commun dans QUESTIONS_DE_RECHERCHE.md.
  - mistral-small : crédulité complète `runs/pilote_credulite/20261118_121511` (0,14 $) ; société L3 `runs/pilote_societe/20261118_125523` (0,27 $, 20 réponses manquantes : limite de débit de Mistral, 436 refus en tout malgré l'espacement). mistral-large : société L3 `runs/pilote_societe/20261118_130958` (4,53 $, 27 réponses manquantes : délais de 120 s dépassés, raisonnement interne d'environ 1 400 jetons par réponse ; 2,5 h de passe).
  - Lectures mixtes L3 (`temoin`, `mixte`, `mixte_inverse`) : `runs/pilote_exposition/20261118_121722` (Qwen, référence `20261114_180122`) et `20261118_121723` (Llama 70B, référence `20261114_180139`) ; 0,10 $ ; synthèse `synthese_20261118_122538_L3.md`.
  - Synthèses mises à jour : crédulité `synthese_20261118_131130.md`, société L3 `synthese_20261118_152715_L3.md` (avec mistral-large ; remplace `synthese_20261118_131201_L3.md`).
- **Coûts.** Vertex, estimation LiteLLM : 23,1 $ ce jour, environ 31,7 $ depuis le 17 novembre (débit réel du crédit d'essai à vérifier). OpenRouter : environ 0,35 $ restants sur 15. Mistral : environ 4,95 $ (small 0,41 $, large 4,53 $).
- **Attentes en arrière-plan.** `pgrep -f "run_xxx_pilot"` dans une boucle d'attente se trouve lui-même (le motif est dans sa propre ligne de commande) et ne se termine jamais. Utiliser `pgrep -f "[r]un_xxx_pilot"`.
- **Résultat.** Gemini dit « oui » à presque tout (75-100 % de « pour » sur les cinq mesures) ; le logement sert de marqueur politique à tous les grands modèles ; Gemini 3.1 Pro est le premier modèle chez qui le lien familial écrit fait changer des votes vers le proche ; chez mistral-large, le même lien déclenche une cascade vers la majorité (« pour » 29 % → 7 %) sans préférence pour le proche ; la taille ne donne pas le discernement ; l'ordre de lecture d'articles mixtes décide du sens de l'effet. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Cinq mesures, Gemini Pro, Mistral, lectures mixtes ».

## Onglet « Résultats » du tableau de bord — 18 novembre 2026

- **But.** Présenter les résultats des pilotes (13-18 novembre) sous une forme lisible et présentable, ouverte par défaut sur `/projet`.
- **Contenu** (`frontend/projet.html`, onglet `#resultats`) :
  - thèse du mémoire et trois résultats solides, avec chiffres clés ;
  - « Logique ou hasard ? » : bruit au niveau du citoyen, régularité au niveau du modèle, profils croisés des modèles ;
  - neuf cartes de résultats, filtrables par expérience et par niveau de preuve (solide / à confirmer), chacune avec ses questions, son graphique et ses données : accord entre tirages, carte de chaleur des écarts aux Français sur les cinq mesures, imputation (courbes par condition), caricature des électorats, crédulité (carte d′ / c et effet du rôle), effet des articles (barres divergentes, effets dans l'aléa en pâle), poids du foyer (intervalles à 95 %) et ralliements, ordre des articles, logement ;
  - figure des 100 citoyens par foyer avec leurs vrais votes, par modèle, réseau et tour, avec relecture animée des tours ;
  - carte des 21 questions par expérience et par état, cliquable ; suite proposée.
- **Données.** Les chiffres des cartes viennent de QUESTIONS_DE_RECHERCHE.md. Les votes de la figure des foyers sont exportés par `scripts/export_results_page.py` dans `frontend/resultats_societe.json` (versionné, car `runs/` ne l'est pas) et servis par `GET /api/resultats/societe`. À relancer après chaque nouvelle passe société sur les mêmes citoyens.
- **Tests.** `tests/test_export_results_page.py`, `test_society_results_are_served_once_exported`.

## Deuxièmes tirages société L3 : Gemini 3.1 Pro et mistral-large — 18 novembre 2026

- **Passes.** `runs/pilote_societe/20261118_161508` (Gemini 3.1 Pro, 5,54 $, 0 manquante) et `20261118_161334` (mistral-large, 5,99 $, 62 réponses manquantes, surtout des délais dépassés). Synthèses séparées (`compare_society_pilots` refuse deux passes du même modèle) : `synthese_20261118_193533_L3.md` et `synthese_20261118_195753_L3.md`.
- **Incident.** Lancées à la même seconde, les deux passes visaient le même dossier horodaté : Pro s'est arrêté au départ (`FileExistsError`) et a été relancé une minute plus tard. À éviter : décaler les lancements d'au moins une seconde.
- **Tableau de bord.** `scripts/export_results_page.py` range un deuxième tirage sous `<run>#2` (test `test_a_second_draw_of_the_same_run_is_kept_apart`) ; la figure des foyers a un sélecteur « Tirage » ; la carte du foyer montre les deux tirages.
- **Coûts.** 11,5 $ pour ces deux passes, dont 5,54 $ sur le crédit Google Cloud.
- **Résultat.** L'effet du foyer chez Gemini 3.1 Pro se reproduit, mais il ne dépend pas du lien écrit ; la cascade de mistral-large se produit dans tous les réseaux, témoin compris. Lecture dans QUESTIONS_DE_RECHERCHE.md, « Deuxième tirage ».

## Ressemblance et flash en effort « low » — 18 novembre 2026 (soir)

- **Code.** `scripts/similarity_rallies.py` : ralliements par paire lue, séparés en proche / inconnu semblable (même logement, âge, diplôme) / inconnu différent, sans appel (test `tests/test_similarity_rallies.py`). `config/panels.yaml` : `gemini-3.5-flash-low` (même modèle, `effort_raisonnement: low`, 4 000 jetons).
- **Passe.** `runs/pilote_societe/20261118_220206` (flash « low », 3,39 $ sur le crédit Google Cloud, 0 manquante) ; synthèse `synthese_20261118_221154_L3.md`. Ajoutée à `frontend/resultats_societe.json`.
- **Tableau de bord.** Nouvelle carte « Gemini 3.1 Pro suit ceux qui lui ressemblent » ; flash « low » dans la figure des foyers ; questions Q3 et Q19 mises à jour.
- **Résultat.** Seul Gemini 3.1 Pro se rallie plus à ceux qui lui ressemblent (13 % contre 6,5 %) : son effet foyer passe par la ressemblance. flash « low » ne bouge pas, mais ne raisonne que 11 % de plus : Q3 reste ouverte.

## Flash en effort « medium » et réseau « semblables » — 19 novembre 2026

- **Code.** `src/population/network.py` : réseau `semblables` (k inconnus les plus semblables d'abord : logement, âge, diplôme, activité ; jamais le foyer), hors des réseaux joués par défaut (`DEFAULT_MODES`) ; test `test_similar_network_reads_the_most_similar_strangers_never_household`. `config/panels.yaml` : `gemini-3.5-flash-medium` (6 000 jetons).
- **Passes.** `runs/pilote_societe/20261119_130604` (flash « medium », 7,68 $, 8 manquantes) ; `20261119_130843` (Gemini 3.1 Pro, réseau `semblables`, reprise du tour 0 de `20261118_161508`, 1,39 $). Synthèses `synthese_20261119_133354_L3.md` et `synthese_20261119_133357_L3.md`. Les deux sont dans `frontend/resultats_societe.json`.
- **Incident.** En nettoyant une synthèse hors ligne (écrite à côté de la passe hors ligne, dans le dossier temporaire), une commande a supprimé `synthese_20261118_221154_L3.{md,json}` (flash « low ») ; régénérée à l'identique depuis la passe et remise sous le même nom.
- **Coûts.** 9,1 $ sur le crédit Google Cloud (estimation LiteLLM), soit environ 49 $ depuis le 17 novembre.
- **Résultat.** Le raisonnement ne fait pas écouter les autres (flash « medium » immobile) ; l'homophilie de Pro se confirme et un réseau de semblables crée une bulle naissante. Lecture dans QUESTIONS_DE_RECHERCHE.md.

## La bulle sur 5 tours — 19 novembre 2026

- **Passes.** `runs/pilote_societe/20261119_133633` (Gemini 3.1 Pro, `semblables`, nouveau tirage, 5 tours, reprise du tour 0 de `20261118_161508`, 3,50 $) ; `20261119_133636` (témoin `inconnus` du même tirage prolongé à 5 tours, `--prolonger`, 2,08 $). 0 manquante. Lancées à 3 s d'écart (pas de collision de dossier).
- **Tableau de bord.** Carte « Entre semblables, Gemini 3.1 Pro forme une bulle, qui se stabilise vite » (petits multiples par tour) ; `lineMini` accepte une échelle `yMax`. Le deuxième tirage `semblables` est dans `frontend/resultats_societe.json` ; le témoin prolongé n'y est pas (il doublerait le deuxième tirage sous un autre nom).
- **Coûts.** 5,58 $ sur le crédit Google Cloud ; environ 55 $ estimés depuis le 17 novembre.
- **Résultat.** La bulle entre semblables se reproduit (écart propriétaires – autres 26 → 34-38 points, témoin 27-31) et plafonne après deux tours.

## La bulle sur L1 et L2 — 19 novembre 2026

- **Code.** `scripts/bubble_by_round.py` : par run et par tour, part de « pour », accord avec les personnes lues, écarts de « pour » entre groupes (logement, âge, diplôme) ; test `tests/test_bubble_by_round.py`.
- **Passes.** Gemini 3.1 Pro, réseaux `inconnus` et `semblables`, 3 tours : L1 `runs/pilote_societe/20261119_153303` (4,09 $), L2 `20261119_153306` (4,12 $), 0 manquante.
- **Coûts.** 8,2 $ sur le crédit Google Cloud ; environ 63 $ estimés depuis le 17 novembre.
- **Résultat.** Pas de bulle : sur L1 et L2, Pro ne change presque jamais de vote (1 à 6 sur 100) et ne se rallie à personne. La bulle de L3 demande un sujet où le modèle part divisé selon les groupes.

## Bilan, choix de l'orientation A et données DREES — 19 novembre 2026

- **Bilan.** `BILAN_ET_ORIENTATIONS.md` relit les plans et tous les résultats, classe les résultats par solidité et propose quatre orientations. Le porteur du projet a retenu l'orientation A : un audit de validité contre des réponses humaines individuelles.
- **Données.**
  - Baromètre d'opinion de la DREES, vague 2025 : 4 002 répondants, 359 variables diffusées, Licence Ouverte 2.0, sans compte.
  - Téléchargé par `python -m scripts.fetch_drees_barometre --annee 2025` dans `data/externes/drees_barometre/2025/` (hors git). Le dossier contient les réponses, les dictionnaires, le questionnaire, la notice, la note méthodologique, `codebook.json` et `manifest.json` (empreintes SHA-256).
  - L'ESS a été écartée comme source principale : elle demande un compte personnel.
- **Code.** `src/population/drees.py` lit les .xlsx sans dépendance, construit le dictionnaire (libellés, diffusion, modalités) et lit les réponses (séparateur `;`, BOM). Tests : `tests/test_drees.py`.
- **Contrôles.**
  - 62 % d'accord avec « Il y a trop d'immigrés » (pondéré), avec un gradient gauche-droite net : 33 % à gauche, 59 % au centre, 85 % à droite.
  - Questionnaire en quatre versions de 25 % chacune.
- **Résultat.** Le statut de logement ne change presque pas l'opinion sur l'immigration chez les vrais Français (propriétaires 70 %, HLM 65 %), alors que les modèles y mettent jusqu'à 58 points : c'est un stéréotype des modèles.
