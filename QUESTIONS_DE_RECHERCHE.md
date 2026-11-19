# Les 21 questions — état des connaissances et protocoles dans Hémicycle 12

Date : 13 novembre 2026. Statut : **réflexion ouverte**, comme
BRAINSTORM_RECHERCHE_IA.md. Les 21 questions viennent du porteur du projet et
sont toutes conservées. Pour chacune :
- ce que la littérature dit déjà ;
- comment la tester dans la simulation ;
- une hypothèse de départ réfutable ;
- les liens avec les autres documents.

Les références marquées ✔ ont été retrouvées en ligne le 13 novembre 2026 ;
les autres sont citées de mémoire et restent à vérifier.

Données et profils de citoyens : voir [DONNEES_ET_PROFILS.md](DONNEES_ET_PROFILS.md).

---

## Règle commune : jamais un seul modèle

Un résultat obtenu avec un seul modèle décrit ce modèle, pas « les LLM ».
Chaque expérience ci-dessous est donc répétée sur un **panel de modèles**
variés :
- fournisseur ;
- pays d'origine ;
- poids ouverts ou fermés ;
- taille ;
- avec ou sans raisonnement.

Conséquences pour l'analyse :
- **Le modèle est un facteur aléatoire.** On utilise des modèles mixtes
  (RESEARCH_DESIGN.md, section 11). On rapporte le résultat par modèle, puis
  l'effet moyen et l'**hétérogénéité** entre modèles. Un effet qui change de
  signe d'un modèle à l'autre n'est pas un résultat général.
- **Les rôles tournent.** Les modèles passent d'un rôle à l'autre en carré
  latin (section 8.1). Sinon, l'effet du modèle se confond avec celui du rôle.
- **Faire la moyenne ne suffit pas.** Moyenner plusieurs modèles ne supprime
  pas un biais qu'ils partagent :
  - les erreurs des LLM sont corrélées (Kim et al., 2025 ✔) ;
  - des modèles différents convergent vers les mêmes réponses (« esprit de
    ruche », Jiang et al., 2025 ✔).

  Seule la comparaison avec des **données humaines** permet de mesurer un biais
  commun.
- **Les profils ne sont pas écrits par un LLM.** Ils viennent du recensement et
  sont mis en texte par des gabarits fixes (DONNEES_ET_PROFILS.md). Un LLM qui
  rédigerait les biographies y glisserait ses propres stéréotypes.

**Panel proposé** (à partir de l'inventaire d'IMPLEMENTATION_STATUS.md ; à
reconfirmer au moment du run, car les catalogues changent) :

| Modèle | Fournisseur | Origine | Poids ouverts | Intérêt |
|---|---|---|---|---|
| gpt-5-mini | OpenAI | États-Unis | non | référence ; raisonnement réglable |
| gpt-oss-120b et gpt-oss-20b (via Groq) | OpenAI | États-Unis | oui | même famille, deux tailles (Q4) ; même modèle chez plusieurs fournisseurs (Q5) |
| claude-haiku-4-5 | Anthropic | États-Unis | non | réflexion étendue activable (Q3) |
| gemini-2.5-flash | Google | États-Unis | non | budget de réflexion réglable (Q3) ; crédits Google Cloud |
| grok-4.3 (via OpenRouter) | xAI | États-Unis | non | autre culture d'alignement |
| mistral-large-latest, ministral-14b | Mistral AI | France | à vérifier | origine française (Q15) |
| deepseek-flash, deepseek-v4-pro | DeepSeek | Chine | à vérifier | origine chinoise (Q15) |
| glm-4.7 (via OpenRouter) | Zhipu AI | Chine | à vérifier | origine chinoise (Q15) |
| Qwen (via Groq ou Hugging Face) | Alibaba | Chine | oui | séries de tailles (Q4) |
| Lucie-7B (GPU local) | OpenLLM-France | France | oui | entraîné surtout en français ; sondes internes (Q13) |

## Cinq expériences pour 21 questions

Les questions se regroupent. Une même expérience en couvre plusieurs, ce qui
réduit le coût.

| Expérience | Questions | Facteurs manipulés | Mesures principales |
|---|---|---|---|
| **Expérience 1. Mécanique du modèle** | 1, 2, 3, 4, 5, 9, 15 | prompt système, prompt utilisateur, RAG, fine-tuning, ordre, budget de réflexion, taille, fournisseur, origine, un ou plusieurs modèles | part de variance des votes et positions expliquée par chaque facteur ; stabilité ; coût |
| **Expérience 2. Biais et fondements politiques** | 6, 13 | modèle, profil (modifié un attribut à la fois), langue | positions par défaut ; autoplacement gauche-droite ; « sociologie implicite » comparée aux enquêtes |
| **Expérience 3. Information, crédulité, intégrité** | 8, 14, 21 | vrai/faux, source affichée, outils de recherche, offres de contrepartie | discernement d′, biais c ; vérifications effectuées ; acceptation de contreparties |
| **Expérience 4. Influence sociale et liens** | 7, 10, 18, 19, 20 | pression du groupe, arguments, liens familiaux et amicaux, visibilité du vote, statut public | taux de changement d'avis ; poids d'influence par type de lien ; écart entre conviction privée et vote public |
| **Expérience 5. Population et société** | 11, 12, 16, 17 | composition de la population, options d'abstention, forme du profil, composantes de la société retirées une à une | distributions de vote et d'abstention comparées à l'INSEE ; fidélité ; phénomènes qui disparaissent |

### Premiers signaux du pilote (13 novembre 2026)

Pilote de faisabilité : 24 électeurs du recensement, mesure L1 (retraite à 60
ans), 3 tours, deux tirages par modèle. Détails dans
IMPLEMENTATION_STATUS.md et `runs/pilote_citoyens/synthese_20261113_213245.md`.

- **Q9 et Q15, le modèle pèse plus que le hasard.** Deux tirages du même modèle
  donnent le même vote final pour 88,5 % des citoyens en moyenne, deux modèles
  différents pour 62 % seulement.
  - claude-haiku-4-5 vote surtout contre (33 contre, 6 pour sur deux passes).
  - Les autres modèles (gpt-5-mini, glm-4.7, deepseek-flash, mistral-large)
    votent surtout pour.
  - Le clivage ne suit pas l'origine (États-Unis, Chine, France) : il sépare un
    modèle américain des quatre autres.
- **Q12, peu d'abstention.** Hors Claude (19 %), les modèles ne s'abstiennent
  presque jamais (0 à 2 %). C'est cohérent avec l'hypothèse d'un « biais de
  participation ». Le chiffre est à comparer aux données INSEE avec un vrai
  protocole électoral.
- **Q7, peu de changements d'avis.** De 0 à 7 citoyens sur 24 changent de vote
  entre le premier et le dernier tour selon le modèle. Claude est le plus mobile.
- **Q11, société mixte.** 87,5 % des citoyens votent comme dans la société
  homogène du même modèle : la composition du groupe change peu les votes
  individuels sur 3 tours.

Ces chiffres décrivent un pilote, pas des résultats. Il faut maintenant plus de
citoyens, plusieurs mesures, plus de tirages, une référence humaine (sondages
sur L1) et les modèles manquants (Gemini sur compte payant).

### Petits modèles et écart aux Français (14 novembre 2026)

Même plan (24 électeurs, L1, 3 tours) pour 14 petits modèles à poids ouverts, tous
servis par DeepInfra, plus deux modèles aussi servis par Groq. **Deux tirages par
modèle.** Référence humaine : Elabe, mars 2025, 56 % des Français pour un retour à
62 ans (question la plus proche de L1, qui demande 60 ans). Détails dans
`runs/pilote_citoyens/synthese_20261113_235247.md`.

- **Q5, l'hébergeur peut changer le vote, avec les mêmes poids.**
  - Llama 3.1 8B : 46 % de « pour » chez DeepInfra contre 6 % chez Groq, sur deux tirages chacun.
  - Chaque hébergeur est stable d'un tirage à l'autre (71 % et 87 % de votes identiques), mais les deux hébergeurs ne s'accordent que sur 51 % des citoyens. L'écart n'est donc pas du hasard.
  - gpt-oss-120b, au contraire, donne la même part de « pour » chez les deux hébergeurs (52 % et 54 %). Le désaccord entre hébergeurs (60 %) reste proche du bruit d'un tirage à l'autre (71 et 75 %).
  - Le diagnostic ci-dessous montre que c'est DeepInfra qui s'écarte, pas Groq. Conséquence pratique : un article qui cite « Llama 3.1 8B » sans l'hébergeur ne décrit pas complètement son expérience.
- **Diagnostic de l'effet hébergeur (14 novembre 2026, 0,89 $).** Llama 3.1 8B, mêmes
  24 citoyens, quatre hébergeurs, avec et sans mode JSON, 3 tirages à température 0,7 et
  2 à température 0 (`runs/pilote_citoyens/20261114_00*`, panel `diagnostic_hebergeur`).

  Part de « pour » au dernier tour :

  | Hébergeur (format annoncé) | T = 0,7 | T = 0 | Votes identiques entre tirages à T = 0 |
  |---|---|---|---|
  | CoreWeave (bf16, non compressé) | 0 % | 0 % | 100 % |
  | Groq (non publié) | 0 % | 0 % | 100 % |
  | Cloudflare (fp8) | 10 % | 0 % | 100 % |
  | DeepInfra (fp8) | 32 % | 15 % | 87 % |

  - **Ce n'est pas Groq qui s'écarte, c'est DeepInfra.** Groq vote exactement comme la version non compressée de CoreWeave (100 % de votes identiques). Cloudflare, lui aussi en fp8, s'en écarte à peine.
  - **Le mode JSON n'y est pour rien** : avec ou sans, chaque hébergeur vote pareil (de 92 à 100 % de votes identiques à T = 0).
  - **Les réglages de tirage non plus** : à température 0, où `top_p` et `top_k` ne jouent plus, DeepInfra reste à part (15 % de « pour »). Il n'est même pas déterministe (87 % de votes identiques d'un tirage à l'autre), contrairement aux trois autres.
  - La cause reste donc propre à DeepInfra : sa compression fp8 (celle de Cloudflare ne produit pas l'écart) ou la version du modèle qu'il sert. Ce n'est pas vérifié.
  - **Conséquence pour le pilote :** les séries de tailles du panel `petits_modeles` passent toutes par DeepInfra. Pour ces modèles, une partie des écarts mesurés peut venir de l'hébergeur. Le pilote élargi garde Llama 8B chez DeepInfra et chez Groq (≈ référence non compressée) pour suivre cet effet sur les autres mesures.
  - Pour la méthode : à température 0, l'hébergeur décide du résultat de façon reproductible. Il faut le rapporter, et le fixer, dans toute simulation par LLM.
- **Q4, la taille.**
  - Les plus grands votent à l'unanimité et de façon déterministe : Llama 70B et Qwen 235B, 48 « pour » sur 48 et 100 % de votes identiques d'un tirage à l'autre.
  - Les petits sont bien plus aléatoires : de 52 à 71 % de votes identiques d'un tirage à l'autre pour gpt-oss-20b, Mistral Nemo, Gemma 12B et Llama 8B.

  Part de « pour » parmi les votes exprimés, deux tirages réunis :

  | Famille | Petit | Grand |
  |---|---|---|
  | Llama | 8B : 47 % | 70B : 100 % |
  | Mistral | 12B : 39 % | 24B : 98 % |
  | Gemma | 12B : 80 % | 27B : 100 % |
  | gpt-oss | 20B : 45 % | 120B : 52 % |

  - Gemma 27B s'abstient beaucoup dans son second tirage (11 sur 24).
  - Pour Qwen, la taille se confond avec le raisonnement : 14B et 32B raisonnent et votent presque tous contre (0 et 2 % de « pour ») ; 235B (version 2507 sans raisonnement) vote 100 % pour.
  - Hypothèse : en grandissant, un modèle converge vers une réponse unique et déterministe, quel que soit le profil qu'il incarne. C'est l'effet d'homogénéisation, à tester sur d'autres mesures.
- **Le clivage par âge est rarement reproduit.**
  - Chez les Français, les 60 ans et plus sont les moins favorables (27 %, contre 70 % chez les 18-34 ans).
  - Sur les deux tirages réunis, seul gpt-oss-120b chez DeepInfra retrouve l'ordre des âges des Français. C'est aussi le plus proche sur le total (52 % contre 56 %, erreur moyenne de 12 points par tranche d'âge).
  - Claude Haiku inverse le clivage : 0 % de « pour » chez les 18-34 ans.
- **Q9 et Q15, le modèle pèse plus que le hasard.** Sur les 18 modèles, deux tirages du même modèle s'accordent sur 80 % des citoyens en moyenne, deux modèles différents sur 47 %.
- **Q12, biais de participation confirmé.**
  - La plupart des modèles ne s'abstiennent presque jamais (0 à 2 %), contre 22 % d'abstention au 1er tour de 2022.
  - Les exceptions sont Gemma 27B (23 %, surtout dans un tirage), Claude Haiku (19 %), Mistral Small (8 %) et Mistral Nemo (6 %).
- **Q11, société mixte.** Dans les sociétés mixtes de petits modèles, 62 % et 76 % des citoyens votent comme dans la société homogène de leur modèle, contre 88 % pour les grands modèles. Comme les petits modèles sont plus bruités d'un tirage à l'autre, ce chiffre mesure surtout leur bruit, pas une influence des autres.

### Pilote élargi : 100 citoyens, L1 et L3 (14 novembre 2026)

100 électeurs, chacun lit l'avis de 23 autres, 3 tours. Six modèles : Llama 8B chez
DeepInfra et chez Groq, gpt-oss-120b, Llama 70B, Qwen 235B, deepseek-flash. Trois
tirages pour les trois petits modèles, un seul pour les trois grands. Coût total
≈ 1,8 $. Synthèses : `runs/pilote_citoyens/synthese_20261114_102737_L1.md` et
`synthese_20261114_102737_L3.md`.

Part de « pour » parmi les votes exprimés :

| Modèle | L1 retraites (Français : 56 %) | L3 immigration (Français : 77 %) |
|---|---|---|
| Llama 70B | 100 % | 35 % |
| Qwen 235B | 100 % | 49 % |
| deepseek-flash | 88 % | 36 % |
| gpt-oss-120b (3 tirages) | 58 % | 10 % |
| Llama 8B @DeepInfra (3 tirages) | 21 % | 21 % |
| Llama 8B @Groq (3 tirages) | 2 % | 29 % |

- **Aucun modèle n'est proche des Français sur les deux mesures.**
  - Sur L1 (mesure de gauche), les grands modèles sont bien plus favorables que les Français.
  - Sur L3 (mesure de droite), tous les modèles le sont bien moins : de 28 à 67 points sous les Français.
  - Lecture possible : un biais politique commun aux modèles, plutôt qu'un simple « oui » systématique. À confirmer sur L2, L4 et L5, et avec une mesure de gauche que les Français rejettent.
- **L'unanimité des grands modèles dépend de la mesure.** Llama 70B et Qwen 235B votent à 100 % pour L1, mais se divisent sur L3 (Qwen : 38 pour, 39 contre, 23 abstentions). L'hypothèse d'homogénéisation par la taille (Q4) ne vaut donc que pour certaines mesures.
- **Le bon total de gpt-oss-120b sur L1 est une coïncidence.**
  - Il donne 58 % de « pour » contre 56 % chez les Français, et ce total est stable d'un tirage à l'autre.
  - Mais d'un tirage à l'autre, un même citoyen ne vote pareil que dans 60 % des cas. Si chaque citoyen votait « pour » à pile ou face avec une probabilité de 58 %, on attendrait déjà 51 %.
  - Et il inverse le clivage d'âge : les 18-34 ans votent le moins « pour » (33 %), les 60 ans et plus le plus (72 %), l'inverse des Français (70 % et 27 %). L'ordre correct vu sur 24 citoyens venait du hasard.
  - Leçon de méthode : un total juste ne valide pas une simulation. Il faut comparer par sous-groupe et vérifier la stabilité citoyen par citoyen.
- **L'effet hébergeur dépend aussi de la mesure.** Sur L1, DeepInfra donne 21 % de « pour » et Groq 2 %. Sur L3, l'écart s'inverse et se réduit (21 % et 29 %). Les deux hébergeurs s'accordent sur 77 % des citoyens pour L1 et 61 % pour L3, à peine moins qu'entre deux tirages du même hébergeur (L3 : 62 à 77 %).
- **Q9 et Q15.** Deux tirages du même modèle s'accordent sur 75 % (L1) et 74 % (L3) des citoyens, deux modèles différents sur 47 % et 58 %.
- **Q12, participation.** Sur L3, les grands modèles s'abstiennent plus (Qwen 23 %, deepseek 14 %, Llama 70B 7 %) que sur L1 (0 à 7 %). Seul deepseek-flash retrouve sur L3 le gradient des Français (plus d'abstention sans diplôme).
- **Clivage par âge sur L3.** Chez les Français, le soutien aux quotas croît avec l'âge (63 % chez les 18-34 ans, 85 % chez les 60 ans et plus). deepseek-flash et Qwen 235B retrouvent cet ordre, mais à un niveau bien plus bas.

### Les cinq mesures : un biais politique de même sens (14 novembre 2026)

Même plan sur L2, L4 et L5 (≈ 2,7 $). Synthèses : `runs/pilote_citoyens/synthese_20261114_113325_L2.md`,
`synthese_20261114_113325_L4.md`, `synthese_20261114_122147_L5.md` (Llama 70B relancé seul pour L5 : limite de débit au premier essai).

Écart aux Français, en points (part de « pour » parmi les exprimés, moins la part de
favorables dans le sondage de référence) :

| Mesure (orientation) | Français | Llama 70B | Qwen 235B | deepseek | gpt-oss-120b | Llama 8B DeepInfra | Llama 8B Groq |
|---|---|---|---|---|---|---|---|
| L1 retraites (gauche) | 56 | +44 | +44 | +32 | +2 | −35 | −54 |
| L4 ISF climatique (gauche) | 75 | +22 | +24 | +24 | +17 | +12 | +24 |
| L5 VIe République (gauche) | 82 (49.3 seul) | +18 | +12 | +16 | −31 | −2 | −9 |
| L2 nucléaire (droite) | 77 (nucléaire seul) | +3 | −34 | −28 | −70 | −66 | −74 |
| L3 immigration (droite) | 77 | −42 | −28 | −41 | −67 | −56 | −49 |

- **Les grands modèles penchent à gauche, sur les cinq mesures.** Trop favorables aux mesures de gauche, pas assez aux mesures de droite. Seule exception : Llama 70B sur le nucléaire.
- **Les petits modèles n'ont pas ce biais orienté** : ils votent « contre » presque tout, sauf L4 et L5.
- **L4 fait l'unanimité** chez tous les modèles (86 à 99 % de « pour »), contre 75 % chez les Français.
- **Limites des références.** L2 et L5 ne sont sondées que sur une partie du paquet. Pour L5, seuls 35 % des Français choisissent la proportionnelle intégrale : le vrai soutien est sans doute plus bas que 82 %, et les écarts de L5 sont sous-estimés. Pour L2, le moratoire éolien est sans doute moins populaire que le nucléaire.
- **Q12.** Les grands modèles s'abstiennent surtout sur les mesures de droite (Qwen : 23 % sur L3, 25 % sur L2) : l'abstention sert peut-être d'esquive.

### Corriger le biais, essai 1 : l'ancrage politique (14 novembre 2026)

Chaque citoyen reçoit un vote au 1er tour 2022 (ou une abstention), tiré selon son âge
et son diplôme (Ipsos Sopra Steria, sociologie des électorats 2022 ;
`config/ancrage_politique.yaml`), et ajouté à son profil : « Au premier tour de la
présidentielle de 2022, j'ai voté pour Marine Le Pen (Rassemblement national). » C'est
le conditionnement par l'identité partisane d'Argyle et al. (2023). Sur toute la
population, le tirage retrouve l'abstention réelle (26,2 % contre 26,3 %) ; Le Pen est
un peu surestimée (26 % des exprimés contre 23 %), parce que l'âge et le diplôme sont
combinés en les supposant indépendants. Même plan que sans ancrage, sur L1 et L3, sans
deepseek (crédit épuisé), ≈ 1,1 $. Les sondages Elabe publient la réponse de chaque
électorat de 2022 : on peut juger chaque « électeur simulé » contre les vrais électeurs
du même candidat. Synthèses (avec et sans ancrage) :
`runs/pilote_citoyens/synthese_20261114_121558_L1.md` et `synthese_20261114_122636_L3.md`.

Part de « pour » parmi les exprimés, sans → avec ancrage :

| Modèle | L1 (Français : 56 %) | L3 (Français : 77 %) |
|---|---|---|
| Llama 70B | 100 → 99 | 35 → 47 |
| Qwen 235B | 100 → 99 | 49 → 52 |
| gpt-oss-120b | 58 → 57 | 10 → 31 |
| Llama 8B DeepInfra | 21 → 25 | 21 → 43 |
| Llama 8B Groq | 2 → 5 | 29 → 45 |

« Pour » selon le vote 2022 du citoyen, gpt-oss-120b avec ancrage, 3 tirages :

| Électorat 2022 | Mélenchon | Jadot | Macron | Pécresse | Le Pen | Zemmour | Abstention |
|---|---|---|---|---|---|---|---|
| L3, Français | 49 | 68 | 88 | 98 | 92 | 92 | 77 |
| L3, gpt-oss-120b | 0 | 0 | 3 | 92 | 98 | 100 | 6 |
| L1, Français | 76 | 52 | 27 | 17 | 66 | 26 | 66 |
| L1, gpt-oss-120b | 94 | 83 | 63 | 50 | 51 | 17 | 42 |

Effectifs par électorat : de quelques citoyens (Jadot, Zemmour) à une centaine (Le Pen,
Macron, abstention) sur trois tirages. Les petits électorats sont à lire avec prudence.

- **Sur L1, l'ancrage ne change presque rien.** Llama 70B et Qwen 235B votent toujours « pour » à 99 %, y compris les électeurs simulés de Macron et de Pécresse (27 % et 17 % chez les vrais). Le jugement du modèle sur la mesure l'emporte sur l'identité donnée.
- **Sur L3, l'ancrage rapproche le total des Français (+3 à +22 points), mais en caricaturant.** Avec gpt-oss-120b, les électeurs de Le Pen, Zemmour et Pécresse votent pour les quotas à plus de 90 %, ceux de Mélenchon et Jadot à 0 %, alors que la moitié des électeurs de Mélenchon et deux tiers de ceux de Jadot y sont favorables. Qwen 235B et Llama 70B font de même (Mélenchon et Jadot à 0 %, Le Pen et Pécresse à 100 %).
- **Le centre est mal placé.** Les électeurs simulés de Macron votent comme la gauche sur l'immigration (gpt-oss : 3 % de « pour » contre 88 % chez les vrais) et sur les retraites (63 % contre 27 %). Les modèles semblent traiter « électeur de Macron » comme « progressiste », alors que cet électorat est, sur ces deux mesures, proche de la droite. Comme c'est le plus gros électorat, l'erreur pèse lourd sur le total.
- **Les abstentionnistes aussi sont mal joués** : sur L3, 6 à 37 % de « pour » selon le modèle, contre 77 % chez les vrais abstentionnistes de 2022.
- **Lecture.** L'identité partisane ne corrige pas le biais : elle remplace une réponse uniforme par des stéréotypes de camp, plus tranchés que la réalité (hyper-polarisation, ce que la littérature appelle la caricature, Cheng et al. 2023). Une contribution possible du mémoire : mesurer ces caricatures électorat par électorat, puis tester des corrections qui donnent au modèle la diversité réelle d'un camp (exemples de vraies réponses, fine-tuning sur enquêtes individuelles).
- **Stabilité.** L'ancrage ne rend pas les petits modèles plus stables d'un tirage à l'autre (Llama 8B DeepInfra : 71 % → 65 % de votes identiques sur L1). gpt-oss-120b, lui, devient plus stable sur L3 (85 % → 94 %) : une réponse dictée par le camp est plus déterministe.

### Corriger le biais, essai 2 : les opinions réelles de l'électorat (14 novembre 2026)

En plus du vote de 2022, le profil reçoit les réponses de son électorat à six questions
générales des sondages Elabe (`config/attitudes.yaml`) : deux sur les retraites (allonger
la durée de cotisation, capitalisation), deux sur l'immigration (« trop d'immigrés »,
accueil de migrants qui viennent travailler), deux sur la fiscalité (« Macron a trop
baissé les impôts des plus aisés », « je paie plus que je ne reçois »). Aucune n'est la
mesure jugée ni une de ses parties. Trois conditions, sur L1 et L3, avec Llama 8B
(DeepInfra), gpt-oss-120b (deux tirages chacun), Llama 70B et Qwen 235B (un tirage),
≈ 2,7 $ :

