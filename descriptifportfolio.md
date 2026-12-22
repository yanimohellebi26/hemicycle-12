# Hémicycle 12 — Simulateur de Commission Présidentielle & Législative Française

## Tagline
Système multi-agents où 12 commissaires IA (partis politiques, partenaires sociaux et institutions françaises) débattent et votent les projets de loi phares de la présidentielle, ancrés par les rapports de la Cour des comptes, du COR, de l'INSEE et du Conseil constitutionnel via RAG.

## Description
Un laboratoire computationnel de science politique et de dynamique d'opinion dans lequel 12 agents LLM hétérogènes (GPT, Claude, Gemini, Grok, DeepSeek, Mistral, Llama, Qwen, GLM) incarnent les grands courants politiques, syndicaux, patronaux et institutionnels français. Chaque commissaire peut s'appuyer sur un pipeline RAG (extraits exacts de rapports publics, avec URL et page) pour débattre et voter (`pour` / `contre` / `abstention`) sur des textes législatifs présidentiels. Le système mesure en temps réel la formation de coalitions, la polarisation entre camps, l'entropie de Shannon et l'influence parlementaire (PageRank, communautés de Louvain).

## Motivation
Étudier comment des agents IA dotés d'architectures différentes et ancrés dans des doctrines politiques, juridiques et budgétaires françaises réelles forment des compromis, se polarisent ou résistent au consensus lors de l'examen de réformes présidentielles majeures.

## Tech Stack
- **Backend** : Python, FastAPI, SQLAlchemy Async, Celery, Redis
- **AI/ML** : LiteLLM (7 providers), Qdrant (vector DB), BGE-M3 / FastEmbed, Cohere Rerank
- **Analyse Mathématique** : NumPy, SciPy, NetworkX (Louvain, PageRank), D3.js
- **Frontend** : Dashboard temps réel HTML5 / D3.js + WebSocket
- **Base de données** : PostgreSQL 16, Qdrant
- **DevOps** : Docker Compose

## Fonctionnalités Clés
- 12 archétypes politiques, sociaux et institutionnels français (LFI, PS, Écologistes, Bloc central, LR, RN, Souverainiste, Conseil constitutionnel, Cour des comptes, Intersyndicale, MEDEF, Citoyen périphérique)
- 5 grands projets de loi présidentiels (Retraite à 60 ans, Souveraineté énergétique EPR2, Quotas migratoires, ISF climatique, RIC & abrogation du 49.3)
- Corpus RAG : 171 extraits exacts de 18 documents publics français (COR, Cour des comptes, Insee, RTE, CRE, Conseil constitutionnel, CEVIPOF, etc.), avec page et URL, vérifiés par script
- Métriques temps réel : indice de convergence, polarisation entre camps, entropie de Shannon, coalitions de Louvain et centralité de PageRank
- Campagnes expérimentales comparatives (Configs A homogène, B hétérogène, C hétérogène + RAG)

## Catégorie
`AI/ML` · `Computational Social Science` · `NLP` · `Multi-Agent Systems` · `French Politics`

## Statut
Opérationnel (MVP End-to-End)

## Complexité
⭐⭐⭐⭐⭐ Avancé
