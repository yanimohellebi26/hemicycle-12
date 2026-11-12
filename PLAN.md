# Plan d'Implémentation — Hémicycle 12 (Commission Présidentielle Française)

## Objectif du Projet

Construire un simulateur multi-agents de délibération législative et présidentielle française où **12 commissaires IA** (propulsés par 7 providers LLM hétérogènes) examinent, amendent et votent (`pour` / `contre` / `abstention`) les projets de loi phares d'une campagne présidentielle française.

---

## Architecture Réalisée (Phases 0 à 4 + Runner Expérimental)

### 1. Les 12 Commissaires (`config/agents.yaml`)
- **Pôles partisans (1 à 7)** :
  1. Gauche de Rupture (LFI / NFP) — `gpt-5-mini`
  2. Social-Démocrate Européen (PS / Place Publique) — `mistral/open-mistral-nemo`
  3. Écologiste Politique (Les Écologistes) — `openrouter/x-ai/grok-4.3`
  4. Bloc Central Présidentiel (Renaissance / MoDem / Horizons) — `anthropic/claude-haiku-4-5`
  5. Droite Républicaine (LR) — `groq/meta-llama/llama-4-scout-17b-16e-instruct`
  6. Droite Nationale (RN) — `gemini/gemini-2.5-flash`
  7. Souverainiste Gaulliste & Industriel — `groq/qwen/qwen3-32b`
- **Pôles institutionnels, sociaux et citoyens (8 à 12)** :
  8. Constitutionnaliste (Conseil d'État / Conseil Constitutionnel) — `deepseek/deepseek-chat`
  9. Magistrat Financier (Cour des Comptes / OFCE) — `groq/llama-3.3-70b-versatile`
  10. Syndicaliste (Intersyndicale Salariés & Fonction publique) — `mistral/mistral-large-latest`
  11. Représentant Patronal (MEDEF / CPME) — `openrouter/z-ai/glm-4.7`
  12. Citoyen de la France Périphérique — `groq/llama-3.1-8b-instant`

### 2. Corpus RAG Institutionnel (`data/corpus/`)
- **COR & DARES** : Équilibre des retraites, chiffrage du retour à 60/62 ans, cotisations patronales et pénibilité (`cor_retraites_2026.md`).
- **Cour des Comptes & HCFP** : Déficit public, dette à 113,5 % du PIB, charge d'intérêts et niches fiscales (`cour_des_comptes_finances_publiques.md`).
- **RTE & Haut Conseil pour le Climat** : Programme 14 EPR2, mix électrique 2035 et marché européen de l'électricité (`rte_hcc_energie_2035.md`).
- **Conseil Constitutionnel & Conseil d'État** : Jurisprudence sur la conditionnalité des aides sociales, les quotas migratoires et les articles 11 / 49.3 / 89 (`conseil_constitutionnel_jurisprudence.md`).
- **INSEE, OFCE & CAE** : Concentration du patrimoine, rendement de l'ISF climatique, compétitivité des ETI et rénovation thermique (`insee_ofce_pouvoir_achat_fiscalite.md`).
- **CEVIPOF & IFOP** : Baromètre des fractures françaises, pouvoir d'achat, crise démocratique et soutien au RIC (`cevipof_fractures_francaises.md`).

### 3. Moteur de Délibération & Métriques (`src/`)
- **Vote législatif** : `pour` | `contre` | `abstention`, avec arrêt automatique dès qu'une majorité qualifiée de convergence est atteinte.
- **Métriques par tour** : Indice de convergence ($IC$), entropie de Shannon ($H$), polarisation bimodale de Sarle ($SP$), taux de retournement par commissaire ($TF$).
- **Graphe d'interpellations** : Centralité de PageRank (rapporteur le plus influent) et détection automatique des coalitions parlementaires (algorithme de Louvain).

---

## Prochaines Étapes (Roadmap)

1. **Injection de faits d'actualité / amendements à mi-séance** : Permettre l'introduction au tour $k$ d'un avis du Conseil d'État, d'un cadrage budgétaire de Bercy ou d'une mobilisation sociale.
2. **Scraping automatisé des sources françaises (`src/scraping/`)** : Connecteurs RSS et Scrapy pour Vie-Publique, Assemblée nationale, Sénat, Cour des comptes, OFCE et presse nationale.
3. **Campagne expérimentale A / B / C sur les 5 lois (L1–L5)** : Exécuter `scripts/run_experiment.py` et comparer la formation des coalitions selon l'hétérogénéité des modèles et l'ancrage RAG institutionnel.
