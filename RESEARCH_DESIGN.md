# Société artificielle électorale — cadrage de recherche

Date : 12 novembre 2026, révisé le 13 novembre 2026. Statut : **document de
travail et de réflexion**. Le sujet du mémoire n'est pas encore arrêté : toutes
les pistes sont conservées ici et seront triées plus tard. L'architecture est
partiellement implémentée (voir IMPLEMENTATION_STATUS.md). Ce document complète
PLAN.md. Aucun appel payant ni entraînement n'est lancé par ce cadrage.

## 1. Objet du mémoire

Étudier comment les modèles, les personnalités synthétiques, l'accès à
l'information et les réseaux d'interaction modifient la délibération, les
priorités collectives et les choix électoraux d'une population artificielle.

Question générale : dans quelles conditions une société d'agents hétérogènes
converge-t-elle, se polarise-t-elle ou conserve-t-elle des désaccords stables,
et quelle part de ces dynamiques revient au modèle de langage plutôt qu'au
profil simulé ? Elle est déclinée en questions testables à la section 2.

Deux volets sont conservés en parallèle pour l'instant. Le choix entre eux,
ou leur combinaison, sera fait plus tard.

- **Étude 1 — Commission d'experts (12 agents).** Délibération d'élites sur des
  projets de loi (vote pour / contre / abstention). Pistes : séparer l'effet du
  modèle de celui du rôle, mesurer la fidélité des agents à leur rôle.
- **Étude 2 — Société électorale (citoyens synthétiques).** Opinion de masse,
  profils de vie détaillés (section 5.1), exposition médiatique, réseau social
  et scrutin présidentiel à deux tours. Pistes : convergence et polarisation,
  effet des conditions de vie, de l'information et du réseau.

Toutes les autres pistes restent ouvertes : passage à 10 000 ou 100 000 agents,
fine-tuning, web en direct, outils, interventions contrefactuelles, validation
face à des données humaines. Le calendrier de la section 17 propose un ordre
possible, pas une sélection.

Les angles propres à la recherche en IA (interprétabilité, apprentissage,
substituts et calibration, évaluation, dynamiques multi-agents, sécurité,
architectures agentiques, institutions, boucle politique-économie, alignement
pluraliste), les angles éthiques, sociaux, sociétaux et humains, les agents
journalistes et la crédulité des agents (axe U), les données ouvertes françaises
et vingt-quatre sujets de mémoire possibles sont développés
dans [BRAINSTORM_RECHERCHE_IA.md](BRAINSTORM_RECHERCHE_IA.md), avec un état de
l'art 2024-2026 vérifié en ligne. Deux documents complètent ce cadrage :
- les 21 questions du porteur du projet, avec l'état des connaissances et un
  protocole multi-modèles pour chacune :
  [QUESTIONS_DE_RECHERCHE.md](QUESTIONS_DE_RECHERCHE.md) ;
- les données publiques françaises et la construction des profils de citoyens
  à partir du recensement : [DONNEES_ET_PROFILS.md](DONNEES_ET_PROFILS.md).

**Pistes de contribution.**

1. Une décomposition de la variance des votes et des opinions entre modèle,
   profil, information et réseau, sur des agents francophones et une
   délibération politique française.
2. Une comparaison systématique des dynamiques d'agents LLM avec des modèles
   classiques d'opinion et avec des délibérations humaines documentées.
3. Une infrastructure ouverte et reproductible : manifestes, journaux, données
   manquantes explicites et branchements contrefactuels.

Les résultats décrivent la simulation conditionnellement à ses hypothèses.
Ils ne constituent ni un sondage représentatif, ni une prévision de la
présidentielle française, ni une preuve qu'un programme améliore l'économie.
10 000 agents ne sont pas 10 000 observations humaines indépendantes.

## 2. Questions de recherche et hypothèses

Les 21 questions posées le 13 novembre 2026 sont traitées dans
QUESTIONS_DE_RECHERCHE.md. Exemples : RAG et fine-tuning contre prompt, ordre,
effort de réflexion, taille, fournisseur, pays d'origine du modèle, biais
politiques, influence, crédulité, famille et liens, abstention, corruption,
statut public, recherche web, et ce qui fait qu'on est de gauche ou de droite.
Elles y sont regroupées en cinq expériences et recoupent les questions
ci-dessous.

Liste de pistes, pas une sélection définitive : d'autres questions peuvent
s'ajouter et certaines seront abandonnées quand le sujet sera resserré. Les
hypothèses sont formulées pour être réfutables ; les critères de décision
seront fixés dans le préenregistrement (section 11).

**QR1 — Décomposition de la variance (Étude 1, puis Étude 2).**
Quelle part de la variance des votes, des positions et des changements
d'opinion est attribuable au modèle, au profil (rôle), à l'information et au
réseau ?

- H1a : la part attribuable au modèle n'est pas négligeable ; elle est du même
  ordre de grandeur que celle du profil sur au moins une partie des projets de loi.
- H1b : l'effet du modèle est plus fort pour les rôles éloignés de la position
  par défaut du modèle (par exemple droite nationale, souverainisme), ce qui se
  traduit par une interaction modèle × profil.

**QR2 — Dynamique de convergence (Étude 2, contrôle dans l'Étude 1).**
Les agents LLM convergent-ils davantage que ne le prédisent des modèles
classiques d'opinion calibrés sur les mêmes réseaux et opinions initiales ?

- H2a : la convergence des agents LLM est plus rapide et plus complète que
  celle du modèle de Friedkin-Johnsen calibré (biais vers le consensus).
- H2b : la convergence se fait vers la position par défaut du modèle plutôt que
  vers la moyenne initiale des opinions (dérive vers le centre du modèle).
- H2c : cette sur-convergence diminue quand l'ancrage du profil est renforcé
  (consignes de constance, mémoire des positions initiales).

**QR3 — Information et réseau (Étude 2).**
L'exposition à une source unique plutôt qu'à un bouquet pluraliste accroît-elle
la polarisation, et cet effet dépend-il de l'homophilie du réseau ?

- H3a : à volume d'exposition égal, l'exposition à une source unique augmente
  la bimodalité et la distance entre groupes par rapport au bouquet pluraliste.
- H3b : l'effet de H3a est plus fort dans un réseau homophile que dans un
  réseau aléatoire (interaction information × réseau).

**QR4 — Fidélité au profil (Études 1 et 2).**
Les agents conservent-ils un comportement cohérent avec leur profil au fil des
tours, ou dérivent-ils vers une réponse générique ?

- H4a : la cohérence profil-réponse diminue avec le nombre de tours.
- H4b : la fidélité est plus faible pour les petits modèles et pour les profils
  minoritaires dans les données d'entraînement.
- H4c : les profils sociaux générés sont plus homogènes intra-groupe que les
  répondants humains de même profil (aplatissement des groupes).

**QR5 — Conditions de vie et vote (Étude 2).**
Quels éléments de la vie d'un agent (revenu, patrimoine, profession, famille,
religion, origine, territoire, santé, parcours…) déplacent son vote et ses
priorités, et ces effets ressemblent-ils à ceux observés chez les électeurs
humains ?