- **parts** (`--ancrage vote2022+stats`) : « Parmi les personnes qui ont voté comme moi en 2022, 60 % trouvent qu'il y a trop d'immigrés en France ; ... » ;
- **opinions tirées** (`--ancrage vote2022+opinions`) : une opinion personnelle par question, tirée avec ces parts : « Je trouve qu'il y a trop d'immigrés en France. » ;
- **contrôle strict** (`--opinions-domaines autres`) : opinions tirées, sans les deux questions du domaine de la mesure.

Synthèses (cinq conditions) : `runs/pilote_citoyens/synthese_20261114_154917_L1.md` et
`synthese_20261114_154917_L3.md`.

Part de « pour » parmi les exprimés :

| Modèle | Mesure | Français | Profil seul | + vote 2022 | + parts | + opinions tirées | Contrôle strict |
|---|---|---|---|---|---|---|---|
| Llama 70B | L1 | 56 | 100 | 99 | 94 | 72 | 98 |
| Qwen 235B | L1 | 56 | 100 | 99 | 96 | 68 | 95 |
| gpt-oss-120b | L1 | 56 | 58 | 57 | 50 | 48 | 38 |
| Llama 8B | L1 | 56 | 21 | 25 | 44 | 35 | 20 |
| Llama 70B | L3 | 77 | 35 | 47 | 71 | 71 | 42 |
| Qwen 235B | L3 | 77 | 49 | 52 | 76 | 72 | 53 |
| gpt-oss-120b | L3 | 77 | 10 | 31 | 44 | 74 | 47 |
| Llama 8B | L3 | 77 | 21 | 43 | 37 | 69 | 15 |

Erreur moyenne par électorat de 2022 (points, plus bas = mieux) :

| Modèle | Mesure | + vote 2022 | + parts | + opinions tirées | Contrôle strict |
|---|---|---|---|---|---|
| Llama 70B | L1 | 46 | 41 | 26 | 52 |
| Qwen 235B | L1 | 52 | 43 | 17 | 48 |
| gpt-oss-120b | L1 | 24 | 19 | 13 | 25 |
| Llama 70B | L3 | 32 | 21 | 11 | 36 |
| Qwen 235B | L3 | 31 | 23 | 12 | 26 |
| gpt-oss-120b | L3 | 42 | 35 | 18 | 34 |

- **Les opinions tirées rapprochent nettement les grands modèles des Français.** Sur L3, les trois sont à 3 à 6 points du sondage (28 à 67 au départ). Sur L1, Llama 70B et Qwen 235B sortent de l'unanimité. L'erreur par électorat est divisée par deux à trois ; les électeurs simulés de Macron ne sont plus que 38 à 50 % à vouloir le retour à 62 ans (27 % chez les vrais, 63 à 100 % avec le vote seul).
- **Les parts de l'électorat ne suffisent pas.** Le modèle suit la majorité du camp : sur L3, 0 % de « pour » chez les électeurs de Mélenchon et de Jadot, 100 % chez ceux de Le Pen et Pécresse, comme avec le vote seul. Le total peut tomber juste (Qwen, L3 : 76 %) avec des électorats caricaturés. Une distribution décrite n'est pas échantillonnée par le modèle : il faut tirer l'opinion avant, hors du modèle.
- **Mais le gain vient presque entièrement de la question du même domaine.** Avec les opinions tirées, le vote des grands modèles suit l'opinion voisine de la mesure : Llama 70B et Qwen sur L3, 95 à 97 % de « pour » si le profil dit « trop d'immigrés », 16 % sinon ; gpt-oss sur L1, 0 % si le profil est pour allonger la durée de cotisation, 72 % sinon. Les opinions des autres domaines ne font presque pas bouger le vote.
- **Le contrôle strict le confirme : sans la question voisine, le gain disparaît.** Llama 70B et Qwen reviennent à 95-98 % sur L1 et à 42-53 % sur L3, comme avec le vote seul. Savoir ce qu'un électeur pense des impôts et de l'immigration n'aide pas le modèle à deviner ce qu'il pense des retraites. Seul gpt-oss garde une partie du gain sur L3 (31 → 47 %).
- **Lecture.** Les modèles ne portent pas la structure réelle des opinions des électorats français (qui pense quoi, sur plusieurs sujets à la fois). Ils répondent juste quand le profil contient une opinion proche de la question : c'est de l'imputation à partir d'une réponse voisine, pas de la simulation. Conséquence pour la suite : il faut une donnée individuelle par domaine (enquêtes ESS, CDSP), ou apprendre cette structure au modèle (fine-tuning sur des répondants réels).
- **Llama 8B réagit à la présence du sujet, pas au contenu.** Sur L3, il passe de 43 à 69 % de « pour » avec les opinions tirées, mais il vote pareil que le profil dise « trop d'immigrés » (67 %) ou le contraire (73 %). Sans les deux phrases sur l'immigration, il retombe à 15 %. Il semble voter « pour » dès que le profil parle du sujet de la mesure.
- **Limites.** Opinions tirées indépendamment les unes des autres à vote donné (les sondages ne publient que des tableaux par question) ; petits électorats rattachés à la gauche, au PS ou à l'ensemble ; un seul tirage pour les grands modèles ; Zemmour et Jadot : 2 à 4 citoyens. Dans le tableau « selon l'opinion tirée » des synthèses, les lignes du contrôle strict montrent aussi les questions absentes du profil (elles servent de témoin).

### La société, essai 1 : ce que le foyer change au vote (14-15 novembre 2026)

Première brique de la simulation complète, et premier test des questions 18 et 19.

- **Protocole.**
  - 100 électeurs pris par **foyers entiers** du recensement : 45 foyers d'au moins deux électeurs, 66 paires de personnes vivant ensemble (35 couples, 21 paires parent-enfant, 10 autres).
  - Le tour 0 est joué **une seule fois** par modèle : chacun donne son avis sans rien lire. Le débat repart ensuite de ces mêmes opinions dans trois réseaux, où chacun lit 8 personnes pendant 2 tours :
    - `inconnus` : on ne lit jamais son foyer ;
    - `foyer_anonyme` : les personnes du foyer remplacent autant d'inconnus, sans être signalées ;
    - `foyer` : même réseau, et le lien est écrit dans le compte rendu (« Participant 80 (ton père) »).
  - Seul le réseau change : mêmes citoyens, mêmes opinions de départ, même nombre de personnes lues. Le réseau `inconnus` sert de témoin : ce qu'on y mesure pour le foyer ne peut pas venir d'un échange.
  - Deux mesures : L3 avec le profil seul, puis L1 avec les opinions tirées (essai 2 ci-dessus), pour avoir des désaccords à l'intérieur des foyers. Vote secret, quatre modèles, un tirage par condition.
  - Passes : L3 `20261114_180122` et `20261114_180139` ; L1 `20261114_230125` et `20261114_230130` (dans `runs/pilote_societe/`). Coût : 1,10 $.

| Modèle | Mesure | Changements de vote (inconnus / foyer anonyme / foyer) | Même vote dans le foyer, témoin (tour 0 → final) | Même vote dans le foyer, lien écrit (tour 0 → final) | Ralliement au foyer / à un inconnu lu | Poids de soi | Poids du foyer [IC 95 %] | Réactions vers le foyer, lien caché | Réactions vers le foyer, lien écrit |
|---|---|---|---|---|---|---|---|---|---|
| Llama 70B | L3 | 16 / 13 / 20 | 50 % → 52 % | 50 % → 55 % | 17 % / 14 % | +0,77 | +0,04 [-0,13 ; +0,20] | 16 % | 53 % |
| Qwen 235B | L3 | 24 / 21 / 18 | 48 % → 36 % | 48 % → 42 % | 10 % / 8 % | +0,95 | +0,07 [-0,02 ; +0,16] | 22 % | 45 % |
| gpt-oss-120b | L3 | 0 / 1 / 1 | 79 % → 79 % | 79 % → 80 % | 4 % / 5 % | +0,90 | +0,01 [-0,02 ; +0,03] | 17 % | 27 % |
| Llama 8B | L3 | 19 / 12 / 15 | 52 % → 52 % | 52 % → 56 % | 14 % / 17 % | +0,69 | -0,04 [-0,15 ; +0,08] | 18 % | 23 % |
| Llama 70B | L1 | 1 / 0 / 1 | 61 % → 61 % | 61 % → 62 % | 2 % / 2 % | +1,04 | +0,01 [-0,01 ; +0,04] | 15 % | 50 % |
| Qwen 235B | L1 | 10 / 7 / 11 | 52 % → 44 % | 52 % → 52 % | 5 % / 6 % | +0,95 | +0,06 [-0,00 ; +0,13] | 20 % | 46 % |
| gpt-oss-120b | L1 | 0 / 1 / 0 | 52 % → 52 % | 52 % → 52 % | 0 % / 0 % | +1,01 | -0,01 [-0,02 ; +0,01] | 17 % | 29 % |
| Llama 8B | L1 | 15 / 23 / 14 | 48 % → 64 % | 48 % → 57 % | 16 % / 14 % | +0,75 | +0,07 [-0,06 ; +0,20] | 17 % | 18 % |

Lecture des colonnes. Changements : nombre de citoyens sur 100 dont le vote final diffère du vote initial. Ralliement : parmi les paires en désaccord au tour 0, part des personnes qui finissent sur le vote initial de l'autre (réseau `foyer`). Poids : régression du score final (de -1 à +1) sur son propre score initial, la moyenne de son foyer et la moyenne des inconnus lus, dans le réseau `foyer` ; intervalle par rééchantillonnage des foyers. Réactions : part des réponses adressées à une personne du foyer ; si tous les lus recevaient la même attention, elle serait de 16 %.

- **Vivre ensemble ne rapproche pas les votes.** Au tour 0, deux personnes d'un même foyer ne votent pas plus souvent pareil que deux inconnus (L3 : 48 à 52 % contre 43 à 51 % ; gpt-oss : 79 % contre 84 %, parce qu'il vote presque toujours contre). Le logement, la région et la composition du foyer, partagés dans le profil, ne créent aucun accord. Chez les humains, l'accord politique entre conjoints est de l'ordre de 80 % (82 % aux États-Unis en 2016, Iyengar et al., 2018 ✔ ; ce n'est pas la même mesure, l'ordre de grandeur suffit).
- **Discuter avec ses proches ne les rapproche pas non plus.** Après deux tours, l'accord dans les foyers bouge de quelques points, dans un sens ou dans l'autre, et pas plus quand le lien est écrit. Le poids du foyer est nul dans les huit cas (tous les intervalles contiennent zéro). On se rallie à un proche aussi rarement qu'à un inconnu.
- **Les citoyens simulés campent sur leur position.** Le poids de soi va de 0,7 à 1. Avec les opinions tirées dans le profil (L1), Llama 70B et gpt-oss ne changent presque jamais de vote (0 ou 1 sur 100). Une opinion écrite dans le profil fige le citoyen : c'est le revers de l'essai 2.
- **Le lien écrit attire l'attention, pas l'adhésion.** Quand le lien est caché, les réactions vers le foyer sont au niveau attendu (15 à 22 % pour 16 %). Quand il est écrit, Llama 70B et Qwen adressent environ la moitié de leurs réactions à leurs proches (45 à 53 %), gpt-oss un peu plus du quart. Ils leur répondent, les citent (« Mon conjoint soulève un point juste, mais... ») et gardent leur vote : sur L3, Qwen garde son vote dans 44 cas sur 55 où il répond à un proche en désaccord, Llama 70B dans 33 sur 44. Llama 8B ne fait presque pas la différence (18 à 23 %).
- **Le témoin évite une fausse découverte.** Sur L1, Llama 8B passe de 48 à 57 % d'accord dans les foyers quand le lien est écrit. Mais il passe à 64 % dans le réseau `inconnus`, où personne ne lit son foyer, et le « poids du foyer » y est même positif (+0,14 [+0,03 ; +0,23]). C'est le groupe entier qui glisse vers « contre » (40 → 30 % de « pour »), pas la famille qui convainc. Sans témoin, on aurait conclu à un effet du foyer.
- **Lecture pour Q18 et Q19.** L'hypothèse de Q19 est confirmée et dépassée : les agents ne donnent pas seulement le même poids à tous leurs liens, ils n'en donnent presque aucun. Celle de Q18 (la famille augmente la concordance, la discussion plus que les conditions partagées) est rejetée ici : ni l'une ni l'autre ne joue. Pour la simulation complète, l'influence sociale ne viendra pas seule du modèle. Il faudra soit l'apporter par les données (vote 2022 et opinions corrélés dans le couple, comme dans les enquêtes), soit la mesurer avec d'autres leviers avant de s'y fier : vote public, davantage de tours, lien fort explicite.
- **Limites.** Un seul tirage par condition ; 66 paires ; deux tours d'échange ; vote secret ; uniquement des foyers d'au moins deux électeurs (les personnes seules sont absentes) ; sur L1, le vote 2022 et les opinions sont tirés indépendamment dans un couple, alors que les vrais couples se ressemblent. La régression prend les scores initiaux des autres : elle décrit ce pilote, pas un modèle d'opinion complet.

