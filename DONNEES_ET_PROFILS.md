# Données publiques françaises et profils des citoyens

Date : 13 novembre 2026. Complète RESEARCH_DESIGN.md (section 5.1, profils de
vie) et QUESTIONS_DE_RECHERCHE.md. Les références marquées ✔ ont été retrouvées
en ligne le 13 novembre 2026.

## 1. Principe

1. **Aucun attribut inventé.** Le cœur de chaque profil vient d'une vraie
   personne du recensement, avec sa vraie famille. Ce que le recensement ne
   contient pas reste vide, et la liste en est tenue (`a_apparier`), en
   attendant un appariement statistique avec des enquêtes.
2. **Pas de LLM pour fabriquer les profils.** Un modèle qui inventerait les
   biographies y mettrait ses stéréotypes (caricature, aplatissement des
   groupes) et le biais propre à ce modèle. Les profils sont mis en texte par
   des gabarits fixes.
3. **Plusieurs modèles pour jouer les profils.** Chaque citoyen peut être
   incarné par plusieurs modèles qui tournent entre les rôles. Voir la règle
   commune de QUESTIONS_DE_RECHERCHE.md.

## 2. Données publiques utiles

| Donnée | Producteur | Contenu utile | Accès | Usage dans le projet | Statut |
|---|---|---|---|---|---|
| **Recensement 2022, individus localisés au canton-ou-ville** | INSEE | 17,5 millions de lignes, 94 variables : âge, sexe, nationalité, immigration, lieu de naissance, diplôme, activité, groupe socioprofessionnel, secteur, logement, voitures, territoire, **liens familiaux dans le ménage** (LPRM, LIENF, NUMF), poids IPONDI | Libre, téléchargement direct (CSV 506 Mo, Parquet 488 Mo) | **Cœur des profils (fait)** | ✔ téléchargé |
| Recensement 2022, logements | INSEE | Caractéristiques des logements | Libre | Compléments sur le logement | ✔ existe |
| Histoire de vie et Patrimoine 2020-2021 | INSEE | 10 250 ménages : patrimoine détaillé, dettes, héritages, histoire de vie. Au début 2021, la moitié des ménages ont un patrimoine brut supérieur à 177 200 € | Fichiers détaillés pour la recherche (Quetelet-Progedo ou CASD, conditions à vérifier) ; tableaux publiés en libre accès | Patrimoine, dettes, héritages | ✔ |
| Histoire de vie et Patrimoine 2023-2024 | INSEE | Environ 17 000 ménages, en cours d'exploitation | À venir | Version plus récente | ✔ |
| Trajectoires et Origines 2 (TeO2), 2019-2020 | INED et INSEE | 26 500 personnes : origines, langues, **religion**, discriminations, sociabilité | Fichier de recherche via Quetelet-Progedo ; fichier complet via le CASD | Religion, origines, discriminations vécues | ✔ |
| **Baromètre d'opinion de la DREES, vague 2025** | DREES | 4 002 personnes en face à face (octobre-décembre 2025, quotas, poids de redressement), 359 variables : profil (âge, sexe, région, taille d'agglomération, profession, diplôme, revenu, niveau de vie, **statut de logement**, religion, nationalité, pays de naissance, syndicat), **autoplacement gauche-droite de 0 à 10**, opinions sur l'immigration, l'État, les inégalités, la pauvreté, le RSA, les retraites, la protection sociale, la santé, la famille, la fin de vie. Questionnaire en quatre versions (A à D) : certaines questions ne sont posées qu'à une moitié | **Libre, sans compte** (Licence Ouverte 2.0), portail open data de la DREES ; `python -m scripts.fetch_drees_barometre --annee 2025` | **Référence humaine individuelle de l'audit de validité (orientation A)** | ✔ téléchargé le 19/11/2026 (`data/externes/drees_barometre/2025/`, empreintes dans `manifest.json`) |
| European Social Survey, vague 11 | ESS ERIC | Valeurs, confiance, religion, intérêt politique, autoplacement gauche-droite, vote ; France incluse | Gratuit, **mais compte personnel obligatoire** sur le portail ESS (Sikt) : à créer par le porteur du projet | Complément de l'audit : vote à la dernière élection, confiance, Europe ; référence humaine pour Q13 | ✔ (publication finale en déc. 2025) |
| French Election Study 2022 (panel du CDSP, Sciences Po) | CDSP | Panel électoral 2022 ; module CSES | Via le CDSP (conditions à vérifier) | Vote 2022 et attitudes ; validation | ✔ existe |
| Enquête électorale 2022 (Ipsos, CEVIPOF, *Le Monde*, Fondation Jean-Jaurès) | Ipsos, CEVIPOF | Plus de 10 000 personnes suivies d'avril 2021 à juin 2022 | Résultats publiés ; microdonnées non trouvées | Références agrégées | ✔ |
| Participation électorale 2022 | INSEE | Participation et abstention par âge, diplôme et niveau de vie (Insee Première n° 1928 et 1929) | Libre | Référence pour l'abstention (Q12) | ✔ |
| Programmes présidentiels 2027 | Partis et candidats | 26 candidats, collecte locale | `data/programmes/` | Agents-partis, boussole électorale (Q6) | ✔ collecté |
| Flux de 81 médias | Médias | Titres et chapôs, collecte incrémentale | `data/medias/` | Agents journalistes (Q8) | ✔ collecté |
| Grand Débat National, conventions citoyennes, scrutins de l'Assemblée, sondages, OpenFisca | Divers | Voir BRAINSTORM_RECHERCHE_IA.md, section 4 | Libre | Validation et ancrage économique | ✔ |
| Répertoire national des élus | Ministère de l'Intérieur | Élus en fonction | Libre (à vérifier) | Rôles de personnalité publique (Q20) | à vérifier |
| Déclarations des élus | HATVP | Intérêts et patrimoine des élus | Libre (à vérifier) | Idem | à vérifier |
| Revenus localisés (Filosofi), revenus fiscaux et sociaux (ERFS) | INSEE | Revenus et niveau de vie | Tableaux libres ; ERFS réservée à la recherche (à vérifier) | Revenu selon le profil | à vérifier |