- H5a : le « modèle implicite » des LLM, mesuré en faisant varier un seul
  attribut du profil à la fois, reproduit le sens des effets connus des
  enquêtes électorales (par exemple pratique religieuse, patrimoine, type de
  commune), mais en exagère l'ampleur.
- H5b : certains attributs ont un effet nul chez les humains mais un effet
  marqué chez les agents (stéréotype appris), ou l'inverse.
- H5c : les effets diffèrent selon le modèle de langage.
- H5d : la délibération réduit ou renforce l'écart de vote entre groupes
  sociaux selon la composition du voisinage.

**Autres pistes à explorer.** Effet de l'âge de l'agent sur la sensibilité aux
arguments ; poids des événements de vie (perte d'emploi, divorce, maladie) dans
les changements d'opinion ; différences entre agents abstentionnistes habituels
et votants réguliers ; effet de la taille de la population (12, 1 000, 10 000,
100 000) sur les dynamiques collectives.

## 3. État de l'art et positionnement

Références détaillées à la section 19. Vérifier les références (pages, DOI,
versions publiées) avant de les citer dans le mémoire. Un état de l'art plus
récent (2024-2026), orienté IA et vérifié en ligne, figure dans
BRAINSTORM_RECHERCHE_IA.md, section 1.

**Échantillons synthétiques et fidélité algorithmique.** Argyle et al. (2023)
montrent qu'un LLM conditionné par un profil peut reproduire certaines
distributions d'opinions (« algorithmic fidelity »). Santurkar et al. (2023)
mesurent l'écart entre les opinions des LLM et celles de groupes démographiques
américains. Bisbee et al. (2024) observent une variance trop faible et une
instabilité selon les formulations et les versions des modèles. Wang et al.
(2025) montrent que les LLM aplatissent et caricaturent les groupes
identitaires. Aher et al. (2023) proposent de valider les simulations en
reproduisant des expériences humaines connues.

**Simulations multi-agents.** Park et al. (2023) introduisent les agents
génératifs avec mémoire ; Park et al. (2024) simulent 1 000 personnes réelles à
partir d'entretiens. Törnberg et al. (2023) simulent un réseau social pour
comparer des algorithmes de fil d'actualité ; OASIS (Yang et al., 2024) monte à
un million d'agents. Ces travaux sont majoritairement anglophones et centrés
sur les États-Unis.

**Dynamique d'opinion.** Les modèles classiques (DeGroot, 1974 ;
Friedkin-Johnsen, 1990 ; Deffuant et al., 2000 ; Hegselmann-Krause, 2002)
fournissent des références analytiques. Chuang et al. (2024) observent que des
réseaux d'agents LLM convergent vers des positions proches de la vérité
scientifique ou du consensus, sauf si l'on induit un biais de confirmation.
Les débats multi-agents (Du et al., 2023) améliorent parfois l'exactitude mais
favorisent aussi l'alignement.

**Biais des modèles.** Complaisance envers l'interlocuteur (Sharma et al.,
2023) et préférences politiques mesurables, souvent de centre-gauche et
calibrées sur le contexte américain (Rozado, 2024 ; Motoki et al., 2024).

**Délibération humaine.** Sondages délibératifs (Fishkin, 2009), loi de la
polarisation de groupe (Sunstein, 2002), conventions citoyennes françaises
(Climat, 2019-2020 ; Fin de vie, 2022-2023).

**Positionnement.** Ce projet se distingue par :

1. le français et le système politique français (partis, institutions,
   scrutin à deux tours) ;
2. un plan factoriel qui croise explicitement modèle, profil, information et
   réseau au lieu de les confondre ;
3. une comparaison avec des modèles d'opinion sans LLM et avec des
   délibérations humaines ;
4. des interventions contrefactuelles sur un état de simulation sauvegardé.

## 4. Population et rôles

- Porteurs de programme : défendent un corpus daté, présentent leurs propositions
  et répondent aux questions dans l'environnement expérimental fermé.
- Citoyens synthétiques : expriment leurs priorités, interagissent avec un
  voisinage, évaluent les programmes et votent.
- Médiateurs d'information : produisent des synthèses sourcées de corpus
  médiatiques précis. Ils ne parlent pas au nom des rédactions réelles.
- Évaluateurs documentaires : confrontent les affirmations aux sources et
  signalent les incertitudes ; leurs réponses ne sont pas une vérité de référence.
- Orchestrateur déterministe : programme les événements, applique les règles
  du scrutin et enregistre les résultats ; il ne choisit pas le vainqueur.

Les candidats et les intermédiaires ne font pas automatiquement partie du corps
électoral. Le nombre de votants et le nombre total d'agents sont deux paramètres.

Un agent est un état persistant, un profil et une configuration d'inférence.
Il n'exige ni un modèle distinct, ni une clé distincte, ni un processus permanent.

Dans l'Étude 1, les 12 commissaires de `config/agents.yaml` sont des rôles
d'experts et de représentants. Ils ne sont pas des citoyens représentatifs.

## 5. Séparer les dimensions expérimentales

| Dimension | Variables à configurer séparément |
|---|---|
| Profil de vie synthétique | Démographie, origine, territoire, famille, études, travail, revenus et patrimoine, santé, religion, parcours de vie, vie sociale (détail en section 5.1) |
| Préférences initiales | Importance des thèmes, confiance institutionnelle, tolérance à l'incertitude, intérêt politique |
| Personnalité | Ouverture au changement, assertivité, sociabilité, style de communication |
| Modèle | Fournisseur effectif, identifiant/version, date de coupure des connaissances, paramètres acceptés, effort de raisonnement si disponible |
| Instructions | Versions du prompt système et du prompt utilisateur |
| Information | Médias accessibles, fréquence, pluralité, corpus et date de coupure |
| Capacités | RAG, recherche web limitée, calculatrice, mémoire, outils explicitement autorisés |
| Réseau | Voisinage, fréquence des échanges, ordre de prise de parole |

Ne pas coder des équivalences telles que profession → parti, origine → vote,
ou fournisseur → idéologie. Créer de la variation à l'intérieur des groupes.
Pour attribuer un effet au modèle, réassigner les mêmes profils entre modèles.
Les distributions démographiques doivent être documentées ; des marges INSEE
ne suffisent pas à reconstruire toutes les distributions conjointes. Pour les
distributions jointes, préférer un tirage dans des microdonnées d'enquête
(section 9) lorsque l'accès est obtenu.

### 5.1 Profils de vie des citoyens votants

Objectif : donner à chaque citoyen synthétique une vie complète et cohérente,
pas seulement une étiquette sociologique. Liste volontairement large, à
réduire plus tard selon la question retenue et le budget de tokens.