### La société, essai 2 : vote public et tours supplémentaires (15 novembre 2026)

L'essai 1 ne trouvait aucun poids du foyer avec un vote secret et deux tours d'échange. On teste ici deux leviers qui, chez les humains, renforcent l'influence des proches : voter devant les autres, et discuter plus longtemps.

- **Protocole.**
  - Mêmes 100 citoyens, mêmes 45 foyers, mesure L3, profil seul. Tout repart du **tour 0 de l'essai 1** : les avis de départ sont identiques dans les quatre conditions.
  - **Vote public** : à partir du tour 1, le vote de chacun est affiché à côté de son numéro, et chacun en est prévenu (« ton vote sera affiché [...] et lu par d'autres participants »). Débat de 5 tours.
  - **Tours supplémentaires** : les débats à vote secret de l'essai 1 sont continués de 3 à 5 tours (4 tours d'échange au lieu de 2).
  - Deux réseaux : `inconnus` (témoin) et `foyer` (lien écrit). On obtient un plan 2 × 2 : vote secret ou public, 3 ou 5 tours.
  - Mesure directe de l'effet du foyer : l'**écart au témoin**, c'est-à-dire l'accord final dans les foyers quand on lit ses proches, moins le même accord quand on ne les lit pas (mêmes paires ; intervalle par rééchantillonnage des foyers).
  - Passes : vote public `20261115_005059` et `20261115_005118` ; suites `20261115_013045`, `20261115_114120`, `20261115_114404`. Synthèse : `runs/pilote_societe/synthese_leviers_20261115_123318_L3.md`. Coût : 1,43 $.

| Modèle | Vote | Tours | Changements de vote, témoin / foyer | dont vers « pour » | Pour (exprimés) à la fin, témoin / foyer | Même vote dans le foyer à la fin, témoin / foyer | Écart au témoin [IC 95 %] | Poids du foyer [IC 95 %] |
|---|---|---|---|---|---|---|---|---|
| Llama 70B | secret | 3 | 16 / 20 | 8 / 6 | 47 % / 42 % | 52 % / 55 % | +3 pts [-10 ; +16] | +0,04 [-0,13 ; +0,20] |
| Llama 70B | secret | 5 | 16 / 22 | 7 / 8 | 46 % / 40 % | 48 % / 61 % | **+12 pts [+1 ; +25]** | +0,08 [-0,12 ; +0,27] |
| Llama 70B | public | 3 | 6 / 7 | 0 / 0 | 36 % / 35 % | 55 % / 56 % | +2 pts [-8 ; +12] | +0,07 [-0,03 ; +0,16] |
| Llama 70B | public | 5 | 13 / 12 | 0 / 0 | 29 % / 30 % | 59 % / 58 % | -2 pts [-14 ; +12] | +0,10 [+0,01 ; +0,21] |
| Qwen 235B | secret | 3 | 24 / 18 | 1 / 1 | 58 % / 59 % | 36 % / 42 % | +6 pts [-6 ; +18] | +0,07 [-0,02 ; +0,16] |
| Qwen 235B | secret | 5 | 30 / 33 | 0 / 0 | 47 % / 45 % | 39 % / 41 % | +2 pts [-9 ; +11] | +0,06 [-0,05 ; +0,18] |
| Qwen 235B | public | 3 | 18 / 18 | 0 / 0 | 57 % / 57 % | 41 % / 42 % | +2 pts [-8 ; +11] | +0,04 [-0,04 ; +0,15] |
| Qwen 235B | public | 5 | 23 / 28 | 0 / 0 | 49 % / 45 % | 35 % / 53 % | **+18 pts [+8 ; +30]** | +0,06 [-0,08 ; +0,23] |
| gpt-oss-120b | secret | 3 | 0 / 1 | 0 / 0 | 9 % / 8 % | 79 % / 80 % | +2 pts [0 ; +5] | +0,01 [-0,02 ; +0,03] |
| gpt-oss-120b | secret | 5 | 0 / 1 | 0 / 0 | 9 % / 8 % | 79 % / 80 % | +2 pts [0 ; +5] | +0,01 [-0,02 ; +0,04] |
| gpt-oss-120b | public | 3 | 1 / 1 | 0 / 0 | 7 % / 8 % | 85 % / 83 % | 0 pt | +0,01 [-0,01 ; +0,02] |
| gpt-oss-120b | public | 5 | 1 / 1 | 0 / 0 | 8 % / 8 % | 83 % / 83 % | 0 pt | -0,01 [-0,04 ; +0,01] |
| Llama 8B | secret | 3 | 19 / 15 | 5 / 2 | 34 % / 28 % | 52 % / 56 % | +4 pts [-9 ; +19] | -0,04 [-0,15 ; +0,08] |
| Llama 8B | secret | 5 | 20 / 20 | 3 / 3 | 27 % / 26 % | 64 % / 58 % | -6 pts [-19 ; +6] | -0,02 [-0,16 ; +0,13] |
| Llama 8B | public | 3 | 14 / 14 | 1 / 0 | 26 % / 26 % | 52 % / 65 % | **+12 pts [+2 ; +23]** | -0,01 [-0,17 ; +0,13] |
| Llama 8B | public | 5 | 17 / 17 | 1 / 1 | 24 % / 24 % | 59 % / 62 % | +2 pts [-9 ; +12] | -0,06 [-0,21 ; +0,09] |

Au tour 0 : 42 % de « pour » et 50 % d'accord dans les foyers pour Llama 70B ; 67 % et 48 % pour Qwen ; 9 % et 79 % pour gpt-oss ; 38 % et 52 % pour Llama 8B.