## 3. Travaux existants réutilisés ou cités

**Populations synthétiques** (méthodes classiques, sans LLM) :
- **eqasim**, chaîne libre qui construit ménages, personnes et activités pour
  l'Île-de-France à partir de données ouvertes, dont le recensement INSEE
  (Hörl & Balac, *Transportation Research Part C*, 2021 ✔).
- Déclinaison régionale autour de Lyon (`irtx-synpop` ✔).
- Comparaison récente d'algorithmes de synthèse sur le recensement
  d'Île-de-France (Zehounkpe, Hörl & Oukhellou, 2026 ✔).
- Techniques employées ou prévues :
  - échantillonnage pondéré A-Res (Efraimidis & Spirakis, 2006, à vérifier) ;
  - ajustement proportionnel itératif (Deming & Stephan, 1940) ;
  - appariement statistique (D'Orazio, Di Zio & Scanu, 2006, à vérifier).

**Agents LLM à profil :**
- Échantillonnage silicium sur des profils réels (Argyle et al., *Political
  Analysis*, 2023 ✔).
- Agents construits à partir d'entretiens (Park et al., 2024 ✔).
- Biographies (Anthology ✔).
- Jumeaux numériques (Twin-2K-500 ✔).
- Grandes sociétés d'agents (AgentSociety ✔, OASIS ✔).
- Allemagne : vote prédit par GPT-3.5 sur les profils d'une grande enquête
  électorale allemande (GLES), avec un biais vers les Verts et Die Linke (von
  der Heyde et al. ✔).
- Brésil, présidentielle 2022 : échantillons humains complétés par des LLM
  (Gudiño, Grandi & Hidalgo, 2024 ✔).

**Manque confirmé.** Aucune étude trouvée ne simule des électeurs **français**
avec des LLM à partir du recensement. C'est la place de ce travail.

## 4. Le générateur v0 (fait)

**Commande**

```bash
python -m scripts.build_population --menages 2000 --graine 42
python -m scripts.build_population --menages 500 --departement 59 --departement 62
```

**Code**
- `src/population/census.py` : lecture en flux de l'archive ZIP du recensement
  et tirage pondéré de ménages entiers en un seul passage.
- `src/population/profiles.py` : profils et liens familiaux.
- `src/population/render.py` : mise en texte des profils.
- `tests/test_population_profiles.py` : 4 tests hors ligne sur un mini
  recensement fictif.

**Fonctionnement**
1. Lecture du fichier national (4,6 Go de CSV), directement dans l'archive.
2. Tirage de ménages entiers, proportionnellement à leur poids. On garde donc
   les vraies familles.
3. Pour chaque personne :
   - les codes INSEE et leurs libellés, regroupés en six rubriques : identité,
     territoire, ménage et famille, études, travail, logement ;
   - l'indicateur **électeur potentiel** : nationalité française et 18 ans ou
     plus ;
   - les **liens familiaux** : conjoint, père, mère, fils, fille, frère, sœur,
     grands-parents, beaux-parents, colocataires.

   Les mineurs et les étrangers restent dans le foyer comme membres non
   électeurs.
4. Comparaison automatique avec le recensement entier.

**Premier tirage** (graine 42) : `data/population/france_2000m_g42/`, local et
ignoré par git.
- 2 000 ménages, 4 239 personnes, 3 098 électeurs potentiels.
- 82 secondes et 80 Mo de mémoire.
- Le champ représenté : 66,3 millions de personnes et 48,0 millions d'électeurs
  potentiels, une fois les poids appliqués.
- Liens familiaux du tirage :
  - 1 972 liens de conjoint ;
  - 2 039 liens parent-enfant, comptés dans chaque sens ;
  - 1 332 liens entre frères et sœurs ;
  - 34 liens grand-parent / petit-enfant ;
  - 230 liens entre colocataires.
- 712 électeurs vivent seuls.

**Écart au recensement.** On mesure, pour chaque variable, la distance de
variation totale : 0 si l'échantillon a la même distribution que le
recensement, 1 si les deux n'ont rien en commun.

| Variable | Toute la population | Électeurs potentiels |
|---|---|---|
| Sexe | 0,007 | 0,013 |
| Âge (classes de 5 ans) | 0,034 | 0,039 |
| Groupe socioprofessionnel | 0,014 | 0,020 |
| Diplôme | 0,022 | 0,024 |
| Région | 0,034 | 0,030 |
| Immigration | 0,001 | 0,002 |
| Nationalité | 0,002 | 0,000 |
| Type d'activité | 0,012 | 0,006 |
| Statut d'occupation du logement | 0,010 | 0,011 |
| Statut conjugal | 0,013 | 0,014 |

Tous les écarts restent sous 0,04 : c'est l'ordre de grandeur attendu du seul
hasard d'échantillonnage pour environ 3 000 personnes réparties sur une
vingtaine de catégories. Pour un plus grand tirage, il suffit de changer
`--menages`.

**Limites connues**
- **Personnes hors ménage exclues** : environ 2 % de la population (maisons de
  retraite, foyers, prisons). Cela sous-représente notamment les personnes
  âgées très dépendantes.
- **Géographie** : le pseudo-canton est une grande ville ou un groupe de
  communes, pas une commune. La géographie est celle de 2024.
- **Électeur potentiel ≠ inscrit** : la non-inscription est à ajouter (Q12).
- **Données de 2022** : pour simuler 2027, il faudra faire vieillir la
  population de cinq ans. Les âges avancent, de nouveaux électeurs atteignent
  18 ans, les familles changent.
- **Personnes hors ménage** : la part d'environ 2 % est calculée sur les lignes
  du fichier (17,20 millions retenues sur 17,55 millions), sans pondération.

## 5. Couches suivantes (à faire)

**Couche 2 — appariement statistique.** On ajoute ce que le recensement ignore,
en tirant chaque valeur dans la distribution observée chez des personnes
réelles qui ressemblent au citoyen (même âge, sexe, diplôme, groupe social,
territoire, situation familiale) :

| Attribut | Source | Variables communes pour l'appariement |
|---|---|---|
| Patrimoine, dettes, héritage | Histoire de vie et Patrimoine | âge, groupe socioprofessionnel, diplôme, statut d'occupation, type de ménage |
| Revenu, niveau de vie | Revenus fiscaux et sociaux ou Filosofi | idem, plus le territoire |
| Religion, origines | TeO2 | âge, immigration, lieu de naissance, région |
| Valeurs, confiance, autoplacement politique | ESS vague 11 | âge, sexe, diplôme, activité, région, religion une fois appariée |
| Vote 2022, participation | French Election Study 2022 ; INSEE (participation) | idem |

- **Méthode.** Appariement statistique par cellules (*hot-deck*) ou par
  appariement sur valeur prédite, en conservant les corrélations entre
  attributs.
- **Imputation multiple.** On produit **plusieurs populations** pour
  propager l'incertitude de l'appariement dans les résultats.
- **Accès aux données.** Les microdonnées d'enquête demandent un accès
  chercheur (Quetelet-Progedo, CASD, CDSP). Ces démarches sont à faire par
  l'étudiant ou le laboratoire. Les résultats ne pourront être publiés que
  sous forme agrégée.

**Couche 3 — réseau hors du ménage (Q19).**
- **Mode territorial** : tirer beaucoup de ménages dans quelques départements
  (`--departement`), puis relier les personnes par des liens d'amitié, de
  travail (même secteur, même zone) et de voisinage.
- **Homophilie** : la probabilité d'un lien dépend de la proximité d'âge, de
  diplôme, de groupe social et de territoire.
- **Paramètres à calibrer** : nombre moyen de liens, part des liens forts. Il
  faut trouver une enquête française sur la sociabilité.
- **Intérêt** : on règle séparément homophilie et influence, ce que les
  données observées ne permettent pas (Shalizi & Thomas, 2011 ✔).

**Couche 4 — histoire de vie.** Événements cohérents avec le profil :
chômage, déménagement, deuil, naissance. Ils seraient tirés de distributions
officielles plutôt qu'inventés par un LLM.

**Couche 5 — rôles publics (Q20).** Élus, journalistes, responsables
associatifs. Le Répertoire national des élus peut servir de modèle.

## 6. Mise en texte et conditionnement (Q16)

Deux formes sont déjà codées, sans LLM (`src/population/render.py`) :
- **fiche** : liste structurée par rubrique ;
- **récit** : présentation à la première personne, avec les accords en genre et
  la famille (« Je vis avec : conjointe (39 ans, électrice), fils (11 ans, non
  électeur)... »).

Des exemples se trouvent dans `data/population/france_2000m_g42/exemples.md`.
Les autres formes (événements de vie, exemples de réponses, LoRA, vecteurs de
pilotage) sont décrites dans QUESTIONS_DE_RECHERCHE.md, Q16.

**Si un LLM rédige un jour des biographies plus riches**, il faut :
- en utiliser **plusieurs** ;
- auditer les textes produits pour repérer la caricature (*marked personas*,
  CoMPosT) ;
- comparer les résultats obtenus avec ces biographies et avec les gabarits.

## 7. Droits et éthique

- **Recensement.** Le fichier détail est diffusé librement par l'INSEE.
  Licence exacte à confirmer sur la page des mentions légales ; l'INSEE diffuse
  en général sous Licence Ouverte. Les profils tirés de ce fichier peuvent être
  partagés.
- **Enquêtes appariées.** Les fichiers de recherche (HVP, TeO2, French Election
  Study) imposent leurs propres conditions : pas de réidentification, pas de
  diffusion des microdonnées, seulement des résultats agrégés. Une population
  enrichie par ces enquêtes ne devra donc pas être publiée telle quelle.
- **Mise en garde méthodologique.** Les citoyens synthétiques ne remplacent pas
  la consultation de vrais citoyens (Agnew et al., 2024). Le recensement donne
  une population **réaliste**, pas des personnes réelles qui auraient consenti
  à être simulées.