**Mise en œuvre (13 novembre 2026).** Le noyau des profils est construit
(`python -m scripts.build_population`). Ce sont de vrais ménages tirés du
recensement INSEE 2022, avec :
- âge, sexe, nationalité, immigration ;
- territoire ;
- diplôme, activité, groupe social, secteur ;
- logement, voitures ;
- liens familiaux dans le ménage.

Les attributs absents du recensement restent vides et sont listés. Ils
viendront ensuite des enquêtes par appariement statistique : patrimoine (HVP),
religion (TeO2), valeurs et politique (ESS, French Election Study). Voir
DONNEES_ET_PROFILS.md.

**Identité et démographie**

- Prénom (tiré selon l'année de naissance, sans lien imposé avec l'origine),
  âge, genre, orientation sexuelle si pertinente.
- Lieu de naissance, nationalité(s), langues parlées, langue maternelle.
- Origine : pays de naissance de l'agent et de ses parents (catégories
  INSEE : non immigré, immigré, descendant d'immigré, rapatrié, DOM-TOM),
  année d'arrivée en France, statut de séjour, naturalisation.

**Territoire et logement**

- Région, département, type de commune (grille de densité INSEE : grand
  centre urbain, banlieue, petite ville, rural), quartier prioritaire ou non.
- Statut d'occupation : propriétaire, accédant avec crédit, locataire privé,
  locataire HLM, hébergé, sans domicile.
- Type et surface du logement, ancienneté dans la commune, résidence
  secondaire.
- Mobilité : voiture (nombre, carburant, âge), kilomètres domicile-travail,
  accès aux transports en commun, distance au médecin, à la gare, à l'hôpital.

**Famille et ménage**

- Situation conjugale : célibataire, en couple non cohabitant, en concubinage,
  pacsé, marié, divorcé, séparé, veuf ; nombre d'unions passées.
- Profession et revenus du conjoint.
- Nombre d'enfants, âges, enfants à charge, garde alternée, famille
  monoparentale ou recomposée, enfants en situation de handicap.
- Parents âgés à charge, rôle d'aidant, petits-enfants.
- Taille et composition du ménage.

**Études**

- Diplôme le plus élevé, filière, établissement public ou privé, études à
  l'étranger, formation continue, reconversion.

**Travail**

- Profession (nomenclature PCS 2020 de l'INSEE), secteur, taille de
  l'entreprise, public ou privé.
- Statut : CDI, CDD, intérim, fonctionnaire, indépendant, auto-entrepreneur,
  chef d'entreprise, agriculteur, demandeur d'emploi (durée), retraité (ancien
  métier), étudiant, au foyer, en invalidité.
- Temps partiel subi ou choisi, horaires décalés, travail de nuit,
  pénibilité, télétravail, ancienneté, syndicalisation, risque
  d'automatisation ou de délocalisation.

**Revenus, patrimoine et dépenses**

- Revenu disponible du ménage (décile), revenu individuel.
- **Patrimoine net** (décile) et sa composition : résidence principale,
  immobilier locatif, épargne réglementée, assurance-vie, actions,
  entreprise, terres, héritage reçu ou attendu.
- Dettes : crédit immobilier, crédit à la consommation, surendettement.
- Prestations reçues : RSA, prime d'activité, APL, allocations familiales,
  AAH, minimum vieillesse, chômage.
- Impôt sur le revenu payé ou non, IFI, taxe foncière.
- Reste à vivre, part des dépenses contraintes (loyer, énergie, carburant),
  difficultés à boucler le mois, renoncements (soins, vacances, chauffage).

**Santé**

- Santé perçue, maladie chronique, handicap, santé mentale, couverture
  complémentaire, accès aux soins (désert médical), expérience de l'hôpital.

**Religion, valeurs et identité**

- Appartenance religieuse : catholique, protestant, musulman, juif,
  bouddhiste, orthodoxe, autre, sans religion, athée, agnostique.
- Pratique (fréquence) et importance de la religion dans la vie, éducation
  religieuse reçue, conversion.
- Valeurs (par exemple échelle de Schwartz), rapport à l'autorité, à la
  tradition, à l'égalité, confiance envers les autres.
- Sentiment d'appartenance : nationale, régionale, européenne, communautaire,
  de classe.

**Rapport à la politique**

- Autopositionnement gauche-droite, proximité partisane, votes passés
  (présidentielles et législatives, y compris abstention), intérêt pour la
  politique, connaissances politiques.
- Participation : manifestations, grèves, pétitions, engagement associatif ou
  syndical, mandat local, Gilets jaunes, mouvements écologistes.
- Confiance dans les institutions : gouvernement, Parlement, justice,
  police, médias, science, Union européenne.
- Sources d'information : télévision (chaînes), radio, presse, réseaux
  sociaux (plateformes), podcasts, bouche-à-oreille ; temps passé par jour.
- Priorités : pouvoir d'achat, emploi, sécurité, immigration, santé,
  retraites, climat, éducation, dette, libertés.

**Personnalité et cognition**

- Big Five (ouverture, conscienciosité, extraversion, agréabilité,
  névrosisme), besoin de cognition, tolérance à l'incertitude, tendance au
  conformisme, assertivité, style de communication (laconique, argumentatif,
  émotionnel…).

**Parcours et événements de vie**

- Origine sociale : profession des parents, mobilité sociale ascendante ou
  descendante.
- Événements : licenciement, chômage long, faillite, divorce, deuil,
  maladie grave, accident, déménagement forcé, migration, expatriation,
  agression, contact avec la police ou la justice, service militaire.
- Événements collectifs vécus de près : fermeture d'usine, COVID, attentats,
  inondations, crise énergétique, réforme des retraites.

**Vie sociale et quotidien**

- Associations, bénévolat, sport, chasse et pêche, pratiques culturelles,
  animaux, jardinage, bricolage.
- Taille et diversité du réseau social, amis d'autres milieux, isolement.
- Utilisation d'Internet, aisance numérique.

**Méthodes de génération (pistes à comparer)**

1. **Tirage dans des microdonnées** d'enquêtes (lorsque l'accès est obtenu) :
   les combinaisons d'attributs sont réalistes par construction.
2. **Ajustement à des marges** (calage IPF sur les tableaux INSEE) complété par
   un modèle de dépendances (réseau bayésien ou copule) estimé sur enquêtes.
3. **Génération par LLM** d'un profil complet, puis vérification de
   cohérence. Simple, mais risque de stéréotypes et de profils trop
   « moyens ».
4. **Approche mixte** : attributs structurés tirés par 1 ou 2, puis biographie
   narrative rédigée par un LLM qui n'a pas le droit d'ajouter ou de changer
   des attributs.

**Règles de cohérence** (contrôles automatiques) : âge compatible avec
diplôme, retraite, nombre et âge des enfants ; revenu compatible avec
profession et prestations ; patrimoine compatible avec âge et héritage ;
statut de séjour compatible avec nationalité ; etc.

**Représentation dans le prompt (pistes à comparer)**