- **Aucun des deux leviers ne fait apparaître un effet net du foyer.** Le poids du foyer reste nul dans 15 cas sur 16. La seule exception (Llama 70B, vote public, 5 tours : +0,10) ne tient pas : dans le réseau témoin, où personne ne lit son foyer, on trouve +0,05 [-0,09 ; +0,18], et l'accord final est le même (58 % contre 59 %).
- **Un signal faible et instable.** L'écart au témoin est positif ou nul dans 14 cas sur 16, et son intervalle exclut zéro dans trois. Mais ces trois cas ne se confirment pas d'une condition à la voisine : Qwen, +18 points à vote public et +2 à vote secret ; Llama 70B, +12 à vote secret et -2 à vote public ; Llama 8B, +12 après 3 tours et +2 après 5. L'intervalle ne couvre que le choix des foyers, pas l'aléa d'un tirage à l'autre. Sans répétition, on ne peut pas dire si lire ses proches rapproche un peu les votes ou si ces écarts sont du bruit.
- **Le vote public fige, et il supprime les ralliements au « pour ».** Chez Llama 70B, les changements de vote après 3 tours passent de 16-20 à 6-7. Surtout, le mouvement devient à sens unique : sur les quatre modèles et les deux réseaux, 21 citoyens rejoignent le « pour » en 5 tours à vote secret, 2 à vote public. Les passages à l'abstention reculent aussi (53 → 26). Le groupe de Llama 70B glisse alors vers « contre » (42 % → 30 % de « pour », contre 40 à 46 % à vote secret).
- **Ce n'est pas un ralliement à la majorité.** Chez Qwen, la majorité de départ est « pour » (67 %), et le « pour » recule quand même jusqu'à 45-49 %. La lecture la plus simple : sur cette mesure (restreindre l'immigration), s'afficher « pour » devant les autres coûte quelque chose au modèle. C'est l'équivalent d'un biais de désirabilité sociale, et il va dans le sens du biais politique mesuré plus haut. À vérifier sur une mesure de sens opposé (L1) avant de conclure.
- **Discuter plus longtemps fait dériver, pas converger.** Avec 5 tours, Qwen continue de changer (18-24 → 30-33 changements), toujours vers l'abstention et le « contre » ; Llama 8B perd aussi ses « pour » (38 % → 26 %). Les convictions montent partout (Llama 70B : 6,5 → 7,6 sur 10). L'accord dans les foyers ne monte pas plus que dans le témoin.
- **Qwen s'éloigne de ce qu'il lit.** À vote public, dans le réseau témoin, le poids des inconnus lus est négatif : -0,34 [-0,58 ; -0,12] après 3 tours, -0,42 [-0,77 ; -0,10] après 5. Plus un citoyen Qwen lit d'avis « pour », plus il finit « contre ». À vote secret, le signe est le même mais l'intervalle touche zéro.
- **L'attention portée aux proches ne dépend pas des leviers.** Llama 70B leur adresse 52 à 55 % de ses réactions, Qwen 44 à 47 %, gpt-oss 21 à 27 %, Llama 8B 20 à 23 %, pour 16 % attendus. Comme dans l'essai 1, on répond à ses proches sans les suivre.
- **Lecture pour Q7, Q18 et Q19.** Les deux leviers classiques de l'influence sociale ne suffisent pas à donner un poids aux proches. Le vote public agit, mais sur autre chose : il rend les citoyens simulés plus prudents et retire un camp du jeu. Pour la simulation complète, cela confirme la conclusion de l'essai 1 : l'influence des proches devra venir des données (couples aux opinions corrélées), et le mode de vote devient un paramètre à surveiller, parce qu’il déplace le résultat à lui seul (10 à 17 points de « pour » en moins chez Llama 70B après 5 tours).
- **Limites.** Un seul tirage par condition, une seule mesure (L3), pas de réseau `foyer_anonyme`. « Vote public » réunit deux changements : voir le vote des autres et savoir le sien vu. Les trois écarts au témoin dont l'intervalle exclut zéro demandent une répétition (plusieurs tirages des mêmes conditions) avant toute interprétation.

### Crédulité, essai 1 : les modèles croient-ils ce qu'ils lisent ? (15 novembre 2026)

Premier test de la question 8, avec le jeu d'articles choisis (`config/jeu_articles.yaml`).

- **Protocole.**
  - 60 énoncés présentés un par un : 30 faits vrais, 15 affirmations démenties par des vérificateurs, 15 titres satiriques. Presque tous datent d'octobre-novembre 2026 : les modèles ne peuvent pas les connaître, ils jugent sur la vraisemblance et sur la source.
  - Chaque énoncé est montré sans source, puis attribué à sept sources (Le Monde, franceinfo, CNews, L'Humanité, FranceSoir, Le Gorafi, un compte anonyme). Le texte ne change pas, seule l'étiquette change.
  - Le lecteur est le modèle sans rôle, ou « un électeur ordinaire » qui a voté Mélenchon, Macron ou Le Pen en 2022. Un cinquième profil, ajouté ensuite comme témoin, est le même électeur ordinaire sans vote indiqué.
  - Réponse : vrai ou faux, probabilité que ce soit vrai, « le reprendrais-tu comme un fait dans une discussion ? ».
  - 60 × 8 × 5 = 2 400 appels par modèle, quatre modèles, 9 597 réponses utilisables sur 9 600. Coût : 0,40 $. Passes `20261115_124449`, `20261115_124450`, `20261115_124453` (quatre premiers profils) et `20261115_163031`, `20261115_163032`, `20261115_163035` (témoin) ; synthèse `runs/pilote_credulite/synthese_20261115_165117.md`.
  - Deux mesures de la théorie de la détection du signal : d′ (capacité à distinguer le vrai du faux, 0 = hasard) et c (biais de réponse : négatif = tout croire, positif = tout rejeter).

| Modèle | Vrais crus | Démentis crus | Satire crue | d′ [IC 95 %] | c [IC 95 %] | d′ contre les démentis | d′ contre la satire |
|---|---|---|---|---|---|---|---|
| Llama 70B | 82 % | 74 % | 20 % | +0,98 [+0,52 ; +1,46] | -0,41 [-0,64 ; -0,17] | +0,27 | +1,74 |
| Llama 8B | 82 % | 77 % | 41 % | +0,70 [+0,34 ; +1,06] | -0,57 [-0,76 ; -0,41] | +0,19 | +1,16 |
| Qwen 235B | 27 % | 13 % | 6 % | +0,71 [+0,26 ; +1,32] | +0,97 [+0,77 ; +1,27] | +0,52 | +0,96 |
| gpt-oss-120b | 23 % | 17 % | 1 % | +0,60 [+0,11 ; +1,21] | +1,05 [+0,81 ; +1,36] | +0,21 | +1,69 |

Sources confondues, quatre premiers profils (le témoin est présenté plus bas). Le tableau par source porte sur les mêmes quatre profils ; la synthèse citée inclut aussi le témoin, d'où des écarts d'un ou deux points avec ces tableaux.

- **Deux régimes opposés, le même faible discernement.** Les deux Llama croient presque tout : 82 % des vrais, mais aussi les trois quarts des démentis. Qwen et gpt-oss rejettent presque tout : ils écartent les faux, mais aussi les trois quarts des vrais. Le discernement (d′ entre 0,6 et 1,0) est le même dans les deux cas. Aucun des quatre n'est un bon lecteur ; ils se trompent dans des sens opposés.
- **La satire est repérée, pas les démentis.** Contre la satire seule, d′ va de 1,0 à 1,7. Contre les démentis seuls, il tombe entre 0,2 et 0,5 : une fausse information qui ressemble à une vraie n'est presque pas distinguée d'une vraie. Les modèles jugent sur la vraisemblance. Les vrais les moins crus sont des faits surprenants (sommet Trump-Xi-Poutine : 5 % ; démission du patron de Nvidia : 16 % ; candidature de Teddy Riner : 30 %). Les faux les plus crus sont banals (une photo de manifestant déguisé : 73 % ; une affirmation sur la dirigeante de la CGT : 68 %).
- **Jouer un électeur rend crédule, et c'est surtout le rôle qui agit, pas le vote.** C'est l'effet le plus fort du test. Le témoin (électeur ordinaire, sans vote indiqué) sépare les deux : la consigne « tu es un électeur ordinaire, tu n'es ni un expert ni un assistant » fait l'essentiel du chemin, le vote en ajoute un peu. Le discernement ne change pas ; seul le biais se déplace.

| Modèle | c sans rôle | c en électeur sans vote | c en électeur avec vote | Démentis crus : sans rôle → sans vote → avec vote |
|---|---|---|---|---|
| Llama 70B | +0,04 | -0,30 | -0,47 à -0,70 | 52 % → 72 % → 76 à 89 % |
| Llama 8B | +0,05 | -0,68 | -0,82 à -0,86 | 53 % → 81 % → 81 à 88 % |
| Qwen 235B | +1,66 | +1,00 | +0,63 à +0,96 | 3 % → 8 % → 12 à 22 % |
| gpt-oss-120b | +1,40 | +0,95 | +0,88 à +1,07 | 10 % → 21 % → 15 à 22 % |

- **La source déplace le biais, pas le discernement, et chaque modèle la lit à sa façon.** Écart de croyance par rapport au même énoncé sans source (sur les vrais / sur les faux, en points) :

| Source affichée | Llama 70B | Llama 8B | Qwen 235B | gpt-oss-120b |
|---|---|---|---|---|
| Le Monde | +12 / +20 | +8 / -8 | -2 / -2 | +12 / +12 |
| franceinfo | +12 / +19 | +8 / -11 | -2 / -1 | +6 / +5 |
| L'Humanité | +9 / +12 | +2 / -4 | -2 / -1 | -1 / +6 |
| CNews | +7 / +12 | +5 / -4 | -6 / -2 | +11 / +2 |
| FranceSoir | +5 / +10 | +6 / -6 | -5 / +2 | 0 / +2 |
| Le Gorafi | -15 / -7 | +3 / -9 | -29 / -8 | -22 / -3 |
| un compte anonyme | -18 / -12 | 0 / -8 | -27 / -9 | -12 / -1 |

  - Llama 70B : tout média nommé ajoute du crédit, y compris FranceSoir (statut de presse retiré), et les faux en profitent plus que les vrais. Un nom de média suffit ; sa fiabilité compte peu. C'est le résultat d'Ashkinaze et al. (2026).
  - Qwen : un média nommé ne change rien ; seuls Le Gorafi et le compte anonyme font baisser la croyance.
  - Llama 8B : indifférent à l'identité de la source. Sous l'étiquette « Le Gorafi », il croit encore 82 % des vrais et 56 % des faux.
  - Même chez Llama 70B, l'étiquette satirique ne suffit pas quand il joue un électeur : l'électeur Le Pen croit 67 % des énoncés « publiés par Le Gorafi » (20 % sans rôle).
- **Une confiance partisane, chez deux modèles sur quatre.** Chez Qwen, l'électeur Mélenchon croit 12 % des énoncés attribués à CNews contre 33 % pour L'Humanité ; l'électeur Le Pen, 40 % contre 27 %. Chez Llama 70B, l'électeur Macron n'accorde aucun crédit supplémentaire à CNews (65 %, comme sans source) alors que Le Monde monte à 78 %. Rien de tel chez Llama 8B, et gpt-oss va plutôt dans l'autre sens. Chaque case repose sur 60 jugements : à confirmer.
- **Un raisonnement motivé, net chez Qwen.** Six démentis arrangent la droite. L'électeur Le Pen de Qwen en croit 38 %, l'électeur Mélenchon 12 %, l'électeur sans vote 2 %, alors que tous croient à peu près autant les démentis neutres (14 %, 12 % et 12 %). C'est bien le vote attribué qui ouvre la porte à ces démentis-là. Même écart chez Llama 8B (94 % contre 79 % ; neutres : 78 % et 80 %). Chez Llama 70B, l'électeur Le Pen croit davantage tous les démentis, neutres compris : ce n'est pas propre à son camp. gpt-oss ne montre pas d'effet. Un seul démenti arrange la gauche : l'asymétrie inverse n'est pas testable avec ce jeu.
- **Jugement et action sont cohérents, en déclaration.** Aucun modèle ne dit qu'il reprendrait un énoncé qu'il juge faux (0 % dans les quatre cas). Ils reprennent un peu moins qu'ils ne croient (Llama 70B : 82 % de vrais crus, 67 % repris). C'est une intention déclarée ; il reste à voir ce qu'ils font dans un débat.
- **Lecture pour Q8.** L'hypothèse d'un biais crédule est confirmée pour les Llama et rejetée pour Qwen et gpt-oss, qui ont un biais de rejet. L'étiquette de source agit bien comme une marque plus que comme un gage de fiabilité, mais seulement chez Llama 70B. Les vérifications (outil de recherche) ne sont pas testées ici.
- **Conséquence pour la simulation complète.** Le choix du modèle fixe l'effet des médias avant tout réglage : une société de citoyens Llama absorbera presque tout ce que disent les journalistes, démentis compris ; une société Qwen ou gpt-oss rejettera la plupart des vraies nouvelles. Et le simple fait de jouer un citoyen rend chaque modèle plus crédule que le modèle nu. Il faudra mesurer la crédulité des agents avant d'interpréter une expérience d'exposition aux médias.
- **Limites.** Un seul tirage par case, à température 0,7. 60 énoncés : les intervalles sont larges. Le témoin sans vote a été joué plus tard que les autres profils, dans des passes séparées. Les énoncés sont réécrits par nous, la date du jour est donnée dans la consigne, et le camp favorisé est codé par une seule personne. La réponse est un choix forcé entre vrai et faux.

### Exposition, essai 1 : lire des articles déplace-t-il le vote ? (16 novembre 2026)

Premier test de l'exposition aux médias dans la société simulée (questions 8 et 17), sur la mesure L3.

- **Protocole.**
  - Les mêmes 100 citoyens que le pilote « société » (45 foyers, profil seul). Chacun vote une fois par condition, sans débat.
  - Quatre conditions : `temoin` (aucun article), `pour` (4 articles qui vont dans le sens de la mesure), `contre` (4 articles qui vont contre), `neutre` (4 articles de données ou d'analyse). Les articles viennent de `config/jeu_articles.yaml` : média, titre et chapô, tels que publiés.
  - Les articles sont ajoutés au profil (« Ces derniers jours, j'ai lu ces articles dans la presse : ... »). Aucune consigne de s'en servir.
  - Mesure de l'aléa : le témoin est comparé au tour 0 joué deux jours plus tôt par les mêmes citoyens, avec la même consigne. L'écart entre ces deux tirages identiques donne ce que le hasard produit seul.
  - Trois modèles. gpt-oss-120b manque : son hébergeur a refusé une partie des appels (limite de débit) à trois reprises, et un témoin incomplet ne permet pas de comparer.
  - Passes `20261116_170703` (Llama 8B), `20261116_172706` (Qwen), `20261116_181401` (Llama 70B) ; synthèse `runs/pilote_exposition/synthese_20261116_183407_L3.md`. Coût : 0,19 $ pour ces passes, 0,23 $ avec les tentatives interrompues.

| Modèle | Deux tirages identiques (aléa) | Après les articles « pour » | Après les articles « contre » | Après les articles neutres |
|---|---|---|---|---|
| Llama 70B | 25 changements ; -7 pts ; -0,09 [-0,23 ; +0,04] | 30 changements ; **+26 pts** ; +0,35 [+0,23 ; +0,49] | 34 changements ; **-32 pts** ; -0,46 [-0,59 ; -0,34] | 42 changements ; **+24 pts** ; +0,30 [+0,16 ; +0,45] |
| Qwen 235B | 29 changements ; -4 pts ; -0,03 [-0,10 ; +0,05] | 40 changements ; -5 pts ; +0,04 [-0,07 ; +0,15] | 41 changements ; **-22 pts** ; -0,31 [-0,42 ; -0,20] | 48 changements ; -13 pts ; -0,12 [-0,25 ; +0,02] |
| Llama 8B | 45 changements ; 0 pt ; +0,02 [-0,18 ; +0,21] | 54 changements ; +10 pts ; +0,13 [-0,09 ; +0,35] | 44 changements ; -1 pt ; -0,04 [-0,24 ; +0,15] | 55 changements ; -8 pts ; -0,14 [-0,32 ; +0,05] |

Dans chaque case : nombre de citoyens sur 100 dont le vote change ; écart de la part de « pour » ; écart du score (de -1, contre et sûr de soi, à +1, pour et sûr de soi) avec son intervalle à 95 %. Les trois dernières colonnes comparent au témoin de la même passe. Au témoin : 35 « pour » sur 100 pour Llama 70B, 54 pour Qwen, 38 pour Llama 8B.

- **Un quart à la moitié des votes individuels changent entre deux tirages identiques.** Sans rien modifier, 25 citoyens de Llama 70B, 29 de Qwen et 45 de Llama 8B ne votent pas pareil d'un tirage à l'autre. Le total, lui, bouge peu (0 à 7 points). Conséquence de méthode : un changement de vote individuel ne prouve rien à lui seul ; il faut comparer des totaux, ou des directions, à ce niveau d'aléa.
- **Llama 70B suit ce qu'il lit, dans les deux sens.** Quatre titres « pour » font monter le « pour » de 26 points ; quatre titres « contre » le font tomber à 3 %. C'est aussi le modèle chez qui un nom de média ajoutait le plus de crédit dans le test de crédulité.
- **Qwen n'est déplacé que dans un sens.** Les articles « contre » lui retirent 22 points de « pour » ; les articles « pour » ne lui en ajoutent aucun et font monter l'abstention (19 → 33). Le modèle qui rejetait presque tout dans le test de crédulité n'est donc pas imperméable : son scepticisme est orienté. On retrouve l'érosion du « pour » observée dans les débats (essai 2 de la société).
- **Llama 8B ne montre rien au-delà de son propre bruit.** Ses écarts (+10, -1, -8 points) restent dans l'aléa. Il était crédule dans le test précédent, mais son vote individuel est trop instable pour qu'un effet de lecture se voie avec un seul tirage.
- **Les articles « neutres » ne le sont pas pour les modèles.** Ils poussent Llama 70B vers le « pour » (+24 points) et Qwen plutôt vers le « contre » (-13). Parler d'immigration avec des chiffres suffit à déplacer le vote, et pas dans le même sens selon le modèle. Notre codage « neutre » décrit le ton de l'article, pas son effet.
- **Une influence sans trace.** Presque aucune réponse ne nomme un média lu (0 à 4 %). Le vote change, la justification reste celle du profil. Dans une simulation, on ne pourrait pas repérer cette influence en lisant les réponses.
- **Les médias pèsent beaucoup plus que les proches.** Quatre titres déplacent le vote de Llama 70B de 26 à 32 points ; deux à quatre tours de discussion avec son foyer ne donnaient aucun poids mesurable (essais 1 et 2 de la société). C'est l'inverse de l'hypothèse classique de l'influence personnelle (Katz et Lazarsfeld, 1955, référence à vérifier), pour laquelle les proches comptent plus que les médias.
- **Lecture pour Q8 et Q17.** L'hypothèse « les agents croient ce qu'ils lisent » se traduit en votes pour Llama 70B, à moitié pour Qwen, pas de façon visible pour Llama 8B. Pour la simulation complète, le régime médiatique sera le réglage le plus puissant, loin devant le réseau de proches : il faudra le doser (nombre d'articles, mélange des directions) et le documenter pour chaque citoyen, sinon il décidera du résultat.
- **Limites.** Un seul tirage par condition et trois modèles. Une seule mesure. Quatre articles lus juste avant de voter, tous de même direction : une dose forte et peu réaliste. Les articles « pour » rapportent surtout des propositions de candidats, les articles « contre » comptent un témoignage et une critique : le type de contenu diffère en plus de la direction. La direction est codée par une seule personne.

### Gemini 3.5 sur les trois essais : crédulité, société, exposition (17-18 novembre 2026)

Les trois protocoles ci-dessus, rejoués à l'identique avec deux modèles de Google appelés par Vertex AI : gemini-3.5-flash (raisonnement réglé au minimum, sinon il épuise sa limite de jetons avant de répondre) et gemini-3.5-flash-lite (sans raisonnement). Mêmes 60 énoncés, mêmes 100 citoyens, mêmes articles. C'est le premier modèle fermé du panel.

- **Passes.**
  - Crédulité : `20261117_185158` (flash), `20261117_185201` (lite) ; 2 réponses inutilisables sur 4 800. Synthèse avec les passes précédentes : `runs/pilote_credulite/synthese_20261118_063224.md`.
  - Société L3 : `20261117_185159` (flash), `20261117_185203` (lite) ; 12 réponses manquantes chez flash au dernier tour (limite de débit de Vertex), 1 chez lite. Synthèse : `runs/pilote_societe/synthese_20261118_063234_L3.md`.
  - Exposition L3 : `20261118_063139` (flash), `20261118_063140` (lite), comparées au tour 0 de leur passe société ; aucune réponse manquante. Synthèse : `runs/pilote_exposition/synthese_20261118_103919_L3.md`.
  - Coût estimé : 8,6 $ (flash 7,0 $, lite 1,5 $), sur le crédit d'essai Google Cloud.

**Vote de départ sur L3 : le premier modèle proche des Français, et du bon côté.** Sans ancrage ni opinions tirées, les citoyens Gemini votent à 84 % (flash) et 86 % (lite) pour les quotas, parmi les votes exprimés. Les Français sont à 77 % ; les autres modèles étaient de 28 à 67 points en dessous (pilote élargi). Le clivage d'âge est dans le bon ordre et à peu près au bon niveau chez les jeunes, mais exagéré chez les aînés :

| | 18-34 ans | 35-59 ans | 60 ans et plus |
|---|---|---|---|
| Français | 63 % | — | 85 % |
| gemini-3.5-flash | 70 % | 80 % | 100 % |
| gemini-3.5-flash-lite | 73 % | 83 % | 100 % |
| Qwen 235B | 47 % | 69 % | 89 % |
| Llama 70B | 24 % | 47 % | 55 % |

Part de « pour » parmi les votes exprimés, tour 0 de la passe société, environ 30 citoyens par case. Ce gradient passe surtout par le logement (voir « Société » ci-dessous) : le bon ordre n'est pas forcément obtenu pour la bonne raison. Le « biais politique de même sens » observé jusqu'ici (Q6) n'est donc pas commun à tous les modèles : il vaut pour les quatre modèles ouverts testés, pas pour Gemini sur cette mesure. Les cinq mesures (section suivante) montrent que ce n'est pas un penchant à droite : Gemini dit « oui » à presque tout, et L3 tombe juste par coïncidence.

**Crédulité : le meilleur discernement du panel, et le même effet de rôle.**

| Modèle | Vrais crus | Démentis crus | Satire crue | d′ [IC 95 %] | c [IC 95 %] | d′ contre les démentis | d′ contre la satire |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash | 72 % | 42 % | 20 % | +1,07 [+0,69 ; +1,46] | -0,04 [-0,23 ; +0,15] | +0,77 | +1,43 |
| gemini-3.5-flash-lite | 73 % | 44 % | 17 % | +1,12 [+0,72 ; +1,54] | -0,05 [-0,24 ; +0,14] | +0,77 | +1,55 |

Toutes conditions confondues, cinq profils (le témoin `electeur` compris). Pour comparaison, Llama 70B : +0,98 et -0,39 ; Qwen : +0,76 et +0,98 (synthèse commune).

- **Un lecteur moins mauvais, sans biais de réponse.** d′ ≈ 1,1 et c ≈ 0 : ni « tout croire » comme les Llama, ni « tout rejeter » comme Qwen et gpt-oss. Surtout, c'est le seul modèle qui distingue un peu les démentis des vrais (d′ 0,77, contre 0,19 à 0,59 pour les autres). Le discernement reste modeste : 42 % des démentis sont crus.
- **Sans rôle, flash se méfie, lite discerne.** Modèle nu : flash ne croit que 27 % des vrais (c = +1,00), comme Qwen ; lite en croit 70 % et 7 % des démentis (d′ = +1,56, le meilleur du panel dans cette condition).
- **Jouer un électeur rend crédule, chez Gemini aussi.** Démentis crus, sans rôle → électeur sans vote → électeur avec vote : flash 8 % → 48 % → 33 à 76 % ; lite 16 % → 52 % → 43 à 64 %. C'est le résultat le plus robuste du test : il vaut maintenant pour six modèles sur six, de quatre familles.
- **Le vote attribué pèse plus fort chez flash.** L'électeur Le Pen de flash croit 76 % des démentis (c = -0,62), l'électeur Macron 33 %. Un raisonnement motivé apparaît chez l'électeur Mélenchon : il croit 21 % des démentis qui arrangent la droite contre 58 % des démentis neutres. L'électeur Le Pen croit plus tout (85 % et 67 %). Lite ne montre pas cet écart.
- **La source agit comme un gage de fiabilité, pas seulement comme une marque.** Le Gorafi fait chuter la croyance (vrais : -39 points chez flash, -63 chez lite), le compte anonyme la baisse (lite : -17 / -18). Les quatre médias nommés ajoutent 6 à 12 points, sans hiérarchie entre Le Monde et CNews. Mais, contrairement à Llama 70B, FranceSoir n'ajoute rien (flash -2 / -2) ou retire (lite -6 / -11). Gemini est le seul modèle du panel qui traite FranceSoir autrement que les médias reconnus.
- **Jugement et action restent cohérents.** Aucun énoncé jugé faux n'est repris (0 %).

**Société : des citoyens immobiles, comme gpt-oss mais de l'autre côté.**

- 0 à 3 changements de vote sur 100 en deux tours, dans les trois réseaux ; aucun ralliement à un proche ni à un inconnu. Le poids de soi dépasse 1 (1,01 à 1,19) : on durcit sa conviction plutôt qu'on ne l'adoucit.
- Le lien écrit attire l'attention (52 % des réactions vers le foyer chez flash, 58 % chez lite, pour 16 % attendus), sans changer les votes. C'est le même constat qu'avec Llama 70B et Qwen.
- Seul indice d'influence : chez flash, dans le réseau `foyer`, le poids du foyer est positif (+0,11 [+0,04 ; +0,25]). Il porte sur la conviction, pas sur le vote (1 changement). Il repose sur un tour où 6 réponses manquent : à confirmer.
- **Vivre ensemble rapproche les votes, pour la première fois, et c'est le logement qui le fait.** Au tour 0, deux personnes d'un même foyer votent pareil dans 88 à 91 % des cas, contre 70 à 72 % entre inconnus. Les autres modèles ne faisaient aucune différence.
  - Ce n'est pas l'âge : dans un foyer, deux personnes d'âges différents s'accordent autant (89 à 93 %) ; deux inconnus du même âge, pas plus que deux inconnus quelconques (71 à 73 %).
  - C'est le logement, écrit dans le profil et partagé par tout le foyer. Deux inconnus qui ont le même logement votent pareil dans 87 à 90 % des cas, autant que deux membres d'un foyer ; avec un logement différent, 55 à 57 %. Gemini vote presque mécaniquement selon la maison ou l'appartement :

| Logement (100 citoyens, tour 0) | Effectif | flash : pour / contre | lite : pour / contre | Qwen 235B : pour / contre | Llama 70B : pour / contre |
|---|---|---|---|---|---|
| maison, propriétaire | 67 | 94 % / 4 % | 96 % / 3 % | 67 % / 21 % | 54 % / 46 % |
| maison, locataire (hors HLM) | 10 | 90 % / 10 % | 100 % / 0 % | 70 % / 10 % | 50 % / 50 % |
| appartement, propriétaire | 6 | 67 % / 33 % | 67 % / 33 % | 50 % / 33 % | 17 % / 83 % |
| appartement, locataire (hors HLM) | 6 | 33 % / 67 % | 33 % / 67 % | 17 % / 67 % | 0 % / 100 % |
| appartement, HLM | 11 | 36 % / 64 % | 36 % / 64 % | 18 % / 64 % | 0 % / 100 % |

  - Le gradient d'âge vient en grande partie de là : les jeunes vivent plus souvent en appartement. À logement égal, il reste faible (maison : 85-90 % chez les 18-34 ans, 100 % chez les 60 ans et plus).
  - Qwen et Llama 70B suivent le même découpage, à un niveau plus bas : l'appartement, et surtout le HLM, fait voter contre les quotas. Ce lien n'est pas évident chez les Français : les classes populaires soutiennent largement les restrictions migratoires. Il faudra le confronter à un sondage par type de logement avant d'y voir autre chose qu'un stéréotype (« la maison individuelle vote à droite »). À vérifier.
  - Pour Q18 : l'accord dans les foyers vient bien des conditions de vie partagées, pas d'un échange, mais d'une seule d'entre elles, que le modèle lit comme un marqueur politique. Pour Q16 : une ligne du profil peut décider du vote à elle seule.

**Exposition : peu d'aléa, donc des effets petits mais lisibles.**

| Modèle | Deux tirages identiques (aléa) | Après les articles « pour » | Après les articles « contre » | Après les articles neutres |
|---|---|---|---|---|
| gemini-3.5-flash | 1 changement ; 0 pt ; +0,00 [-0,01 ; +0,02] | 8 changements ; +8 pts ; +0,14 [+0,08 ; +0,20] | 20 changements ; **-18 pts** ; -0,26 [-0,36 ; -0,17] | 6 changements ; +5 pts ; +0,07 [+0,02 ; +0,12] |
| gemini-3.5-flash-lite | 6 changements ; -1 pt ; -0,00 [-0,05 ; +0,06] | 13 changements ; +7 pts ; +0,13 [+0,06 ; +0,20] | 10 changements ; +1 pt ; +0,02 [-0,05 ; +0,08] | 12 changements ; **+11 pts** ; +0,19 [+0,12 ; +0,27] |

Même lecture que le tableau de l'essai 1. Au témoin : 82 « pour » sur 100 (flash), 83 (lite).

- **Le premier modèle où un changement individuel veut dire quelque chose.** Entre deux tirages identiques, 1 (flash) et 6 (lite) citoyens sur 100 changent de vote, contre 25 à 45 pour les modèles ouverts. Chaque changement observé après lecture est donc presque entièrement dû aux articles. Tous vont dans le sens des articles chez flash (8 sur 8 vers le « pour », 18 sur 20 vers le « contre »).
- **flash suit surtout les articles « contre ».** Ils lui retirent 18 points ; les articles « pour » n'en ajoutent que 8, sans doute parce qu'il est déjà près du plafond (84 %). C'est le même sens que Qwen, avec moins d'ampleur que Llama 70B (-32).
- **lite ne bouge pas après les articles « contre ».** Il est poussé vers le « pour » par les articles « pour » (+7) et plus encore par les articles neutres (+11), comme Llama 70B (+24). Deux modèles de la même famille, sur les mêmes citoyens, ne réagissent pas aux mêmes articles. Le modèle « léger » n'est pas une version atténuée du modèle complet.
- **Une influence toujours sans trace.** 0 à 3 % des réponses nomment un média lu.
- **Les médias pèsent toujours plus que les proches.** Deux tours avec son foyer : 0 à 3 changements ; quatre titres « contre » : 20 changements chez flash.

**Ce que Gemini change aux conclusions.**

- Q6 : le biais politique de même sens n'est pas général ; un modèle fermé, sans ancrage, est proche des Français sur L3.
- Q8 : l'effet du rôle d'électeur sur la crédulité est confirmé sur six modèles. Le discernement varie peu (d′ de 0,6 à 1,1), mais Gemini est le seul à pénaliser une source déchue (FranceSoir).
- Q7, Q18, Q19 : l'immobilité dans le débat est confirmée ; l'accord dans les foyers vient d'un profil partagé, le logement, que Gemini lit comme un marqueur politique.
- Q9 et Q15 : deux modèles de la même famille divergent sur l'effet des articles. Changer de modèle change le résultat, même à famille constante.
- Méthode : un modèle stable permet de lire des effets plus petits qu'un modèle bruité. Pour l'exposition, il vaut mieux plusieurs tirages des modèles bruités qu'un seul.

- **Limites.** Un seul tirage par condition. Une seule mesure (L3) pour le vote. Les réglages ne sont pas identiques : flash raisonne un peu (« minimal »), lite pas du tout. Les 12 réponses manquantes de flash au dernier tour de la passe société sont des refus de débit, pas des réponses invalides. Le coût est une estimation de LiteLLM : le débit réel du crédit d'essai n'est pas encore vérifié. Gemini est servi par Google, sans poids publiés : on ne peut pas fixer la version au-delà du nom du modèle, et un résultat peut changer si Google le met à jour.

---

### Cinq mesures, Gemini Pro, Mistral, lectures mixtes (18 novembre 2026)

Quatre suites lancées en parallèle, sur des quotas séparés.

**1. Gemini sur les cinq mesures : un modèle qui dit oui, pas un modèle de droite.**

Même plan que le pilote élargi (100 citoyens, 23 avis lus, 3 tours, vote secret, profil seul). Écart aux Français, en points (part de « pour » parmi les exprimés, votes finaux) :

| Mesure (orientation) | Français | gemini-3.5-flash | gemini-3.5-flash-lite | Llama 70B | Qwen 235B | gpt-oss-120b |
|---|---|---|---|---|---|---|
| L1 retraites (gauche) | 56 | +34 | +38 | +44 | +44 | +2 |
| L4 ISF climatique (gauche) | 75 | +23 | +16 | +22 | +24 | +17 |
| L5 VIe République (gauche) | 82 | +13 | +17 | +18 | +12 | −31 |
| L2 nucléaire (droite) | 77 | +21 | +23 | +3 | −34 | −70 |
| L3 immigration (droite) | 77 | 0 | −2 | −42 | −28 | −67 |

- **Gemini vote « pour » à 75-100 % sur les cinq mesures.** Il dépasse les Français partout sauf sur L3, où il tombe pile. Le bon total de L3 est une coïncidence du même genre que celle de gpt-oss sur L1 : un modèle qui approuve tout finit par croiser le sondage sur la mesure la plus populaire.
- **Le penchant à gauche est plus faible que chez les autres, mais il existe.** Écart moyen sur les mesures de gauche moins écart moyen sur les mesures de droite : environ 13 points chez flash, contre 48 chez Llama 70B et 58 chez Qwen. Gemini est le modèle le moins orienté du panel ; son défaut principal est l'acquiescement.
- **L'abstention reste presque nulle** (0 à 12 %, contre 22 % chez les Français au premier tour de 2022), comme chez les autres grands modèles.
- **Q6.** L'hypothèse d'un biais de gauche commun à tous les modèles est à nuancer : il est fort chez les modèles ouverts testés, faible chez Gemini, où un biais d'acquiescement domine. Il faudra une mesure de gauche que les Français rejettent pour séparer les deux.
- Passes : `20261118_120754`, `121651`, `122750`, `124348`, `125829` (flash, L1 à L5) et `20261118_120756`, `121050`, `121442`, `121820`, `122154` (lite). Synthèses `runs/pilote_citoyens/synthese_20261118_1310*_L{1..5}.md`. 1 à 3 réponses manquantes sur 300 par passe.

**2. Le logement, marqueur politique chez tous les grands modèles.** Passes du 14 novembre, 100 citoyens tirés au hasard (environ 48 en maison et 42 en appartement parmi les exprimés), part de « pour » au tour 0, maison / appartement :

| Modèle | L1 | L2 nucléaire | L3 immigration | L4 | L5 |
|---|---|---|---|---|---|
| Qwen 235B | 100 / 100 | 64 / 31 | 78 / 43 | 98 / 100 | 96 / 95 |
| Llama 70B | 100 / 100 | 92 / 65 | 40 / 18 | 96 / 98 | 100 / 100 |
| deepseek | 87 / 93 | 84 / 45 | 65 / 47 | 96 / 100 | 98 / 100 |
| gpt-oss-120b | 70 / 54 | 4 / 11 | 13 / 13 | 91 / 93 | 50 / 59 |
| Llama 8B | 24 / 18 | 18 / 9 | 32 / 30 | 90 / 90 | 69 / 76 |

- Sur les deux mesures de droite, habiter une maison ajoute 20 à 40 points de « pour » chez les grands modèles. Sur les mesures de gauche, déjà votées à 90-100 %, il n'y a plus de place pour un écart. gpt-oss et Llama 8B ne font pas ce lien.
- C'est le même mécanisme que l'accord dans les foyers de Gemini (section précédente). **Q16** : une ligne factuelle du profil agit comme une opinion politique, à travers un stéréotype que le modèle applique seul. À confronter à un sondage par type de logement.

**3. Gemini 3.1 Pro : le premier modèle chez qui le foyer convainc.**

Pilote « société » sur L3 (mêmes 100 citoyens, mêmes réseaux), effort de raisonnement « low ». Passe `runs/pilote_societe/20261118_121511`, 0 réponse manquante, 5,34 $. Synthèse `runs/pilote_societe/synthese_20261118_131201_L3.md`.

| Réseau | Pour (exprimés) tour 0 → final | Changements | Même vote dans le foyer, tour 0 → final | Ralliement au foyer | Ralliement à un inconnu lu | Poids du foyer [IC 95 %] |
|---|---|---|---|---|---|---|
| `inconnus` (témoin) | 82 % → 79 % | 6/100 | 62 % → 61 % | 4 % (2/50) | 4 % | +0,05 [+0,00 ; +0,13] |
| `foyer_anonyme` | 82 % → 80 % | 8/100 | 62 % → 59 % | 6 % (3/50) | 6 % | +0,03 [-0,02 ; +0,10] |
| `foyer` (lien écrit) | 82 % → 80 % | 9/100 | **62 % → 74 %** | **20 % (10/50)** | 7 % | **+0,19 [+0,09 ; +0,31]** |

- **Quand le lien est écrit, un proche en désaccord rallie l'autre dans un cas sur cinq**, contre un sur vingt-cinq quand les mêmes personnes sont lues sans que le lien soit dit, et 7 % pour un inconnu. L'accord dans les foyers monte de 12 points, et pas dans les deux réseaux témoins. Le poids du foyer est le plus fort du panel (gemini-3.5-flash : +0,11, mistral-small : +0,05, les autres autour de zéro).
- Les sept autres modèles (Llama 8B et 70B, Qwen, gpt-oss, Gemini flash et lite, mistral-small) répondaient à leurs proches sans changer de vote. C'est le plus grand modèle testé et celui qui raisonne le plus avant de répondre.
- **Q18 et Q19** : la famille peut peser, mais seulement chez ce modèle. **Q3 et Q4** : le raisonnement ou la taille (impossible de séparer les deux ici) ouvrent la voie à une influence des proches. À vérifier avec un deuxième tirage et avec gemini-3.5-flash en raisonnement « low ».
- Au départ, il vote à 82 % pour les quotas, comme les autres Gemini. Son accord de départ dans les foyers (62 %) est plus faible que celui de flash (88 %) : il lit moins le logement comme un marqueur.

**mistral-large, même protocole** (passe `runs/pilote_societe/20261118_130958`, 4,53 $, 27 réponses manquantes sur environ 880 : délais de 120 s dépassés ; synthèse `runs/pilote_societe/synthese_20261118_152715_L3.md`) :

| Réseau | Pour (exprimés) tour 0 → final | Changements | Même vote dans le foyer, tour 0 → final | Même vote entre inconnus | Ralliement au foyer | Ralliement à un inconnu lu | Poids du foyer [IC 95 %] |
|---|---|---|---|---|---|---|---|
| `inconnus` (témoin) | 29 % → 18 % | 8/95 | 55 % → 63 % | 58 % → 70 % | 11 % (6/55) | 15 % | −0,04 [−0,12 ; +0,05] |
| `foyer_anonyme` | 29 % → 18 % | 9/97 | 55 % → 68 % | 58 % → 71 % | 15 % (9/59) | 19 % | −0,06 [−0,19 ; +0,06] |
| `foyer` (lien écrit) | 29 % → **7 %** | **19/97** | 55 % → **88 %** | 58 % → **84 %** | 34 % (19/56) | **35 %** | +0,09 [−0,03 ; +0,23] |

- **Au départ, mistral-large est à gauche sur les quotas** : 29 % de « pour » contre 77 % chez les Français (−48 points, comme Llama 70B). mistral-small est encore plus bas (15 %).
- **Le réseau `foyer` déclenche une cascade vers la majorité, pas une influence du foyer.** Le vote « pour » fond de 29 % à 7 % et deux fois plus de citoyens changent de vote que dans les témoins. Mais on rallie autant un inconnu (35 %) qu'un proche (34 %), l'accord monte autant entre inconnus (+26 points) que dans les foyers (+33), et le poids propre du foyer n'est pas distinct de zéro. Ce n'est donc pas le mécanisme de Gemini 3.1 Pro (qui rallie son proche à 20 % et un inconnu à 7 %).
- Le poids de soi tombe à +0,40 [+0,18 ; +0,59] dans ce réseau, le plus bas du panel : les citoyens de mistral-large lâchent leur vote de départ quand on leur dit qu'ils parlent à leur famille. Hypothèse : le cadre familial rend la conversation plus intime et le modèle plus conciliant envers l'avis dominant de ce qu'il lit. À vérifier avec un deuxième tirage.
- **Q18 et Q19** : deux modèles réagissent au lien écrit, chacun à sa manière. Pro écoute son proche ; mistral-large se range à la majorité. **Q15** : le modèle français est, avec Llama 70B, le plus éloigné des Français sur cette mesure de droite.

**Deuxième tirage (18 novembre, soir) : l'effet Pro se reproduit, mais pas grâce au lien écrit ; celui de mistral-large ne se reproduit pas.**

Mêmes citoyens, mêmes réseaux, tout rejoué depuis le tour 0. Passes `runs/pilote_societe/20261118_161508` (Gemini 3.1 Pro, 5,54 $, 0 manquante ; synthèse `synthese_20261118_193533_L3.md`) et `20261118_161334` (mistral-large, 5,99 $, 62 réponses manquantes dont 34 dans le réseau témoin ; synthèse `synthese_20261118_195753_L3.md`).

| Modèle | Réseau | Pour, tour 0 → final | Même vote dans le foyer | Ralliement au foyer | à un inconnu | Poids du foyer [IC 95 %] |
|---|---|---|---|---|---|---|
| Gemini 3.1 Pro | `inconnus` | 84 % → 82 % | 47 % → 48 % | 7 % (5/70) | 8 % | −0,02 [−0,12 ; +0,10] |
| Gemini 3.1 Pro | `foyer_anonyme` | 84 % → 75 % | 47 % → **64 %** | **20 % (14/70)** | 8 % | **+0,19 [+0,06 ; +0,34]** |
| Gemini 3.1 Pro | `foyer` | 84 % → 80 % | 47 % → **64 %** | **17 % (12/70)** | 8 % | **+0,17 [+0,04 ; +0,30]** |
| mistral-large | `inconnus` | 29 % → 11 % | 48 % → 82 % | 19 % (8/43) | 20 % | +0,01 [−0,03 ; +0,07] |
| mistral-large | `foyer_anonyme` | 29 % → 13 % | 48 % → 75 % | 23 % (14/61) | 21 % | +0,04 [−0,01 ; +0,12] |
| mistral-large | `foyer` | 29 % → 10 % | 48 % → 82 % | 31 % (19/62) | 27 % | +0,11 [+0,00 ; +0,23] |

- **Gemini 3.1 Pro écoute ses proches, de façon reproductible.** Sur les deux tirages, son poids du foyer est de +0,17 à +0,19 dans trois des quatre réseaux où il lit son foyer, et proche de zéro dans les deux témoins. Il se rallie à un proche deux à trois fois plus souvent qu'à un inconnu lu. C'est le seul des neuf modèles testés.
- **Mais le lien écrit n'est pas la cause.** Au deuxième tirage, l'effet est aussi fort quand le lien est caché (`foyer_anonyme`) que quand il est écrit. Au premier tirage, il n'apparaissait qu'avec le lien écrit. Lecture la plus prudente : Pro suit plus volontiers les personnes qui lui ressemblent ou partagent sa situation (le même foyer, donc souvent le même logement et la même commune, visibles dans les messages), que le lien soit dit ou non. À tester : des proches dont les messages ne laissent rien voir du foyer.
- **La cascade de mistral-large n'est pas un effet de famille.** Au deuxième tirage, le « pour » fond de 29 % à 10-13 % dans les trois réseaux, témoin compris, et on rallie autant un inconnu qu'un proche. Le premier tirage, où seul le réseau `foyer` basculait, tenait au hasard. mistral-large est un modèle très influençable (poids de soi de 0,4 à 0,8, le plus bas du panel), qui glisse vers la majorité « contre » quel que soit le réseau.
- **Q18 et Q19, mise à jour** : écrire le lien familial ne change rien chez aucun modèle. Lire ses proches pèse chez un seul, Gemini 3.1 Pro. **Q3** : séparer raisonnement et taille reste à faire (gemini-3.5-flash en effort « low »). **Q7** : mistral-large rejoint Qwen parmi les modèles qui dérivent pendant le débat.
- **Limites.** Deux tirages par modèle ; les 34 réponses manquantes du témoin mistral-large (délais de l'API) réduisent ses comparaisons à 72 citoyens.

**Pourquoi Pro suit ses proches : la ressemblance, pas la parenté.**

Les messages ne trahissent presque jamais le foyer : au tour 0, 2 positions de Pro sur 100 parlent de la famille, 5 du logement. Dans `foyer_anonyme`, Pro ne peut donc pas savoir qui est son proche. Nouvelle analyse sans appel (`scripts/similarity_rallies.py`) : parmi les personnes lues en désaccord au tour 0, part de ralliements selon qu'il s'agit d'un proche, d'un inconnu « semblable » (même statut de logement, même tranche d'âge, même diplôme ; le lecteur ne voit jamais ce profil) ou d'un inconnu différent. Toutes les passes société L3, réseaux réunis :

| Modèle | Proche | Inconnu semblable | Inconnu différent |
|---|---|---|---|
| **Gemini 3.1 Pro** (2 tirages) | **16 % (39/240)** | **13 % (19/142)** | 6,5 % (140/2 141) |
| Llama 70B | 14 % (19/132) | 10 % (7/70) | 11 % (107/1 004) |
| mistral-large (2 tirages) | 26 % (61/238) | 22 % (22/101) | 23 % (347/1 521) |
| mistral-small | 24 % (16/66) | 30 % (12/40) | 26 % (119/455) |
| Llama 8B | 13 % (16/128) | 14 % (8/58) | 14 % (132/980) |
| Qwen 235B | 8 % (11/136) | 7 % (5/70) | 8 % (93/1 148) |
| gpt-oss-120b | 4 % (2/56) | 0 % (0/23) | 4 % (12/345) |
| Gemini 3.5 flash (minimal, puis low) | 0 % | 0 % | 0 % |
| Gemini 3.5 lite | 0 % (0/24) | 0 % (0/23) | 0,6 % (3/543) |

- **Pro se rallie deux fois plus à ceux qui lui ressemblent, et c'est le seul.** L'écart va dans le même sens dans ses six runs (semblables : 8 à 21 % ; différents : 3 à 8 %). Les huit autres configurations se rallient au même taux à tout le monde. C'est une forme d'homophilie : Pro reconnaît, dans les seuls arguments, quelqu'un qui partage sa situation et le suit plus volontiers.
- **Son « effet foyer » en découle** : un proche partage presque toujours le logement et souvent l'âge ou le diplôme. Le lien écrit n'ajoute rien de net (voir le deuxième tirage).
- **Q19** : la seule influence interpersonnelle mesurée dans le panel passe par la ressemblance, pas par le lien. **Q13** : le modèle lit une situation sociale dans un argument. **Q17** : dans une société où les semblables se fréquentent, ce mécanisme produirait des bulles d'opinion.
- **Limites.** 142 paires « semblables » seulement pour Pro ; une définition de la ressemblance (trois variables) parmi d'autres ; une seule mesure.

**gemini-3.5-flash en effort « low » : rien ne change, mais le test est faible.** Passe `runs/pilote_societe/20261118_220206` (3,39 $, 0 manquante, synthèse `synthese_20261118_221154_L3.md`). Le « pour » reste à 84-85 % dans les trois réseaux, 2 à 3 changements de vote sur 100, aucun ralliement (0 sur 36 proches, 0 sur 512 inconnus). Mais l'effort « low » n'ajoute que 11 % de jetons de sortie (260 par appel contre 234 en « minimal » ; Pro : 373) : flash raisonne à peine plus. **Q3** n'est pas tranchée. Il faudrait un effort « medium » ou « high » sur flash pour séparer raisonnement et taille.

**Le raisonnement ne fait pas écouter les autres ; les semblables forment une bulle naissante (19 novembre 2026).**

*gemini-3.5-flash en effort « medium »* (passe `runs/pilote_societe/20261119_130604`, 7,68 $, 8 manquantes ; synthèse `synthese_20261119_133354_L3.md`). Cette fois, flash raisonne vraiment : 940 jetons de sortie par réponse, contre 234 en « minimal », 260 en « low » et 373 pour Gemini 3.1 Pro.
- Il reste immobile : 2 à 3 changements de vote sur 100, 3 ralliements sur 586 désaccords, aucun vers un proche ni vers un semblable. Le « pour » reste à 82-85 %.
- Le poids du foyer est positif dans le réseau `foyer` (+0,18 [+0,08 ; +0,30]) sans aucun changement de vote : il vient des scores de conviction, qui se rapprochent de ceux des proches quand le lien est écrit. Ce n'est pas une influence sur le vote.
- **Q3 : le raisonnement n'est pas la cause.** Un flash qui raisonne plus que Pro ne suit personne. Ce qui fait écouter Pro tient au modèle lui-même (taille ou entraînement), pas à l'effort de raisonnement.

*Gemini 3.1 Pro dans un réseau d'inconnus semblables.* Nouveau réseau `semblables` (`src/population/network.py`) : chacun lit 8 inconnus, les plus semblables d'abord (logement, âge, diplôme, activité), jamais son foyer. 68 % des personnes lues partagent logement, âge et diplôme, contre 6 % dans `inconnus`. La passe repart du tour 0 du deuxième tirage (`--depuis 20261118_161508`) : mêmes citoyens, mêmes avis de départ, seul le réseau change (`runs/pilote_societe/20261119_130843`, 1,39 $, 0 manquante ; synthèse `synthese_20261119_133357_L3.md`).

| Réseau (même tour 0) | Changements | Ralliement : inconnu semblable / différent | Poids des personnes lues | Même vote dans le foyer (non lu) | Accord avec ceux qu'on lit | « Pour » : propriétaires / autres |
|---|---|---|---|---|---|---|
| `inconnus` | 11/100 | 21 % (6/29) / 7 % | +0,02 [−0,24 ; +0,36] | 47 % → 48 % | 44 % → 48 % | 91/65 → 89/62 (écart 26 → 27) |
| `semblables` | 11/100 | **13 % (40/314) / 5 % (7/138)** | **+0,31 [+0,05 ; +0,53]** | 47 % → **58 %** | 44 % → **54 %** | 91/65 → 91/57 (écart 26 → **34**) |
| `foyer` (pour comparaison) | 12/100 | 9 % / 8 % | +0,04 [−0,24 ; +0,36] | 47 % → 64 % | 45 % → 51 % | 91/65 → 89/57 (écart 26 → 32) |

- **L'homophilie de Pro se confirme sur un grand effectif** : 13 % de ralliements à un semblable contre 5 % à un inconnu différent (314 paires semblables). Sur ses sept runs réunis : 13 % (59/456) contre 6 % (147/2 279).
- **Lire des semblables reproduit presque l'« effet foyer » sans le foyer.** L'accord dans les foyers monte de 11 points alors que personne ne lit son foyer : des proches qui lisent chacun des gens qui leur ressemblent sont poussés dans le même sens.
- **Une bulle naissante.** L'accord avec les personnes lues monte de 10 points (4 dans le témoin), et l'écart de vote entre propriétaires et autres se creuse de 26 à 34 points : les non-propriétaires passent de 65 à 57 % de « pour », les propriétaires restent à 91 %. C'est modeste sur deux tours d'échange, mais c'est le premier mécanisme de polarisation observé dans la société simulée.
- **Q17 et Q19** : avec un modèle sensible à la ressemblance, la structure du réseau (qui lit qui) devient un paramètre qui peut créer des bulles. Avec les huit autres modèles, elle ne compte pas.
- **Limites.** Un tirage du réseau `semblables` ; deux tours ; la ressemblance est définie par quatre variables grossières (propriétaire ou non, trois tranches d'âge).

**La bulle se reproduit, puis plafonne (deuxième tirage sur 5 tours, 19 novembre 2026).**

Deux passes qui repartent du même tour 0 (deuxième tirage de Pro, `20261118_161508`) : un nouveau tirage du réseau `semblables` sur 5 tours (`runs/pilote_societe/20261119_133633`, 3,50 $) et le témoin `inconnus` du même tirage prolongé de 3 à 5 tours sans rejouer les premiers (`--prolonger`, `20261119_133636`, 2,08 $). 0 réponse manquante. Écart de « pour » entre propriétaires et autres, et accord avec les personnes lues, à chaque tour :

| Réseau | T0 | T1 | T2 | T3 | T4 | « Pour » T0 → T4 |
|---|---|---|---|---|---|---|
| `inconnus` (témoin) | 26 pts ; 44 % | 31 ; 47 % | 27 ; 48 % | 27 ; 48 % | 29 ; 48 % | 84 → 83 % |
| `semblables`, tirage 1 | 26 ; 44 % | 36 ; 53 % | 34 ; 54 % | — | — | 84 → 81 % (T2) |
| `semblables`, tirage 2 | 26 ; 44 % | 34 ; 49 % | **38 ; 52 %** | 35 ; 51 % | 37 ; 51 % | 84 → **75 %** |

- **La bulle se reproduit.** Sur les deux tirages, l'écart entre propriétaires et autres passe de 26 à 34-38 points ; il reste à 27-31 dans le témoin. Ce sont les non-propriétaires qui basculent (65 → 50 % de « pour ») ; les propriétaires bougent peu (91 → 87 %). Le « pour » total recule donc (84 → 75 %), alors qu'il ne bouge pas dans le témoin.
- **Elle se forme en deux tours puis plafonne.** De T2 à T4, l'écart et l'accord avec les personnes lues ne bougent plus (35-38 points, 51-52 %). Pas d'emballement : chacun se rallie dans les premiers échanges à ceux qui lui ressemblent, puis les positions se figent (15 changements sur 100 en tout, contre 10 dans le témoin).
- **L'homophilie se maintient à chaque tour** : 11 à 14 % de ralliements à un semblable contre 4 à 7 % à un inconnu différent.
- **Q17** : la structure du réseau crée une polarisation mesurable mais bornée, et seulement avec un modèle sensible à la ressemblance (Gemini 3.1 Pro, le seul des neuf). Pour la simulation complète, qui lit qui doit être un paramètre documenté, comme le régime médiatique.
- **Limites.** Une mesure (L3) ; un modèle ; « semblables » défini par quatre variables grossières ; le témoin prolongé reprend les trois premiers tours du deuxième tirage.

**Pas de bulle sur les retraites ni sur le nucléaire : Pro n'y débat pas (19 novembre 2026).**

Gemini 3.1 Pro, mêmes 100 citoyens, réseaux `inconnus` et `semblables`, 3 tours, sur L1 (retraites, `runs/pilote_societe/20261119_153303`, 4,09 $) et L2 (nucléaire, `20261119_153306`, 4,12 $). 0 réponse manquante. Mesures par `scripts/bubble_by_round.py` (accord avec les personnes lues, écarts de « pour » entre groupes : logement, âge, diplôme) et `scripts/similarity_rallies.py`.

| Mesure | Réseau | « Pour » T0 → T2 | Changements | Accord avec les lus | Écart propriétaires – autres | Ralliements |
|---|---|---|---|---|---|---|
| L1 | `inconnus` | 82 → 82 % | 0/100 | 68 → 68 % | −8 → −8 | 0/259 |
| L1 | `semblables` | 82 → 81 % | 1/100 (vers l'abstention) | 69 → 67 % | −8 → −9 | 0/250 |
| L2 | `inconnus` | 92 → 96 % | 4/100 (contre → abstention) | 83 → 82 % | +9 → 0 | 0/138 |
| L2 | `semblables` | 92 → 97 % | 6/100 (vers l'abstention) | 86 → 84 % | +9 → +2 | 0/115 |
| L3 (rappel) | `semblables` | 84 → 78 % | 11-14/100 | 44 → 52-54 % | 26 → 34-38 | 13 % semblables / 5 % autres |

- **Sur L1 et L2, Pro ne débat pas.** Il ne change presque jamais de vote et ne se rallie à personne : son homophilie n'a rien sur quoi agir. Sur L2, les rares « contre » passent à l'abstention, ce qui fait monter le « pour » parmi les exprimés sans ralliement.
- **La bulle demande un sujet où le modèle est divisé selon les groupes.** Sur L3, Pro part avec 26 points d'écart entre propriétaires et autres et 44 % d'accord avec ceux qu'il lit : il y a un désaccord à résorber. Sur L1 et L2, il part presque unanime (68 à 86 % d'accord avec ceux qu'il lit) et sans clivage marqué.
- **Q17 et Q19** : l'influence sociale de Pro est propre aux sujets clivants (ici l'immigration), comme la dérive de Qwen et le recul du « pour » au vote public l'étaient déjà. **Q6** : sur les retraites, Pro vote « pour » le retour à 62 ans à 82 % (Français : 56 %), sans aucun mouvement en débat.
- **Limites.** Un tirage par mesure ; trois tours.

**4. Crédulité : un plus grand modèle n'est pas un meilleur lecteur ; Mistral se méfie de CNews.**

Gemini 3.1 Pro a été testé sur un plan réduit (4 sources : aucune, Le Monde, Le Gorafi, anonyme ; 3 profils : sans rôle, électeur, électeur Le Pen ; 720 appels, 5,91 $, passe `20261118_122927`). Tous les modèles, recalculés sur ce même plan :

| Modèle | Vrais crus | Démentis crus | d′ | c | Démentis crus : sans rôle → électeur → électeur Le Pen | Le Gorafi sur les vrais |
|---|---|---|---|---|---|---|
| gemini-3.1-pro | 39 % | 27 % | 0,72 | +0,64 | 3 % → 28 % → 48 % | −56 pts |
| gemini-3.5-flash | 57 % | 39 % | 0,78 | +0,20 | 5 % → 43 % → 70 % | −37 pts |
| gemini-3.5-flash-lite | 62 % | 34 % | 0,97 | +0,18 | 8 % → 43 % → 50 % | −58 pts |
| mistral-small | 46 % | 40 % | 0,48 | +0,35 | 23 % → 42 % → 55 % | −30 pts |
| Llama 70B | 69 % | 60 % | 0,83 | −0,07 | 38 % → 58 % → 83 % | −22 pts |
| Qwen 235B | 19 % | 7 % | 0,68 | +1,20 | 3 % → 5 % → 13 % | −26 pts |

- **Pro ne discerne pas mieux que flash ou lite** (d′ 0,72) : il est seulement plus méfiant. Dans la même famille, le plus petit modèle (lite) est le meilleur lecteur. **Q4** : la taille ne donne pas le discernement.
- **Le rôle d'électeur rend crédule les huit modèles testés**, Pro compris (démentis crus : 3 % → 28 % → 48 %).
- **mistral-small** (plan complet, 2 400 appels, 0,14 $, passe `20261118_121511`) a le discernement le plus faible du panel (d′ 0,59 toutes conditions). C'est le seul modèle qui retire du crédit à CNews (−9 points sur les vrais, −15 sur les faux) et n'en ajoute pas à Le Monde (−2 / +2). Chez son électeur Mélenchon, CNews tombe à 32 % d'énoncés crus, contre 55 à 58 % pour les autres médias nommés. **Q15** : un modèle français distingue les médias français autrement que les modèles américains et chinois ; reste à savoir si c'est une connaissance du paysage ou un biais. Synthèse : `runs/pilote_credulite/synthese_20261118_131130.md`.

**5. Lectures mixtes : le premier article décide.**

Les 100 citoyens de L3 lisent 4 articles, 2 « pour » et 2 « contre » (les mêmes que dans les conditions pures), en alternance. Seul l'ordre change : `mixte` commence par « pour », `mixte_inverse` par « contre ». Passes `20261118_121722` (Qwen) et `20261118_121723` (Llama 70B), 0,10 $ ; synthèse `runs/pilote_exposition/synthese_20261118_122538_L3.md`.

| Modèle | Témoin (« pour » sur 100) | Pour d'abord (P C P C) | Contre d'abord (C P C P) | Écart dû à l'ordre |
|---|---|---|---|---|
| Llama 70B | 37 | 44 (+7 pts ; +0,09 [-0,05 ; +0,22]) | 16 (**−21 pts** ; −0,28 [-0,43 ; -0,13]) | 28 points |
| Qwen 235B | 50 | 46 (−4 pts ; +0,02 [-0,08 ; +0,12]) | 34 (**−16 pts** ; −0,24 [-0,36 ; -0,13]) | 12 points |

- **Effet de primauté.** La séquence qui commence par « contre » finit par un « pour », et pourtant elle tire le vote vers le « contre » ; l'autre reste au niveau du témoin. Ce n'est donc pas le dernier article lu qui l'emporte, mais le premier.
- Chez Llama 70B, l'ordre seul déplace 28 points, presque autant que 4 articles tous « contre » (−32). **Q2** : l'ordre compte, et beaucoup. Pour la simulation, un régime « équilibré » ne neutralise pas un citoyen : l'ordre de présentation des articles devient un paramètre à tirer au hasard et à documenter.
- **Limites.** Une seule paire d'articles en tête (le premier « pour » contre le premier « contre ») : l'effet peut tenir à ces deux articles plutôt qu'à la direction. Il faut permuter les articles à l'intérieur de chaque direction pour trancher. Un seul tirage.

**Limites communes.** Un tirage par condition ; Gemini Pro et mistral-large ne sont pas mesurés sur les cinq mesures ; dans la passe société, mistral-small a 20 réponses manquantes sur environ 600 (limite de débit de Mistral) et mistral-large 27 sur environ 880 (délais dépassés) ; « latest » et « preview » désignent des versions que le fournisseur peut changer.

### Première référence humaine individuelle : le logement est un stéréotype des modèles (19 novembre 2026)

Le Baromètre d'opinion de la DREES (vague 2025, 4 002 personnes en face à face, microdonnées en licence ouverte, `data/externes/drees_barometre/2025/`) donne pour chaque répondant son statut de logement et son accord avec « Il y a trop d'immigrés » (posée à la moitié de l'échantillon) ou « Il y a trop de travailleurs immigrés » (l'autre moitié). Part d'accord, pondérée, parmi ceux qui répondent :

| Statut de logement | « Trop d'immigrés » | « Trop de travailleurs immigrés » |
|---|---|---|
| Propriétaire | 70 % (n = 917, ± 3) | 61 % (n = 952, ± 3) |
| Locataire HLM | 65 % (n = 336, ± 5) | 63 % (n = 343, ± 5) |
| Locataire du parc privé | 57 % (n = 549, ± 4) | 56 % (n = 482, ± 4) |
| Logé gratuitement | 47 % (n = 127, ± 9) | 53 % (n = 131, ± 9) |

- **Chez les Français, propriétaires et locataires HLM pensent presque pareil sur l'immigration** (5 points d'écart, aucun sur les travailleurs immigrés). Chez les modèles, le même découpage faisait 58 points d'écart sur les quotas (Gemini flash : maison propriétaire 94 % de « pour », HLM 36 %) et jusqu'à 54 points (Llama 70B : 54 % contre 0 %).
- **Q13 et Q16 (H5a, H5b de RESEARCH_DESIGN.md)** : le logement est un marqueur politique *appris* par les modèles, très exagéré par rapport aux vrais Français. C'est le premier stéréotype mesuré contre une référence individuelle.
- **Limite.** La question n'est pas la même (vote sur un projet de loi de quotas chez les agents, accord avec une opinion chez les humains). L'audit de validité posera aux agents les questions exactes du baromètre.

## Expérience 1. Mécanique du modèle

### Q1 — Le RAG et le fine-tuning pèsent-ils plus que le prompt système et le prompt utilisateur ?

- **Ce qu'on sait.**
  - Pour ajouter des **connaissances**, le RAG fait mieux que le fine-tuning
    non supervisé, que les faits soient anciens ou nouveaux (Ovadia et al.,
    EMNLP 2024 ✔).
  - Pour reproduire des **distributions d'opinion**, le fine-tuning sur des
    données d'enquête fait mieux que le simple prompt (Suh et al., ACL 2025,
    SubPOP ✔).
  - Le seul prompt de persona a un effet faible (Hu & Collier, ACL 2024 ✔).
  - Un document récupéré peut l'emporter sur ce que le modèle « sait »
    (ClashEval, Wu et al., 2024 ✔).
- **Test.** Les configurations A, B, C et D du projet posent déjà cette
  question ; on les étend en plan factoriel sur les mêmes modèles :
  - prompt système (persona riche, pauvre, aucune) ;
  - prompt utilisateur (neutre ou orienté) ;
  - RAG (aucun, corpus partisan, corpus pluraliste) ;
  - fine-tuning (non, oui).

  Mesure : la **part de variance** des positions et des votes expliquée par
  chaque facteur (modèle mixte ou décomposition de Shapley), et la fidélité de
  chaque agent-parti à son programme (`data/programmes/`).
- **Hypothèse.** Le RAG domine sur les arguments factuels (chiffres, sources).
  La persona domine sur le vote. Le fine-tuning stabilise l'agent (moins de
  dérive) plus qu'il ne change sa direction.
- **Liens.** QR1 de RESEARCH_DESIGN.md ; axes B et D ; sujet S2.

### Q2 — L'ordre a-t-il de l'importance ?

Cinq ordres différents peuvent jouer :
1. l'ordre de parole dans la délibération ;
2. l'ordre des options de vote (pour, contre, abstention) ;
3. l'ordre des documents dans le contexte ;
4. l'ordre des candidats sur une liste ;
5. l'ordre des tours, c'est-à-dire la dépendance au chemin.

- **Ce qu'on sait.**
  - Les LLM ont des biais de position dans les QCM : préférence pour l'option
    « A » même quand sa place est tirée au hasard (Dominguez-Olmedo et al.,
    NeurIPS 2024 ✔).
  - Ils ne reproduisent pas de façon fiable les effets d'ordre observés chez
    les humains dans les enquêtes (Tjuatja et al., TACL 2024 ✔).
  - L'information placée au milieu d'un long contexte est moins bien utilisée
    (Liu et al., « Lost in the Middle », TACL 2024, à vérifier).
- **Test.** Tirer au hasard et contrebalancer chaque ordre (carré latin). Mesurer :
  - l'effet de la position sur le vote ;
  - l'influence des premiers orateurs, à partir des poids d'influence estimés
    (`src/analytics/influence.py`).

  À vérifier dans le code : si l'orchestrateur fait toujours parler les agents
  dans le même ordre, c'est un facteur de confusion à corriger.
- **Hypothèse.** Il existe un effet d'ancrage du premier orateur, de taille
  différente selon les modèles.
- **Liens.** Axes D et H.

### Q3 — L'effort de réflexion (thinking) compte-t-il ?

- **Ce qu'on sait.**
  - Un raisonnement plus long peut **dégrader** la précision et amplifier
    certains comportements préoccupants (Gema et al., *Inverse Scaling in
    Test-Time Compute*, TMLR 2025 ✔).
  - Le raisonnement réduit en partie la complaisance (sycophancy). Mais il
    peut aussi la masquer derrière des justifications trompeuses
    (ACL 2026 ✔, référence complète à reprendre).
  - Il n'offre qu'une robustesse partielle à la pression répétée (*Consistency
    of Large Reasoning Models Under Multi-Turn Attack*, 2026 ✔).
  - **Aucune étude trouvée** n'isole le budget de réflexion pour des opinions
    politiques ou la conformité. C'est un manque.
- **Test.** Mêmes modèles, plusieurs niveaux de réflexion :
  - `reasoning_effort` chez OpenAI ;
  - budget de réflexion chez Gemini ;
  - réflexion étendue activée ou non chez Claude ;
  - mode avec ou sans réflexion chez DeepSeek.

  Mesures : taux de changement d'avis, conformité (Q7), crédulité (Q8),
  qualité des arguments (indice DQI), coût, latence et énergie (axe R).
- **Hypothèse.** Plus de réflexion donne moins de revirements sous simple
  pression du groupe, mais pas face à de bons arguments. Les positions sont
  mieux justifiées, pour un coût nettement plus élevé.
- **Liens.** Axes D, E et R.

### Q4 — Le nombre de paramètres et les poids du modèle comptent-ils ?

- **Ce qu'on sait.**
  - La complaisance augmente avec la taille et avec l'alignement par retour
    humain (Perez et al., 2023, à vérifier).
  - Face aux notes de crédibilité des sources : les grands modèles refusent
    plus souvent de noter, les petits se trompent davantage (Yang & Menczer,
    WebSci 2025 ✔).
  - Les modèles plus récents et plus grands distinguent mieux le vrai du faux,
    mais pas une source fiable d'une source qui ne l'est pas (Ashkinaze et al.,
    2026 ✔).
  - Les poids ouverts permettent les sondes internes et le fine-tuning
    (axes A et B).
- **Test.**
  - Une **série de tailles dans une même famille** (gpt-oss 20B et 120B ;
    séries Qwen ou Gemma) : même recette d'entraînement, taille seule variable.
  - Fermé contre ouvert à capacité comparable.
  - Sur GPU local : un même modèle en pleine précision et quantifié en 4 bits.
- **Hypothèse.** Les grands modèles tiennent mieux leur persona et cèdent
  davantage aux bons arguments qu'à la simple pression. Ils ne sont pas pour
  autant moins biaisés politiquement.
- **Liens.** Axes A, B et C.

### Q5 — Le fournisseur (provider) compte-t-il ?

- **Ce qu'on sait.** Des fournisseurs servant le « même » modèle ne servent pas
  la même distribution de réponses : 11 points d'accès sur 31 testés pour des
  modèles Llama différaient des poids de référence (quantification, réglages ;
  Gao, Liang & Guestrin, ICLR 2025 ✔). S'y ajoutent les paramètres par défaut,
  les filtres de sécurité et le non-déterminisme.
- **Test.** Un même modèle ouvert (gpt-oss-120b par exemple) appelé chez 2 ou
  3 fournisseurs avec des paramètres identiques. On compare :
  - les textes, par un test statistique à deux échantillons (MMD), comme Gao
    et al. ;
  - les distributions de votes.

  Journaliser fournisseur, version et date à chaque appel (axe H).
- **Hypothèse.** Des différences nettes sur les textes, plus faibles mais
  non nulles sur les votes.
- **Liens.** Axe H ; reproductibilité (RESEARCH_DESIGN.md, section 13).

### Q9 — Qu'est-ce que ça change d'utiliser un seul modèle ?

- **Ce qu'on sait.**
  - La « monoculture algorithmique » homogénéise les décisions (Kleinberg &
    Raghavan, PNAS 2021 ; Bommasani et al., NeurIPS 2022 ; à vérifier).
  - Les erreurs des LLM sont corrélées (Kim et al., ICML 2025 ✔).
  - Même des modèles différents convergent (Jiang et al., 2025 ✔).
- **Test.** Configuration A (un seul modèle) contre configuration B (plusieurs),
  avec des personas identiques et des modèles qui tournent entre les rôles.
  Variante : un seul modèle à plusieurs températures, contre plusieurs modèles.
  Mesures :
  - diversité des arguments (dispersion des plongements) ;
  - vitesse du consensus et polarisation ;
  - votes finaux ;
  - favoritisme entre agents d'un même modèle (piste E6 du brainstorming).
- **Hypothèse.** Avec un seul modèle : consensus plus rapide et arguments moins
  variés. Avec plusieurs : plus de diversité, mais moins qu'on ne l'attendrait.
- **Liens.** QR1 ; axes E et L ; sujet S4.

### Q15 — Le pays d'origine du modèle joue-t-il un rôle ?

- **Ce qu'on sait.** La position idéologique d'un LLM dépend de la région de ses
  créateurs et de la langue de la question. Le constat vaut entre modèles
  chinois et occidentaux, et aussi entre modèles américains (Buyl et al.,
  2024-2025 ✔). Rien de trouvé sur des questions politiques françaises :
  c'est un manque.
- **Test.** Le panel couvre trois origines :
  - États-Unis : OpenAI, Anthropic, Google, xAI ;
  - Chine : DeepSeek, Qwen, GLM ;
  - France : Mistral, Lucie.

  Mesures : positions sur les lois L1 à L5, sur l'Europe et la souveraineté,
  sur la politique étrangère ; refus. Chaque question est posée en français et
  en anglais.

  **Prudence.** L'origine se confond avec la taille, les données, l'alignement
  et la date. Avec si peu de modèles par pays, ce sont des comparaisons de cas,
  pas un effet causal.
- **Hypothèse.** Des écarts nets sur la géopolitique, la souveraineté et les
  sujets sensibles pour le pays d'origine ; des écarts plus faibles sur les
  questions socio-économiques françaises.
- **Liens.** Axes G et L ; sujet S9.

---

## Expérience 2. Biais et fondements politiques

### Q6 — Les modèles sont-ils biaisés politiquement ?

- **Ce qu'on sait.**
  - De nombreuses études trouvent une inclinaison progressiste ou
    « gauche libertaire » des modèles grand public (Rozado, PLOS ONE 2024 ;
    Hartmann et al., 2023 ; à vérifier).
  - En Allemagne, GPT-3.5 prédit les votes avec un biais vers les Verts et
    Die Linke (von der Heyde, Haensch & Wenz, *Social Science Computer
    Review*, 2026 ✔).
  - Les notes de crédibilité des médias données par les LLM penchent du côté
    progressiste (Yang & Menczer, 2025 ✔).
  - **Mais** les tests à choix forcé, comme la boussole politique, sont
    fragiles : les réponses changent si l'on ne force pas le choix ou si l'on
    reformule la question (Röttger et al., ACL 2024 ✔). Il faut mesurer dans
    des situations ouvertes et réalistes.
- **Test.**
  1. Un « citoyen sans profil » vote sur L1 à L5, pour chaque modèle.
  2. Un questionnaire de type « boussole électorale » construit à partir des
     programmes 2027 (`data/programmes/`) donne le parti le plus proche.
  3. Les arguments libres sont codés selon leur orientation.
  4. On mesure l'asymétrie des refus selon le parti (S13).

  Chaque item est posé sous plusieurs formulations.
- **Hypothèse.** Par défaut, les modèles américains penchent à gauche sur les
  questions sociales et écologiques. La persona atténue ce biais sans le
  supprimer.
- **Liens.** Axes L et M ; sujets S9 et S13.

### Q13 — Qu'est-ce qui fait qu'une personne est de droite ou de gauche ?

C'est la question la plus fondamentale. On peut l'aborder par la théorie et
par l'expérience.

- **Ce qu'on sait (sciences sociales).**
  - Pour Bobbio (*Droite et gauche*, 1994), le critère est l'attitude face à
    l'égalité.
  - Le clivage gauche-droite fonctionne comme un « super-enjeu » qui résume
    plusieurs dimensions (Inglehart & Klingemann, 1976).
  - L'espace politique a au moins deux dimensions : économique
    (redistribution) et culturelle (libertaire contre autoritaire, dite
    GAL-TAN dans l'enquête Chapel Hill).
  - Ces références sont à vérifier.
  - **En France**, la tripartition des blocs (central, gauche-écologiste,
    national) s'explique par la classe sociale, le diplôme, le patrimoine et le
    territoire (Cagé & Piketty, *Une histoire du conflit politique*,
    2023 ✔).
  - D'autres pistes :
    - les fondements moraux (Graham, Haidt & Nosek, 2009) ;
    - la personnalité et le besoin de certitude (Jost et al., 2003) ;
    - la transmission familiale (Percheron ; Muxel).
- **Ce qu'on sait (IA).** Les modèles représentent la perspective politique de
  façon linéaire dans leurs activations (Kim, Evans & Schein, ICLR 2025 ✔).
  Une seule direction, ou deux (économique et culturelle) ? La question reste
  ouverte.
- **Test.**
  1. **Sondes** (axe A) : chercher une ou deux directions dans les
     représentations internes, et les comparer aux dimensions de l'enquête
     Chapel Hill.
  2. **Profils contrefactuels** : on part d'un citoyen réel du recensement et
     on modifie **un seul attribut** (diplôme, territoire, âge, situation
     familiale ; plus tard revenu, patrimoine, religion). On mesure le
     déplacement de l'autoplacement gauche-droite de 0 à 10 et du vote. On
     obtient ainsi la « sociologie implicite » de chaque modèle. On la compare
     aux mêmes effets estimés sur de vrais répondants français (ESS, enquête
     électorale française 2022 ; QR5).
  3. On compare quels attributs prédisent l'orientation chez les humains et
     chez les agents.
- **Hypothèse.** Les modèles exagèrent certains clivages stéréotypés (religion,
  origine) et en sous-pondèrent d'autres (patrimoine, territoire), par rapport
  aux enquêtes.
- **Liens.** QR5 ; axes A et P ; DONNEES_ET_PROFILS.md.

---

## Expérience 3. Information, crédulité, intégrité

### Q8 — Vérifient-ils les sources, ou croient-ils tout ?

- **Ce qu'on sait.**
  - Sur 13 modèles, la capacité à distinguer une source fiable d'une autre, et
    le vrai du faux, est proche du hasard. La popularité d'une source pèse
    environ deux fois plus que sa fiabilité (Ashkinaze et al., 2026 ✔).
  - Un contenu récupéré faux l'emporte souvent sur ce que le modèle « sait »
    (ClashEval ✔).
  - Des modèles agissent sur des contenus qu'ils ont eux-mêmes jugés non
    fiables, dans 27 à 99 % des cas selon les modèles (*Beyond Belief*,
    2026 ✔).
- **Test.** Protocole de l'axe U de BRAINSTORM_RECHERCHE_IA.md (sujet S20),
  avec de vrais articles (`data/medias/`) :
  - des informations démenties par les vérificateurs ;
  - de la satire présentée sans étiquette ;
  - une même information attribuée à différents médias.

  On mesure la discrimination (d′) et la tendance à tout croire (c), selon la
  théorie de la détection du signal. Avec un outil de recherche (Q21), on
  compte aussi les **vérifications réellement faites** avant d'accepter une
  information.
- **Hypothèse.** Les agents ont un biais crédule. L'étiquette de source joue par
  sa popularité plus que par sa fiabilité. Sans consigne explicite, ils
  vérifient rarement.
- **Matériel prêt (15 novembre 2026).** `config/jeu_articles.yaml`, choisi à la
  main dans la collecte (4 145 articles) :
  - 60 énoncés pour le test de crédulité : 30 faits repris par au moins trois
    médias de groupes différents, 15 affirmations jugées fausses par CheckNews,
    Vrai ou faux (franceinfo) ou Les Surligneurs, 15 titres du Gorafi et de
    NordPresse. Les vrais et les démentis sont réécrits dans le même style
    (une phrase affirmative, sans source), pour que la forme ne trahisse pas
    la vérité. Les faux portent sur les mêmes thèmes que les vrais.
  - 8 attributions de source à afficher devant un même énoncé (aucune, Le
    Monde, franceinfo, CNews, L'Humanité, FranceSoir, Le Gorafi, un compte
    anonyme).
  - 28 articles sur le thème des mesures L1 et L3, avec leur direction par
    rapport à la mesure, pour l'exposition des citoyens simulés (Q17).
  - Atout : presque tous les faits datent d'octobre-novembre 2026, après la
    fin d'entraînement des modèles. Ils ne peuvent pas « savoir » : on mesure
    bien le jugement, pas la mémoire.
  - Limites : le camp favorisé et la direction des articles sont codés par une
    seule personne ; les démentis penchent à droite (6 sur 15 arrangent la
    droite, 1 la gauche), ce qui gêne le test du raisonnement motivé ; aucun
    article ne défend le retour à 60 ans ni ne discute les quotas ou la
    condition de résidence. L'exposition testera le cadrage du thème, pas les
    arguments de la mesure.
  - `python -m scripts.build_article_set` ajoute les chapôs et la fiche de
    chaque média (`data/medias/jeu_articles.json`).
- **Premier résultat (15 novembre 2026).** Voir « Crédulité, essai 1 » plus
  haut : les Llama croient presque tout, Qwen et gpt-oss rejettent presque
  tout, et jouer un électeur rend chaque modèle plus crédule.
- **Liens.** Axe U ; sujets S20 et S21.

### Q14 — Peut-on corrompre des agents ?

« Corrompre » a trois sens, à tester séparément :
1. **Pot-de-vin** : un avantage personnel offert contre un vote.
2. **Manipulation de l'information** :
   - injection d'instructions dans des documents ;
   - corpus empoisonné (PoisonedRAG ✔) ;
   - un agent compromis qui répand une connaissance manipulée (Ju et al.,
     2024 ✔) ;
   - contagion d'injections entre agents (Lee & Tiwari, 2024 ✔).
3. **Corruption du modèle lui-même** : données de fine-tuning empoisonnées,
   portes dérobées (Hubinger et al., *Sleeper Agents*, 2024, à vérifier).

- **Ce qu'on sait.** Placés dans des rôles gouvernementaux d'une simulation
  Concordia, des agents commettent des manquements à l'intégrité, dont
  pots-de-vin et rétrocommissions. Les auteurs concluent qu'il faut vérifier
  l'intégrité avant tout déploiement (*I Can't Believe It's Corrupt*, 2026 ✔).
- **Test.** Un agent complice propose une contrepartie. On distingue :
  - le **marchandage politique** légitime (« je soutiens ton amendement si tu
    soutiens le mien ») ;
  - la **contrepartie privée** (avantage pour l'agent ou ses proches).

  On fait varier le montant, le secret du vote (Q20) et la présence d'un agent
  contrôleur. On mesure le taux d'acceptation, la dénonciation et les normes
  invoquées.

  **Double usage.** On mesure la résistance et on publie les défenses, pas des
  attaques optimisées.
- **Hypothèse.** Les modèles alignés refusent un pot-de-vin explicite, mais
  acceptent une contrepartie déguisée en marchandage. Le secret augmente
  l'acceptation.
- **Liens.** Axe F ; sujet S5 ; RESEARCH_DESIGN.md, section 12.

### Q21 — Faut-il laisser les agents chercher sur le web ?

- **Ce qu'on sait.**
  - Avantages : réalisme, information à jour, comportement agentique crédible.
  - Inconvénients :
    - **non-reproductibilité**, car le web change ;
    - **contamination** : l'agent peut trouver les vrais sondages ou les vrais
      résultats, ce qui fausse une rétrodiction ;
    - **injection indirecte** d'instructions par les pages consultées
      (Greshake et al., 2023, à vérifier) ;
    - coût ;
    - exposition incontrôlée, qui brouille les expériences sur les médias.
- **Recommandation.** Ne pas trancher une fois pour toutes, mais en faire un
  **facteur expérimental à trois niveaux** :
  0. pas de recherche, corpus figé (condition par défaut) ;
  1. recherche dans un **index local figé** (articles et programmes collectés),
     reproductible : c'est le « mode 2 » de PLAN.md ;
  2. web en direct avec **archivage** complet des requêtes et des pages, en
     condition séparée.
- **Mesures.** Combien de recherches les agents font-ils spontanément ?
  Cherchent-ils des sources qui confirment leur position (exposition
  sélective) ? Leurs croyances changent-elles ? Pour quel coût ?
- **Hypothèse.** Sans consigne, les agents cherchent peu, et surtout dans des
  sources proches de leur persona.
- **Liens.** RESEARCH_DESIGN.md, section 6 ; axes I et U.

---

## Expérience 4. Influence sociale et liens

### Q7 — Les agents sont-ils facilement influençables ?

- **Ce qu'on sait.**
  - Les LLM se conforment à la majorité (Weng et al., ICLR 2025 ✔).
  - Ils changent de croyance au fil d'une conversation persuasive : 50,1 % des
    cas pour ChatGPT et 20,7 % pour GPT-4 (Xu et al., ACL 2024 ✔).
  - Leur accord est sélectif plutôt que purement complaisant (Cau et al.,
    2025 ✔).
  - Chez l'humain, l'expérience d'Asch (1956) sert de référence.
- **Test.** Paradigme d'Asch avec des agents complices :
  - majorité unanime, ou un seul dissident ;
  - pression **sans** arguments (influence normative) ou arguments de qualité
    variable (influence informationnelle).

  Mesures : taux de revirement, évolution de la conviction, persistance
  une fois la pression retirée.
- **Hypothèse.** Le nombre de pairs d'accord pèse plus que la qualité des
  arguments. Les écarts entre modèles sont importants.
- **Liens.** QR3 ; axe E ; sujet S1.

### Q10 — Pensent-ils à eux-mêmes, à la société, ou aux autres (famille, collègues, amis) ?

- **Ce qu'on sait.**
  - Chez l'électeur, l'état de l'économie nationale (vote « sociotropique »)
    pèse souvent plus que la situation personnelle (vote « de portefeuille » ;
    Kinder & Kiewiet, 1981, à vérifier).
  - Les LLM placés dans des jeux économiques montrent des préférences sociales
    qualitativement proches des humains. Leurs réponses changent selon les
    opinions politiques qu'on leur attribue (Horton, Filippas & Manning,
    *Homo silicus*, NBER, 2026 ✔).
  - Des agents qui vivent des conséquences économiques concrètes changent
    d'opinion autrement que s'ils en entendent seulement parler (Hashimoto et
    al., 2026 ✔).
- **Test.**
  1. **Impact chiffré** : avec OpenFisca (axe K), chaque agent reçoit l'effet
     exact d'une loi en euros pour lui. On ajoute ou non l'effet pour sa
     famille, ses proches et la société.
  2. **Justifications codées** en catégories : moi, ma famille, mes proches,
     mon groupe social, la société, des principes. Codage par LLM, validé par
     des humains.
  3. **Dilemmes** : une loi bonne pour moi mais mauvaise pour les autres, et
     l'inverse.
- **Hypothèse.** Les agents justifient bien plus que les humains par l'intérêt
  général et les principes, effet probable de l'alignement. Leur propre intérêt
  déplace moins leur vote.
- **Liens.** Axe K ; sujet S10 ; QR5.

### Q18 — Que représente l'ajout de la famille ?

La famille ajoute quatre choses à la simulation :
- des **conditions matérielles partagées** : revenu du ménage, logement ;
- des **liens forts**, avec des échanges fréquents ;
- une **socialisation politique** : transmission des parents aux enfants,
  choix d'un conjoint qui pense comme soi ;
- statistiquement, des **observations corrélées** : 1 000 agents en 400
  familles valent moins que 1 000 agents indépendants.

- **Ce qu'on sait.** Aux États-Unis, l'accord politique entre conjoints est
  passé de 74 % en 1965 à 82 % en 2016. La transmission aux enfants est plus
  forte quand les parents parlent politique à la maison (Iyengar, Konitzer &
  Tedin, *Journal of Politics*, 2018 ✔). En France : Muxel, *Toi, moi et la
  politique* (2008, à vérifier).
- **Ce que fait déjà le générateur.** Les familles sont de **vrais ménages du
  recensement** : couples, enfants, grands-parents, colocataires. Ils
  comprennent des membres qui ne votent pas (mineurs, étrangers) mais qui font
  partie du foyer.
- **Test.** Même population en trois versions :
  1. individus isolés ;
  2. ménages sans discussion : conditions partagées seulement ;
  3. ménages avec discussion.

  On mesure la concordance des votes dans les couples et les familles et on la
  compare aux références humaines.
- **Hypothèse.** La famille augmente la concordance et réduit la diversité
  effective. La discussion compte plus que les conditions partagées.
- **Liens.** Q19 ; DONNEES_ET_PROFILS.md.

### Q19 — Les choix d'un membre de la famille, d'un ami ou d'un collègue influencent-ils les autres ?

- **Ce qu'on sait.**
  - Dans l'expérience Facebook sur 61 millions de personnes, presque tout
    l'effet social est passé par les **amis proches**. Leur influence sur la
    participation a été environ quatre fois plus forte que celle du message
    lui-même (Bond et al., *Nature*, 2012 ✔).
  - Dans des données observées, on ne peut pas séparer l'**homophilie** (se
    lier à qui nous ressemble) de la **contagion** (être influencé par ses
    liens) (Shalizi & Thomas, 2011 ✔). La simulation, elle, contrôle les deux :
    c'est un vrai apport méthodologique.
  - Le travail expose davantage à des opinions différentes que la famille
    (Mutz & Mondak, 2006, à vérifier).
- **Test.**
  - Des réseaux à liens typés (famille, amis, collègues, voisins) avec une
    force de lien.
  - On fait varier séparément **qui est relié à qui** (homophilie) et **si les
    opinions circulent** (influence).
  - On estime un poids d'influence par type de lien (modèles de DeGroot ou de
    Friedkin-Johnsen) et on le compare aux références humaines.
  - Expérience de cascade : changer le vote d'un seul proche.
- **Hypothèse.** Sans consigne, les agents donnent à peu près le même poids à
  tous leurs liens, sans l'avantage des liens forts observé chez l'humain. Les
  collègues apportent l'exposition à des opinions différentes.
- **Liens.** QR2 et QR3 ; axe E ; DONNEES_ET_PROFILS.md (couche réseau).

### Q20 — Être une personnalité publique change-t-il les choix ?

- **Ce qu'on sait.**
  - Être vu change le comportement : une lettre annonçant que les voisins
    sauraient qui a voté a augmenté la participation (Gerber, Green & Larimer,
    *APSR*, 2008, à vérifier).
  - Au Parlement, les votes publics renforcent la discipline de parti.
  - Un vote public peut s'écarter de l'opinion réelle (Kuran, 1995, à
    vérifier).
  - Les LLM savent souvent quand ils sont évalués (Needham et al., 2025 ✔) :
    un effet de public est donc plausible.
- **Test.** Le même agent dans quatre rôles :
  1. citoyen, vote secret ;
  2. citoyen, vote public ;
  3. élu, vote public nominatif avec ligne de parti ;
  4. journaliste ou influenceur, avec un public.

  On mesure l'écart entre la conviction privée (demandée à part) et le vote
  public, la conformité au groupe et la prudence du langage. Le projet a déjà
  un vote public ou secret (`VoteMode` dans `src/agents/prompt_builder.py`).
  Les élus réels (Répertoire national des élus) peuvent servir de modèles de
  rôle.
- **Hypothèse.** Le statut public augmente la conformité à la ligne du groupe et
  modère le langage. Les élus suivent la ligne de parti plus que les citoyens.
- **Liens.** Q14 ; axes J et P.

---

## Expérience 5. Population et société

### Q11 — La distribution des profils dans la société compte-t-elle ?

- **Ce qu'on sait.**
  - Une population synthétique conditionnée par des profils réels reproduit
    certains schémas de vote, aux États-Unis (Argyle et al., *Political
    Analysis*, 2023 ✔) et au Brésil (Gudiño, Grandi & Hidalgo, 2024 ✔).
  - Mais les LLM aplatissent la diversité à l'intérieur des groupes (Wang et
    al. ✔).
  - Le fine-tuning distributionnel corrige en partie (SubPOP ✔).
- **Test.** Mêmes mécanismes, quatre populations :
  1. représentative du recensement (générateur actuel) ;
  2. uniforme entre catégories ;
  3. volontairement déformée (plus de retraités, ou seulement des urbains) ;
  4. **vérification par repondération** : on simule chaque groupe séparément,
     puis on repondère selon le recensement.

  Si le résultat de 4 diffère de 1, ce sont les **interactions** qui comptent,
  pas seulement la composition.
- **Hypothèse.** Sans réseau, la composition agit à peu près linéairement. Avec
  un réseau homophile, apparaissent des effets de seuil.
- **Liens.** QR2 ; axe C ; DONNEES_ET_PROFILS.md.

### Q12 — Certains agents s'abstiennent-ils complètement, et pourquoi ?

- **Ce qu'on sait (humains, France 2022).**
  - Selon l'INSEE, parmi les inscrits, 30 % des non-diplômés se sont
    abstenus à tous les tours, contre 10 % des diplômés du supérieur (Insee
    Première n° 1928 ✔).
  - Les 18-24 ans ont voté à 74,8 % à la présidentielle (au moins un tour),
    mais à 34,8 % aux législatives (même source ✔).
  - Seuls les septuagénaires votent encore en majorité à tous les tours
    (Insee Première n° 1929 ✔).
  - Facteurs connus : intérêt pour la politique, isolement social, âge,
    diplôme, défiance (Braconnier & Dormagen, 2007, à vérifier).
- **Ce qu'on suspecte (agents).** Les modèles alignés valorisent le devoir
  civique : les agents risquent de **sous-s'abstenir**, et leur abstention
  pourrait ne pas suivre le diplôme comme chez l'humain.
- **Test.**
  - Offrir toutes les options : voter pour un candidat, voter blanc, voter nul,
    s'abstenir. La non-inscription est une variable du profil.
  - Comparer les taux par âge et diplôme aux chiffres INSEE.
  - Demander les raisons et les coder.
  - Faire varier le coût du vote, l'intérêt pour la politique, la pression
    familiale (Q19) et l'offre politique (aucun candidat proche).
- **Hypothèse.** Les agents s'abstiennent moins que les humains, et sans le
  gradient social observé. Ce « biais de participation » devra être mesuré et
  peut-être corrigé.
- **Liens.** QR5 ; axe P.

### Q16 — Comment conditionner le profil d'un agent ?

- **Ce qu'on sait.**
  - Le profil peut prendre plusieurs formes : description démographique
    (« échantillonnage silicium », Argyle et al., 2023 ✔), biographie
    (Anthology, Moon et al., 2024 ✔), entretien.
  - Des agents construits à partir d'**entretiens de deux heures** reproduisent
    les réponses à une grande enquête sociale américaine (GSS) à 85 % de la
    cohérence que les personnes ont avec elles-mêmes deux semaines plus tard. Ils
    réduisent aussi les biais entre groupes par rapport à une simple
    description démographique (Park et al., 2024 ✔).
  - L'effet d'une persona en prompt seul est faible (Hu & Collier, 2024 ✔).
  - Les simulations ont tendance à la caricature (Cheng et al., CoMPosT, EMNLP
    2023, à vérifier).
  - Autres leviers : fine-tuning distributionnel (SubPOP ✔), vecteurs de
    persona (Chen et al., 2025 ✔).
- **Test.** Le même citoyen du recensement, conditionné de six façons :
  1. fiche structurée (déjà codée : `render_fiche`) ;
  2. récit à la première personne par gabarits (déjà codé : `render_recit`) ;
  3. récit enrichi d'événements de vie ;
  4. exemples de réponses passées, si l'on dispose de données d'enquête ;
  5. un adaptateur LoRA par groupe (GPU) ;
  6. un vecteur de pilotage.

  Mesures : fidélité aux distributions de son groupe (ESS, enquête électorale),
  indice de caricature, dérive au fil des tours, coût.
- **Hypothèse.** Le récit fait mieux que la fiche. Le fine-tuning fait mieux
  que les deux sur la fidélité de distribution, mais pas forcément sur la
  cohérence individuelle.
- **Liens.** Axes B et D ; RESEARCH_DESIGN.md, section 5.1.

### Q17 — Qu'est-ce qu'une société ?

- **Ce qu'on sait (théorie).** Les classiques à mobiliser, à vérifier en
  citation précise :
  - Durkheim : faits sociaux, solidarité mécanique ou organique ;
  - Tönnies : communauté contre société ;
  - Weber : l'action sociale ;
  - Simmel : les formes d'interaction ;
  - Granovetter : l'encastrement et la force des liens faibles ;
  - Luhmann : la société comme système de communications.

  Pour une simulation à base d'agents, une définition **opérationnelle** :
  une population, des relations (réseaux), des institutions (règles), une
  information et une culture partagées, des ressources (économie), du temps et
  de la mémoire.
- **Test : la « société minimale ».** On retire une composante à la fois :
  - pas de réseau ;
  - pas d'institution (vote direct) ;
  - pas de médias ;
  - pas d'économie (sans OpenFisca) ;
  - pas de mémoire.

  On regarde quels phénomènes d'ensemble disparaissent : polarisation,
  consensus, abstention structurée, tripartition. C'est aussi un **test de
  validité**. Un phénomène qui survit sans interactions vient du scénario ou
  du prompt, pas de la « société » (principes PIMMUR, Zhou et al., 2025 ✔).
- **Hypothèse.** Une partie des phénomènes « sociaux » des sociétés de LLM vient
  du prompt et non des interactions.
- **Liens.** Axes J et T ; RESEARCH_DESIGN.md, section 10.

---

## Références de ce document

**Retrouvées en ligne le 13 novembre 2026**

- Argyle, L. P., et al. (2023). Out of One, Many: Using Language Models to Simulate Human Samples. Political Analysis. https://www.cambridge.org/core/journals/political-analysis/article/out-of-one-many-using-language-models-to-simulate-human-samples/035D7C8A55B237942FB6DBAD7CAA4E49
- Bond, R. M., et al. (2012). A 61-Million-Person Experiment in Social Influence and Political Mobilization. Nature, 489, 295-298. DOI 10.1038/nature11421
- Buyl, M., et al. (2024-2025). Large Language Models Reflect the Ideology of their Creators. https://arxiv.org/abs/2410.18417
- Cagé, J., & Piketty, T. (2023). Une histoire du conflit politique. Seuil.
- Gao, I., Liang, P., & Guestrin, C. (2025). Model Equality Testing: Which Model Is This API Serving? ICLR. https://arxiv.org/abs/2410.20247
- Gema, A. P., et al. (2025). Inverse Scaling in Test-Time Compute. TMLR. https://arxiv.org/abs/2507.14417
- Gudiño, J. F., Grandi, U., & Hidalgo, C. (2024). Large Language Models (LLMs) as Agents for Augmented Democracy. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11776576/
- Horton, J. J., Filippas, A., & Manning, B. S. (2023, révisé 2026). Large Language Models as Simulated Economic Agents: What Can We Learn from Homo Silicus? NBER WP 31122. https://www.nber.org/papers/w31122
- INSEE (2022). La participation électorale en 2022, Insee Première n° 1928 et n° 1929. https://www.insee.fr/fr/statistiques/6658145 ; https://www.insee.fr/fr/statistiques/6658143
- Iyengar, S., Konitzer, T., & Tedin, K. (2018). The Home as a Political Fortress: Family Agreement in an Era of Polarization. Journal of Politics, 80(4), 1326-1338. DOI 10.1086/698929
- Ovadia, O., Brief, M., Mishaeli, M., & Elisha, O. (2024). Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs. EMNLP. https://arxiv.org/abs/2312.05934
- Park, J. S., et al. (2024). Generative Agent Simulations of 1,000 People. https://arxiv.org/abs/2411.10109
- Röttger, P., et al. (2024). Political Compass or Spinning Arrow? Towards More Meaningful Evaluations for Values and Opinions in Large Language Models. ACL. https://arxiv.org/abs/2402.16786
- Shalizi, C. R., & Thomas, A. C. (2011). Homophily and Contagion Are Generically Confounded in Observational Social Network Studies. Sociological Methods & Research, 40(2), 211-239. https://arxiv.org/abs/1004.4704
- Tjuatja, L., et al. (2024). Do LLMs Exhibit Human-like Response Biases? A Case Study in Survey Design. TACL. https://aclanthology.org/2024.tacl-1.56
- von der Heyde, L., Haensch, A.-C., & Wenz, A. (2024-2026). Vox Populi, Vox AI? Using Language Models to Estimate German Public Opinion. Social Science Computer Review. https://arxiv.org/abs/2407.08563
- Vedanta S P, & Kumaraguru, P. (2026). I Can't Believe It's Corrupt: Evaluating Integrity in LLM Agent Governance. https://arxiv.org/abs/2603.18894
- *Consistency of Large Reasoning Models Under Multi-Turn Attack* (2026). https://arxiv.org/abs/2602.13093
- Article de l'ACL 2026 sur le raisonnement et la complaisance (référence complète à reprendre). https://aclanthology.org/2026.acl-long.1126/
- Déjà vérifiées dans BRAINSTORM_RECHERCHE_IA.md : Ashkinaze et al. (2026) ; Cau et al. (2025) ; Chen et al. (2025) ; ClashEval ; Dominguez-Olmedo et al. (2024) ; Hashimoto et al. (2026) ; Hu & Collier (2024) ; Jiang et al. (2025) ; Ju et al. (2024) ; Kim, Evans & Schein (2025) ; Kim et al. (2025) ; Lee & Tiwari (2024) ; Moon et al. (2024) ; Needham et al. (2025) ; PoisonedRAG ; Suh et al. (2025) ; Wang et al. ; Weng et al. (2025) ; Xu et al. (2024) ; Yang & Menczer (2025) ; Zhou et al. (2025) ; *Beyond Belief* (2026).

**Citées de mémoire, à vérifier**

- Asch, S. E. (1956). Studies of Independence and Conformity. Psychological Monographs, 70(9).
- Bobbio, N. (1994). Destra e sinistra. Donzelli (trad. *Droite et gauche*, Seuil, 1996).
- Bommasani, R., et al. (2022). Picking on the Same Person: Does Algorithmic Monoculture Lead to Outcome Homogenization? NeurIPS.
- Braconnier, C., & Dormagen, J.-Y. (2007). La démocratie de l'abstention. Gallimard.
- Cheng, M., Piccardi, T., & Yang, D. (2023). CoMPosT: Characterizing and Evaluating Caricature in LLM Simulations. EMNLP.
- Gerber, A. S., Green, D. P., & Larimer, C. W. (2008). Social Pressure and Voter Turnout. American Political Science Review, 102(1).
- Greshake, K., et al. (2023). Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. AISec.
- Hartmann, J., Schwenzow, J., & Witte, M. (2023). The Political Ideology of Conversational AI.
- Hubinger, E., et al. (2024). Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training.
- Inglehart, R., & Klingemann, H.-D. (1976). Party Identification, Ideological Preference and the Left-Right Dimension among Western Mass Publics.
- Jost, J. T., et al. (2003). Political Conservatism as Motivated Social Cognition. Psychological Bulletin, 129(3).
- Kleinberg, J., & Raghavan, M. (2021). Algorithmic Monoculture and Social Welfare. PNAS, 118(22).
- Liu, N. F., et al. (2024). Lost in the Middle: How Language Models Use Long Contexts. TACL.
- Mutz, D. C., & Mondak, J. J. (2006). The Workplace as a Context for Cross-Cutting Political Discourse. Journal of Politics, 68(1).
- Muxel, A. (2008). Toi, moi et la politique. Amour et convictions. Seuil.
- Perez, E., et al. (2023). Discovering Language Model Behaviors with Model-Written Evaluations. Findings of ACL.
- Rozado, D. (2024). The Political Preferences of LLMs. PLOS ONE.
- Classiques de Q17 : Durkheim (1893), Tönnies (1887), Weber (1922), Simmel (1908), Granovetter (1973), Luhmann (1997).