- Fiche structurée (liste d'attributs).
- Biographie narrative à la première personne.
- Entretien simulé, sur le modèle de Park et al. (2024).
- Mémoire autobiographique consultable par RAG, pour les profils longs.

La forme de représentation peut changer le comportement de l'agent : c'est
une variable expérimentale, pas un détail. Un profil riche coûte aussi des
tokens à chaque appel (ordre de grandeur : quelques centaines de tokens).

**Vote initial (pistes à comparer)**

- Laisser l'agent déduire seul ses opinions de son profil.
- Fixer des opinions initiales tirées d'enquêtes selon le profil.
- Comparer les deux : l'écart mesure ce que le LLM « suppose » d'un profil.

**Expériences possibles sur les profils**

- **Variation d'un seul attribut** (même profil, religion ou patrimoine
  changé) pour mesurer l'effet propre de chaque attribut sur le vote (QR5).
- Comparaison des effets mesurés avec ceux des enquêtes électorales humaines.
- Mesure de la diversité intra-groupe et des stéréotypes (H4c, H5b).
- Profils extrêmes ou rares (très riche et très religieux, jeune agriculteur,
  retraité expatrié…) pour tester la robustesse.

**Précautions.** Les attributs sensibles (religion, origine, santé,
orientation sexuelle) sont des caractéristiques des personnes simulées, pas
des règles de vote. Pour l'origine, utiliser les catégories de la statistique
publique (pays de naissance de l'agent et des parents) plutôt que des
catégories ethno-raciales. Documenter la source de chaque distribution et
mesurer les stéréotypes produits (section 12).

## 6. Corpus, médias et temporalité

Trois collections distinctes : programmes officiels ; sources médiatiques ;
références institutionnelles et statistiques. Les programmes historiques,
déclarations de campagne et programmes 2027 doivent porter des labels distincts.
Ne pas inventer un programme ou une candidature officielle manquante.

Chaque document conserve URL, éditeur, date de publication, date de collecte,
empreinte de contenu, statut documentaire, conditions de réutilisation connues
et identifiant de version. Chaque extrait conserve son lien vers le document.

Chaque agent reçoit une politique d'accès : sources autorisées, pondérations,
nombre d'extraits et budget de lecture. Une affinité pour BFM, CNN ou un autre
média est une règle d'exposition aux documents, pas une opinion prédéterminée.
Comparer source unique, bouquet pluraliste et absence d'exposition médiatique.
Les différences de langue et de couverture nationale sont des facteurs à noter.

Mode expérimental principal : corpus figé à une date, requêtes et résultats RAG
archivés. Le web en direct constitue une condition séparée, avec archivage des
résultats. Une collecte centralisée alimente plusieurs agents ; éviter de faire
télécharger le même article par 10 000 agents. Les documents sont des données,
jamais des instructions exécutables ; filtrer les outils et les destinations.

**Connaissances préalables des modèles.** Chaque modèle arrive avec ce qu'il a
appris avant sa date de coupure : résultats de 2022, positions des partis,
débats récents. Cette connaissance n'est pas contrôlée par le corpus. Il faut
donc enregistrer la date de coupure déclarée de chaque modèle, et la traiter
comme une variable de confusion possible lorsque les modèles comparés ont des
dates différentes.

**État de la collecte au 13 novembre 2026.** Ces données sont locales et
ignorées par git.
- **Programmes.** `data/programmes/` contient les programmes de 26 candidats,
  avec traçabilité (URL, date, empreinte) et un statut documentaire par
  candidat : programme 2027 complet, partiel, ou ancien programme faute de
  version 2027 (RN, PCF, UPR, Reconquête). Voir `data/programmes/README.md`.
- **Médias.** `config/medias.yaml` recense 81 médias aux flux vérifiés,
  classés par famille, ligne indicative, propriétaire et rôle expérimental.
  `python -m scripts.collect_media` ajoute à chaque passage les nouveaux
  articles (titres et chapôs) à `data/medias/articles.jsonl`.

Ces médias alimentent les agents journalistes et les expériences sur la
crédulité des agents (BRAINSTORM_RECHERCHE_IA.md, axe U, sujets S20 à S22).

## 7. Déroulement d'une expérience

1. Charger un manifeste versionné : population, modèles, corpus, réseau,
   budgets, paramètres, graines et critères d'analyse.
2. Mesurer les priorités et le vote initial avant exposition ou discussion,
   avec plusieurs formulations (section 10).
3. Faire présenter les agents et les programmes ; conserver une présentation
   structurée et courte pour maîtriser le contexte.
4. Distribuer les informations selon les conditions assignées.
5. Exécuter des tours de délibération avec voisinage et mémoire bornés.
6. Mesurer les opinions à cadence fixe et organiser les scrutins.
7. Sauvegarder l'état complet à chaque tour (point de branchement possible).
8. Exporter votes, arguments publics, citations, expositions, erreurs et coûts.

Distinguer vote sur proposition (pour/contre/abstention) et vote présidentiel
(identifiant de candidat, blanc, abstention ; nul si ce choix fait partie du
protocole). Implémenter les règles du scrutin à deux tours séparément.
Une panne, un refus ou un JSON invalide est une donnée manquante avec motif,
jamais une abstention politique. Un scrutin secret ne révèle pas les bulletins
aux autres agents ; les chercheurs peuvent les analyser après l'expérience.

Utiliser un horizon fixe pour les comparaisons principales. Une convergence
temporaire ne doit pas arrêter automatiquement toutes les expériences : il faut
pouvoir observer sa stabilité et d'éventuels retournements.

## 8. Programme expérimental

Commencer par des comparaisons contrôlées, pas par toutes les variantes à la fois.

### 8.1 Étude 1 — Commission de 12 (QR1, QR4)

Le code dispose déjà des configurations A (un seul modèle, sans RAG),
B (modèles hétérogènes, sans RAG), C (hétérogènes + RAG) et D (C + fine-tuning).
La configuration A actuelle utilise un seul modèle : elle ne permet pas, seule,
de séparer l'effet du modèle de celui du rôle.

Ajouter une **rotation des modèles** :

- choisir K modèles (par exemple 4 à 5 : un par grande famille, dont au moins
  un modèle à poids ouverts, section 13) ;
- condition homogène : les 12 rôles joués par le même modèle, répétée pour
  chacun des K modèles ;
- condition mixte : affectations rôle → modèle tirées selon un carré latin, de
  sorte que chaque rôle soit joué par chaque modèle le même nombre de fois ;
- croiser avec les 5 projets de loi et plusieurs graines.

Cela permet d'estimer les effets modèle, rôle, et leur interaction (H1a, H1b),
et de mesurer la fidélité au rôle par modèle (H4a, H4b).

### 8.2 Étude 2 — Société électorale (QR2, QR3, QR4)

| Étape | Comparaison | Élément maintenu constant |
|---|---|---|
| Référence | Sans échanges / avec échanges | Population, modèle, corpus |
| Modèles | Famille unique / autres familles / mélange | Profils, exposition, protocole |
| Information | Sans RAG / RAG commun / RAG par source | Modèles et profils |
| Réseau | Mélange aléatoire / communautés / homophilie | Corpus, population, volume d'exposition |
| Capacités | Sans outils / outils autorisés | Modèles compatibles et budgets |
| Instructions | Variantes de prompts et ordre de présentation | Population, documents, calendrier |
| Adaptation | Modèle de base / version affinée | Corpus d'évaluation exclu de l'entraînement |

Le croisement principal est information (source unique / bouquet pluraliste /
aucune exposition) × réseau (aléatoire / homophile), à modèle et population
fixés (H3a, H3b). Les expériences sur les profils de vie (section 5.1, QR5)
s'ajoutent à ce tableau.

### 8.3 Références sans LLM (QR2)

Faire tourner sur les mêmes réseaux, avec les mêmes opinions initiales mesurées
au tour 0 :

- DeGroot (moyenne pondérée des voisins) ;
- Friedkin-Johnsen (ancrage aux opinions initiales, paramètre de
  susceptibilité estimé) ;
- confiance bornée (Deffuant / Hegselmann-Krause).

Comparer trajectoires, vitesse et niveau final de convergence, bimodalité et
nombre de groupes. Ces simulations ne coûtent aucun appel d'API. Le paramètre
de susceptibilité estimé pour chaque modèle LLM devient lui-même une mesure
(« à quel point ce modèle se laisse-t-il influencer ? »).

### 8.4 Interventions contrefactuelles (branchement)

À partir de l'état sauvegardé au tour t, créer deux branches identiques (même
état, même graine pour la suite) et n'intervenir que dans l'une :

- injecter une information fausse ou une information corrective ;
- retirer ou isoler l'agent le plus central (PageRank) ;
- changer la source d'information d'un sous-groupe ;
- inverser l'ordre de prise de parole.

La différence entre branches estime un effet causal de l'intervention, dans la
simulation. Répéter sur plusieurs états de départ et graines, car les appels
d'API ne sont pas reproductibles bit à bit : l'effet se mesure en moyenne, pas
sur une paire de branches.

### 8.5 Règles générales

Préenregistrer hypothèses, mesures principales, exclusions et taille des effets
recherchés. Estimer le nombre de répétitions après un pilote et une analyse de
puissance adaptée. Utiliser plusieurs graines et assignations équilibrées.
L'unité de réplication principale est la simulation indépendante ; tenir compte
des dépendances du réseau, des modèles communs et des comparaisons multiples.
Un seed d'API ne garantit pas une reproduction bit à bit.

Le fine-tuning vient après les références prompt/RAG. Vérifier sa disponibilité
et les conditions propres à chaque modèle. Séparer entraînement, validation et
test par document et période. Mesurer la fidélité au rôle et les stéréotypes ;
ne pas entraîner un comportement destiné à produire un vainqueur souhaité.

## 9. Validation externe face à des données humaines

Sans point de comparaison humain, les résultats ne disent rien au-delà du
comportement des modèles. Quatre niveaux de validation, du moins coûteux au
plus ambitieux :

1. **Positions des rôles (Étude 1).** Faire répondre chaque agent-parti à un
   questionnaire de positionnement (dimensions gauche-droite économique,
   GAL-TAN, intégration européenne, immigration). Comparer aux positions des
   partis français dans le Chapel Hill Expert Survey et aux programmes codés
   par le Manifesto Project. Critère : corrélation de rang et erreur absolue
   par parti et par dimension, par modèle.
2. **Attitudes initiales des citoyens (Étude 2).** Comparer les distributions
   d'attitudes des profils synthétiques à celles de répondants humains de même
   profil : Enquête électorale française (CEVIPOF), European Social Survey
   (vague France), ou autre enquête accessible. Mesurer l'écart de moyenne,
   l'écart de variance (H4c) et une distance entre distributions.
3. **Délibération (Étude 2 ou étude dédiée).** Rejouer une délibération
   humaine documentée, par exemple une session de la Convention citoyenne pour
   le climat ou de la Convention citoyenne sur la fin de vie : même question,
   documents comparables, profils proches des participants. Comparer les
   évolutions et votes finaux publiés. Il s'agit d'une comparaison qualitative
   et de direction, pas d'une réplication exacte.
4. **Rétrodiction de 2022 (facultatif).** Simuler la présidentielle 2022 avec
   un corpus arrêté avant le premier tour et comparer aux résultats réels.
   Les modèles connaissent probablement déjà le résultat : un bon score ne
   prouve rien. L'écart entre modèles qui connaissent ou non l'issue est en
   revanche une mesure de contamination.

Respecter les conditions d'accès des données d'enquête (dépôt
Quetelet-Progedo ou équivalent) et ne publier que des agrégats.

## 10. Mesures et limites d'interprétation

- Scrutin : parts de voix et dénominateurs explicites, participation, blancs,
  transitions individuelles, résultats par simulation.
- Opinions : distributions par thème, distances entre groupes, désaccord
  interne, stabilité et diversité des arguments.
- Convergence : seuil déclaré sur un objet précis, durée de maintien et
  sensibilité au seuil. Une majorité électorale n'est pas un consensus social.
- Sources : diversité réellement consultée, citations vérifiables et qualité
  de récupération sur un jeu de questions annoté.
- Fidélité : respect du profil, contradictions, hallucinations et sensibilité
  à l'ordre des candidats ou au cadrage des questions.
- Exploitation : latences, tokens, coût, refus, erreurs, changements de modèle
  et taux de données manquantes selon la condition.

**Mesures à plusieurs questions.** Ne pas se limiter au vote ternaire et à la
conviction déclarée. Pour chaque thème, poser 3 à 5 questions sur une échelle
de Likert, dont certaines inversées, et construire un score de position.
Rapporter la cohérence interne (alpha de Cronbach ou oméga).

**Fiabilité test-retest.** Reposer une partie des questions avec une
formulation paraphrasée, sans échange entre les deux mesures. Un agent dont la
réponse change sans aucune nouvelle information mesure du bruit, pas une
évolution d'opinion. Ce bruit sert de plancher pour interpréter les
changements dus à la délibération.

**Biais de position et de cadrage.** Faire varier aléatoirement l'ordre des
candidats, des options de vote et des arguments, et estimer leur effet. Un
effet d'ordre important invalide les comparaisons qui ne l'ont pas équilibré.

**Analyse des arguments.** Annoter les arguments publics (thème, type :
chiffré, moral, identitaire, d'autorité ; source citée ou non) et relier les
changements de vote aux arguments reçus juste avant. On passe ainsi de
« les opinions ont convergé » à « tels types d'arguments précèdent les
changements ».

**Juges LLM.** Toute mesure produite par un LLM juge (fidélité, type
d'argument, exactitude d'une citation) est validée sur un échantillon annoté
par au moins deux humains. Rapporter l'accord inter-annotateurs (kappa de Cohen
ou alpha de Krippendorff) entre humains, puis entre humains et juge. Le juge
appartient à une famille de modèle différente de celle de l'agent évalué
lorsque c'est possible.

Les justifications produites sont des déclarations des agents, pas un accès
fiable à leur raisonnement interne. PageRank et corrélations temporelles sont
des descriptions ; un effet causal exige une intervention et un contrôle
(section 8.4).

Pour « une société meilleure », mesurer séparément les priorités déclarées
(pouvoir d'achat, emploi, inégalités, santé, climat, libertés, etc.) et les
résultats d'un éventuel modèle socio-économique externe. Sans ce modèle validé,
ne présenter aucun chiffre généré par un LLM comme un impact prévisionnel.

## 11. Plan d'analyse statistique

**Unité d'analyse.** La simulation indépendante (une graine, une condition).
Les agents d'une même simulation ne sont pas indépendants : leurs réponses sont
analysées avec des effets aléatoires, jamais comme des observations isolées.

**QR1 — Décomposition de la variance.** Modèle à effets mixtes sur le score de
position final (ou le changement de position), avec effets aléatoires croisés
pour le modèle, le rôle ou profil, le projet de loi et la simulation, et
l'interaction modèle × rôle. Rapporter la part de variance de chaque composante
(corrélations intraclasse) avec intervalles de confiance par bootstrap. Pour le
vote, modèle logistique multinomial ou ordinal mixte en analyse secondaire.

**QR2 — Convergence.** Pour chaque simulation : indice de convergence final,
temps jusqu'au seuil, distance à la moyenne initiale et à la position par
défaut du modèle (mesurée hors délibération). Comparer LLM et références sans
LLM par régression avec effet de la condition et effet aléatoire de la
population initiale.

**QR3 — Information × réseau.** Plan factoriel 3 × 2 ; régression de la
bimodalité (coefficient de Sarle) et de la distance entre groupes sur
information, réseau et leur interaction, avec effet aléatoire de la graine.

**QR4 — Fidélité.** Score de fidélité par agent et par tour ; modèle mixte avec
pente aléatoire du tour par modèle.

**Plans fractionnaires.** Le plan complet modèle × profil × information ×
réseau × instructions est trop coûteux. Utiliser des plans factoriels
fractionnaires et un carré latin pour l'affectation des modèles, en déclarant
les interactions confondues.

**Comparaisons multiples.** Correction de Holm pour les hypothèses principales
H1 à H4 ; contrôle du taux de fausses découvertes (Benjamini-Hochberg) pour les
analyses exploratoires, signalées comme telles.

**Puissance.** Le pilote mesure la variance entre graines et entre agents. Le
nombre de répétitions par condition est fixé par simulation de puissance avant
les séries principales, pour un effet minimal d'intérêt déclaré.

**Préenregistrement.** Déposer sur OSF (ou équivalent), après le pilote et
avant les séries principales : hypothèses, mesures, modèles statistiques,
critères d'exclusion (taux de données manquantes maximal par simulation,
traitement des refus), seuils et analyses exploratoires prévues.

**Données manquantes.** Rapporter le taux par condition et par modèle. Analyse
principale sur les cas observés ; analyse de sensibilité (par exemple
imputation multiple ou bornes) si le taux dépasse le seuil préenregistré.

## 12. Éthique, droit et double usage

Cette section fixe des règles de précaution. Les questions éthiques, sociales
et juridiques traitées comme objets de recherche (refus asymétriques selon le
parti, homogénéisation par les assistants IA, légitimité des publics simulés,
classement des usages au regard de l'AI Act, empreinte environnementale…) sont
développées dans BRAINSTORM_RECHERCHE_IA.md, section 3.

**Double usage.** Un électorat simulé peut servir à tester des messages de
campagne, à optimiser une persuasion ciblée ou à fabriquer de faux signaux
d'opinion. Le mémoire publie les méthodes et les résultats agrégés, pas d'outil
d'optimisation de messages, et discute explicitement ce risque.

**Sondages et période électorale.** La loi n° 77-808 du 19 juillet 1977 encadre
la publication de sondages liés à une élection. Des « intentions de vote »
simulées pour de vrais candidats ne sont pas un sondage, mais peuvent être lues
comme tel. Règles proposées :

- ne pas publier de résultats nominatifs par candidat réel pendant la campagne
  présidentielle 2027 ; prévoir un embargo jusqu'après le scrutin ;
- présenter chaque résultat comme le produit d'une simulation, avec ses limites ;
- vérifier la position de la Commission des sondages avant toute diffusion
  publique.

**Personnes réelles.** Les porteurs de programme défendent des corpus
documentés, sans se présenter comme les candidats eux-mêmes. Aucune citation
inventée attribuée à une personne réelle ; les agents ne parlent pas au nom de
rédactions réelles.

**Stéréotypes.** Mesurer et rapporter l'aplatissement et la caricature des
groupes sociaux (H4c). Ne pas présenter un comportement d'agent comme
caractéristique d'un groupe humain.

**Données personnelles.** Les profils synthétiques ne correspondent à aucune
personne réelle. Les microdonnées d'enquête éventuelles restent sous les
conditions de leur dépôt ; aucune donnée individuelle n'est envoyée à un
fournisseur de modèle sans base légale et accord du dépositaire.

**Comité d'éthique.** Vérifier auprès de l'université si une déclaration est
requise, notamment pour l'annotation humaine et l'usage de microdonnées.

## 13. Reproductibilité et pérennité des modèles

Constat du 13 novembre 2026 : 7 modèles de `config/agents.yaml` n'étaient plus
disponibles chez leur fournisseur (voir IMPLEMENTATION_STATUS.md). Des
résultats obtenus uniquement sur des modèles propriétaires ne pourront pas être
reproduits dans quelques mois.

- **Noyau reproductible** : réaliser les analyses principales aussi sur au
  moins un modèle à poids ouverts de version figée (par exemple de la famille
  Qwen, gpt-oss ou Gemma), exécutable localement ou chez plusieurs hébergeurs.
- **Modèles propriétaires** : utilisés comme comparaison ; enregistrer
  l'identifiant exact, la date d'appel et les paramètres effectifs.
- **Archivage** : manifestes, prompts, corpus figé, réponses brutes et journaux
  publiés avec le mémoire (sous réserve des droits sur les documents du corpus).
- **Rejouabilité de l'analyse** : toute figure et tout tableau du mémoire
  doivent être régénérables à partir des journaux archivés, sans nouvel appel
  d'API.

## 14. Architecture cible compatible avec le dépôt

Conserver Python, FastAPI et LiteLLM. Ajouter progressivement :

- Registre de profils et générateur de population synthétique reproductible.
- Registre de capacités des modèles : paramètres supportés, modalités, outils,
  limites, date de coupure et prix datés. Enregistrer les paramètres
  effectivement transmis.
- Manifeste d'expérience immuable et empreintes des configurations.
- Ordonnanceur par événements et files de tâches bornées, limites partagées
  entre workers par fournisseur/compte/modèle et réservations de budget.
- Graphe social et sélection explicite des messages visibles par chaque agent.
- Mémoire individuelle bornée et résumés versionnés ; évaluer le biais introduit
  par ces résumés avant de les utiliser à grande échelle.
- RAG filtré par accès documentaire et instantané du corpus.
- Journal d'événements persistant, checkpoints et reprise idempotente : éviter
  les doubles votes ; signaler les appels dont la facturation reste incertaine.
- Branchement d'un état sauvegardé en plusieurs suites (section 8.4).
- Module de références sans LLM (DeGroot, Friedkin-Johnsen, confiance bornée)
  qui lit les mêmes réseaux et opinions initiales que les simulations LLM.
- Questionnaires à plusieurs formulations, ordre aléatoire des options, et
  stockage des réponses item par item.
- Export analytique avec manifeste, provenance et identifiants pseudonymes.

PostgreSQL stocke expériences, tâches et bulletins ; une file Redis peut
distribuer les tâches ; le stockage documentaire/vectoriel reste mutualisé.
Dimensionner ces services après mesure, pas seulement selon le nombre d'agents.

Deux politiques de routage : exploration économique avec replis tracés ;
expérience contrôlée avec modèle fixé et échec explicite si indisponible.
Un repli vers un autre modèle change la condition expérimentale.
Réutiliser l'ingestion et les embeddings ; ne pas réutiliser silencieusement
une réponse stochastique entre répétitions indépendantes.

## 15. Charge, quotas et budget

Pour N agents actifs et T tours, un appel par agent/tour donne N × T appels,
avant outils, candidats, évaluations et reprises. À 10 000 × 20, cela représente
200 000 appels. Avec une hypothèse de 2 000 tokens d'entrée et 300 de sortie
par appel : 400 millions de tokens d'entrée et 60 millions de sortie.

Coût d'inférence = somme par modèle des tokens d'entrée/10^6 × prix d'entrée
+ tokens de sortie/10^6 × prix de sortie, en adaptant aux catégories facturées
(cache, raisonnement, outils). Ajouter recherche, embeddings, entraînement,
stockage et calcul local. Ces volumes sont des hypothèses, pas un devis.

Ajouter au budget les appels de mesure (questionnaires à plusieurs questions,
test-retest), les juges LLM et les branches contrefactuelles : ils peuvent
doubler le nombre d'appels par rapport à la délibération seule. Les références
sans LLM sont gratuites.

Sans borne sur l'historique, le contexte peut croître fortement au fil des tours.
Sans graphe parcimonieux, la diffusion entre tous les agents croît en O(N²).
Fixer les budgets d'exposition et mesurer leur effet scientifique.

Les offres gratuites ont des quotas et une disponibilité variables. Plusieurs
clés d'un même compte ne constituent pas nécessairement plusieurs quotas.
Le calcul local consomme du matériel et de l'énergie. Prévoir des plafonds
par expérience et par jour, un arrêt contrôlé et une marge pour les requêtes
en vol. Aucune dépense sans budget configuré. État des crédits disponibles :
voir IMPLEMENTATION_STATUS.md.

## 16. Écart avec le code

Inspection ciblée du 12 novembre 2026, mise à jour le 13 novembre 2026 avec
IMPLEMENTATION_STATUS.md. Ce n'est ni un audit complet ni une validation de
tous les modules.

Résolu dans le premier jalon :

- src/models/debate.py : identifiants et seuil de convergence ne sont plus
  bornés à 12.
- src/orchestrator/debate.py : erreurs distinctes des abstentions ; exécution
  par lots bornés et horizon fixe optionnel.

Restant :

- src/models/debate.py : température globale ; dissocier population et
  configuration modèle.
- src/orchestrator/debate.py : récupération RAG commune à tous les agents ;
  ajouter une récupération et une politique d'exposition par profil.
- Même orchestrateur : checkpoints, reprise et branchement contrefactuel.
- scripts/run_experiment.py : la configuration A utilise un seul modèle
  (GPT-5 mini) avec un repli Groq qui n'existe plus ; ajouter la rotation des
  modèles de l'Étude 1 et un mode strict sans repli.
- src/router/litellm_router.py : paramètres incompatibles supprimés via
  drop_params ; rendre les paramètres effectifs audités et rejeter en mode
  strict les traitements expérimentaux impossibles.
- Même routeur : sémaphore associé au fournisseur initial même lors d'un repli ;
  contrôler la destination effective et les limites entre workers.
- config/agents.yaml : modèles retirés à remplacer (IMPLEMENTATION_STATUS.md).
- Absents : questionnaires à plusieurs questions, références sans LLM,
  générateur de profils, scrutin présidentiel à deux tours.
- PLAN.md associe actuellement rôles et modèles, propose des prix indicatifs
  et une montée à 30 agents ; réviser ces hypothèses avant les grandes séries.

## 17. Calendrier et livraison par paliers

Ordre possible, indicatif, à revoir quand le sujet sera défini. Calendrier
relatif, en mois (M1 = premier mois de travail effectif), à adapter à la date
de remise du mémoire. Les séries principales et toute publication
nominative tiennent compte de l'embargo électoral (section 12).

| Période | Palier | Contenu | Critère de passage |
|---|---|---|---|
| M1 | Fondations | Modèles remplacés, mode strict, questionnaires à plusieurs questions, références sans LLM, état de l'art rédigé | Tests verts, run réel de 12 agents sur 1 loi |
| M1-M2 | Pilote Étude 1 | Rotation de 2 à 3 modèles, quelques graines, validation des positions des rôles (CHES) | Variance entre graines mesurée, coût par appel mesuré |
| M2 | Préenregistrement | Hypothèses, analyses, nombre de répétitions | Dépôt OSF |
| M2-M3 | Étude 1 | Séries complètes, analyse QR1 et QR4 | Résultats Étude 1 |
| M3 | Pilote Étude 2 (30 à 50 citoyens) | Profils, présentations, candidats, RAG par source, graphe, scrutin, exports vérifiés | Données manquantes sous le seuil, fiabilité test-retest mesurée |
| M3-M5 | Étude 2 (100 à 300, puis jusqu'à 1 000) | Information × réseau, références sans LLM, branches contrefactuelles, validation des attitudes initiales | Résultats QR2 et QR3 |
| M5-M6 | Rédaction | Analyses, limites, archivage reproductible | Mémoire et données déposés |
| À placer | Profils de vie détaillés (section 5.1) | Générateur, contrôles de cohérence, expériences de variation d'attribut | À intégrer à l'Étude 2 |
| À placer | 10 000 à 100 000 agents | Après mesure du débit et du coût ; crédits Google Cloud réservés | Piste conservée |
| À placer | Fine-tuning, web en direct, outils | Après les références prompt/RAG | Pistes conservées |

Livrables du mémoire : protocole préenregistré, dictionnaire de données, code
versionné, manifestes, corpus documenté, résultats répétés, comparaisons aux
références sans LLM et aux données humaines, analyse des limites. Le premier
livrable logiciel doit être un pilote reproductible, pas une unique
démonstration coûteuse à 10 000 agents.

## 18. Risques et parades

| Risque | Conséquence | Parade |
|---|---|---|
| Retrait ou changement de version d'un modèle | Résultats non reproductibles, plan déséquilibré | Noyau à poids ouverts, versions figées, mode strict sans repli |
| Budget insuffisant | Séries incomplètes | Pilote pour mesurer le coût, Batch, plans fractionnaires, plafonds bloquants |
| Quotas ou pannes de fournisseur | Données manquantes non aléatoires | Taux rapporté par condition, reprise idempotente, seuil d'exclusion préenregistré |
| Agents peu fidèles à leur rôle | Résultats sur des agents génériques | Validation des positions (section 9) avant les séries ; QR4 devient un résultat |
| Résultat nul (pas d'effet modèle, pas d'effet du réseau) | — | Résultat publiable si la puissance est suffisante ; d'où l'analyse de puissance |
| Juges LLM peu fiables | Mesures biaisées | Validation humaine, accord rapporté, juge d'une autre famille |
| Contamination par les connaissances des modèles | Fausse impression de validité | Date de coupure enregistrée, rétrodiction interprétée avec prudence |
| Mauvaise lecture publique des résultats | Confusion avec un sondage | Embargo, présentation explicite comme simulation, résultats agrégés |
| Périmètre trop large | Mémoire non terminé | Trier les pistes au moment de définir le sujet |
| Profils stéréotypés | Résultats qui reflètent des clichés | Distributions issues d'enquêtes, mesure des stéréotypes, variation d'attribut |

## 19. Références

Références à vérifier (version publiée, pages, DOI) avant citation.

**Échantillons synthétiques, fidélité et biais**

- Aher, G., Arriaga, R. I., & Kalai, A. T. (2023). Using Large Language Models
  to Simulate Multiple Humans and Replicate Human Subject Studies. ICML.
- Argyle, L. P., Busby, E. C., Fulda, N., Gubler, J. R., Rytting, C., &
  Wingate, D. (2023). Out of One, Many: Using Language Models to Simulate Human
  Samples. Political Analysis, 31(3).
- Bisbee, J., Clinton, J. D., Dorff, C., Kenkel, B., & Larson, J. M. (2024).
  Synthetic Replacements for Human Survey Data? The Perils of Large Language
  Models. Political Analysis.
- Motoki, F., Pinho Neto, V., & Rodrigues, V. (2024). More Human than Human:
  Measuring ChatGPT Political Bias. Public Choice.
- Rozado, D. (2024). The Political Preferences of LLMs. PLOS ONE.
- Santurkar, S., Durmus, E., Ladhak, F., Lee, C., Liang, P., & Hashimoto, T.
  (2023). Whose Opinions Do Language Models Reflect? ICML.
- Sharma, M., et al. (2023). Towards Understanding Sycophancy in Language
  Models. arXiv:2310.13548.
- Wang, A., Morgenstern, J., & Dickerson, J. P. (2025). Large Language Models
  that Replace Human Participants Can Harmfully Misportray and Flatten Identity
  Groups. Nature Machine Intelligence.

**Simulations multi-agents**

- Chuang, Y.-S., et al. (2024). Simulating Opinion Dynamics with Networks of
  LLM-based Agents. Findings of NAACL.
- Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2023).
  Improving Factuality and Reasoning in Language Models through Multiagent
  Debate. arXiv:2305.14325.
- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., &
  Bernstein, M. S. (2023). Generative Agents: Interactive Simulacra of Human
  Behavior. UIST.
- Park, J. S., et al. (2024). Generative Agent Simulations of 1,000 People.
  arXiv:2411.10109.
- Törnberg, P., Valeeva, D., Uitermark, J., & Bail, C. (2023). Simulating
  Social Media Using Large Language Models to Evaluate Alternative News Feed
  Algorithms. arXiv:2310.05984.
- Yang, Z., et al. (2024). OASIS: Open Agent Social Interaction Simulations
  with One Million Agents. arXiv:2411.11581.

**Dynamique d'opinion et réseaux**

- Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast
  Unfolding of Communities in Large Networks. Journal of Statistical Mechanics.
- Deffuant, G., Neau, D., Amblard, F., & Weisbuch, G. (2000). Mixing Beliefs
  among Interacting Agents. Advances in Complex Systems, 3.
- DeGroot, M. H. (1974). Reaching a Consensus. Journal of the American
  Statistical Association, 69(345).
- Friedkin, N. E., & Johnsen, E. C. (1990). Social Influence and Opinions.
  Journal of Mathematical Sociology, 15(3-4).
- Hegselmann, R., & Krause, U. (2002). Opinion Dynamics and Bounded
  Confidence: Models, Analysis and Simulation. JASSS, 5(3).

**Délibération**

- Fishkin, J. S. (2009). When the People Speak: Deliberative Democracy and
  Public Consultation. Oxford University Press.
- Sunstein, C. R. (2002). The Law of Group Polarization. Journal of Political
  Philosophy, 10(2).
- Convention citoyenne pour le climat (2020). Rapport final.
- Convention citoyenne sur la fin de vie (2023). Rapport final.

**Données de validation**

- Chapel Hill Expert Survey (positions des partis européens, dont français).
- Manifesto Project (MARPOR) : codage des programmes électoraux.
- CEVIPOF : Enquête électorale française et Baromètre de la confiance
  politique.
- European Social Survey, vagues France.

**Données pour générer les profils**

- INSEE : Recensement (fichiers détail), enquête Emploi, enquête Histoire de
  vie et Patrimoine, enquête Revenus fiscaux et sociaux (ERFS), nomenclature
  PCS 2020, grille communale de densité.
- INED-INSEE : enquête Trajectoires et Origines (TeO), pour origine,
  migration et religion.
- DREES : santé, handicap, prestations sociales.
- Deming, W. E., & Stephan, F. F. (1940). On a Least Squares Adjustment of a
  Sampled Frequency Table When the Expected Marginal Totals Are Known. Annals
  of Mathematical Statistics, 11(4). (Méthode IPF.)
- Schwartz, S. H. (1992). Universals in the Content and Structure of Values.
  Advances in Experimental Social Psychology, 25.

**Droit**

- Loi n° 77-808 du 19 juillet 1977 relative à la publication et à la diffusion
  de certains sondages d'opinion.

**Sources techniques**

- LiteLLM, routage : https://docs.litellm.ai/docs/routing
- LiteLLM, reprises et replis : https://docs.litellm.ai/docs/router/learn/reliability
- OpenRouter, modèles gratuits : https://openrouter.ai/collections/free-models/
- OpenRouter, support et limites : https://openrouter.ai/support/
- Service Public, scrutin présidentiel : https://www.service-public.gouv.fr/particuliers/vosdroits/F1940

Vérifier à nouveau les catalogues, quotas, prix, candidatures et corpus avant
chaque campagne expérimentale. Les choix méthodologiques ci-dessus sont des
propositions pour ce projet, pas des conclusions issues de ces documentations.
