# MSPR TPRE813 — Prédiction des Tendances Électorales

## Objectif

Preuve de concept (POC) pour la société **Electio-Analytics** : prédire les tendances électorales à moyen terme en se basant sur des indicateurs socio-économiques.

**Zone géographique** : Région **Grand Est** (départements 08, 10, 51, 52, 54, 55, 57, 67, 68, 88)

---

## Indicateurs retenus

| # | Indicateur | Source | Granularité |
|---|---|---|---|
| 1 | 💰 Revenus | Revenus.xls (INSEE) | Commune |
| 2 | 👥 Population / Densité | base_cc_comparateur.csv (INSEE) | Commune |
| 3 | 💼 Emploi / Chômage | base_cc_comparateur.csv (INSEE) | Commune |
| 4 | 🎓 Niveau de diplôme | base-cc-diplomes-formation-2016.xls (INSEE) | Commune |
| 5 | 🔒 Sécurité | Délinquance.csv (data.gouv.fr) | Département |
| 🗳️ | Résultats électoraux (T2) | Presidentielle_2017_Tour_2 (data.gouv.fr) | Commune |

---

## Scripts de nettoyage

### `nettoyage_revenus.py`
- **Source** : `Dataset 2016/Revenus.xls` (feuille `ENSEMBLE`, skiprows=5)
- **Sortie** : `Dataset 2016/clean_revenus_2016_grand_est.csv`
- **Colonnes** : `COM`, `Commune`, `Revenu_Median_2016`
- **Traitement** : Lecture Excel, filtre Grand Est, extraction du revenu médian (Q216), conversion numérique, suppression des NaN
- **Résultat** : ~4 281 communes

### `nettoyage_comparateur.py`
- **Source** : `Dataset 2016/base_cc_comparateur.csv`
- **Sortie** : `Dataset 2016/clean_comparateur_2016_grand_est.csv`
- **Colonnes** : `COM`, `Population_2016`, `Emploi_2016`, `Superficie_km2`, `Chomage_2016`
- **Traitement** : Extraction des colonnes 2016 (P16_POP, P16_EMPLT), calcul du taux de chômage proxy : `(Population - Emploi) / Population × 100`
- **Résultat** : ~5 109 communes

### `nettoyage_diplomes.py`
- **Source** : `Dataset 2016/base-cc-diplomes-formation-2016.xls` (feuille `COM_2016`, skiprows=5)
- **Sortie** : `Dataset 2016/clean_diplomes_2016_grand_est.csv`
- **Colonnes** : `COM`, `Pop_NonScol_15plus`, `Sans_Diplome`, `CAP_BEP`, `Baccalaureat`, `Diplome_Superieur`, `Taux_Diplome_Sup_2016`
- **Traitement** : Extraction des niveaux de diplôme de la population non scolarisée 15 ans+, calcul du taux de diplômés du supérieur en %
- **Résultat** : ~5 115 communes

### `nettoyage_delinquance.py`
- **Source** : `Dataset 2016/Délinquance.csv`
- **Sortie** : `Dataset 2016/Délinquance_2016.csv`
- **Colonnes** : `Code_departement`, `indicateur`, `taux_pour_mille`, ...
- **Traitement** : Filtrage sur l'année 2016 uniquement
- **⚠️ Granularité** : Département (pas commune). Jointure via le code département dans le script de fusion.
- **Résultat** : ~1 818 lignes (101 départements × 18 types de délits)

### `nettoyage_elections.py` (Tour 1)
- **Source** : `Dataset 2016/Presidentielle_2017_Resultats_Communes_Tour_1_c.csv`
- **Sortie** : `Dataset 2016/clean_elections_2017_grand_est.csv`
- **Colonnes** : `COM`, `Commune`, participation, + **% des voix pour les 11 candidats**
- **Résultat** : ~5 130 communes
- ℹ️ Non utilisé dans le dataset final (remplacé par le Tour 2)

### `nettoyage_elections_t2.py` (Tour 2) ⭐
- **Source** : `Dataset 2016/Presidentielle_2017_Resultats_Communes_Tour_2_c.xls` (skiprows=4)
- **Sortie** : `Dataset 2016/clean_elections_2017_T2_grand_est.csv`
- **Colonnes** : `COM`, `Commune`, `Inscrits`, `Votants`, `Exprimes`, `Taux_Abstention`, `Blancs_Nuls_pct`, `MACRON`, `LE_PEN`, `Vainqueur`
- **Traitement** : Lecture Excel, construction du code commune INSEE, extraction des % voix/exprimés pour MACRON et LE PEN, détermination du vainqueur
- **Résultat** : 5 130 communes (MACRON 2 564 / LE PEN 2 491 / Égalité 75)

---

## Script de fusion

### `fusion_datasets.py` ⭐
- **Sortie** : `Dataset 2016/dataset_final_grand_est.csv`
- **Traitement** :
  1. Charge les 5 datasets nettoyés
  2. Joint tout sur le code commune `COM` (left join depuis les élections T2)
  3. Joint la délinquance par code département
  4. Convertit les virgules décimales en points pour la délinquance
  5. Crée `Indice_Insecurite_Total` = somme des 18 taux de délits pour 1000 hab
  6. Supprime les communes sans indicateurs clés (NaN)
- **Résultat** : **4 264 communes, 18 colonnes**

---

## Dataset final : `dataset_final_grand_est.csv`

**4 264 communes × 18 colonnes** — prêt pour la modélisation

### Colonnes

| Colonne | Description | Type |
|---|---|---|
| `COM` | Code INSEE de la commune | Identifiant |
| `Commune` | Nom de la commune | Identifiant |
| `Inscrits` | Nombre d'inscrits | Participation |
| `Abstentions` | Nombre d'abstentions | Participation |
| `Votants` | Nombre de votants | Participation |
| `Exprimes` | Nombre de suffrages exprimés | Participation |
| `Taux_Abstention` | % d'abstention | Participation |
| `Blancs_Nuls_pct` | % de blancs et nuls | Participation |
| `MACRON` | % des voix exprimées pour Macron (T2) | 🗳️ Cible |
| `LE_PEN` | % des voix exprimées pour Le Pen (T2) | 🗳️ Cible |
| `Vainqueur` | MACRON ou LE PEN | 🗳️ Cible |
| `Revenu_Median_2016` | Revenu médian en euros | 💰 Feature |
| `Population_2016` | Population de la commune | 👥 Feature |
| `Emploi_2016` | Nombre d'emplois locaux | 💼 Feature |
| `Superficie_km2` | Superficie en km² | 👥 Feature |
| `Chomage_2016` | Taux de chômage proxy (%) | 💼 Feature |
| `Taux_Diplome_Sup_2016` | % de diplômés du supérieur | 🎓 Feature |
| `Indice_Insecurite_Total` | Somme des 18 taux de délits pour 1000 hab | 🔒 Feature |

### Modélisation possible

- **Classification** : prédire `Vainqueur` (MACRON vs LE PEN) → Logistic Regression, Random Forest, XGBoost
- **Régression** : prédire `MACRON` ou `LE_PEN` (% exact) → Linear Regression, Random Forest Regressor

---

## Lancer les scripts

```bash
# Prérequis
pip install pandas xlrd openpyxl

# Exécution (utiliser -X utf8 sur Windows pour éviter les erreurs d'encodage)
python -X utf8 nettoyage_revenus.py
python -X utf8 nettoyage_comparateur.py
python -X utf8 nettoyage_diplomes.py
python -X utf8 nettoyage_delinquance.py
python -X utf8 nettoyage_elections.py
python -X utf8 nettoyage_elections_t2.py
python -X utf8 fusion_datasets.py
```

**⚠️ Important** : Fermer les fichiers CSV/XLS dans Excel avant de lancer les scripts, sinon `PermissionError`.

---

## Séparateur & Encodage

- **Séparateur CSV** : `;`
- **Encodage** : UTF-8

---

## Prochaines étapes

1. **Analyse exploratoire** — Corrélations entre indicateurs et vote, distributions, visualisations (matplotlib / seaborn)
2. **Feature engineering** — Densité de population (`Population / Superficie`), ratios supplémentaires si besoin
3. **Entraînement du modèle** — Classification (`Vainqueur`) ou régression (`% MACRON`) avec Random Forest, Logistic Regression, XGBoost…
4. **Évaluation** — Accuracy, matrice de confusion, feature importance, cross-validation
5. **Prédiction** — Appliquer le modèle sur d'autres datasets plus récentes (2019,2020 et 2021)
6. **Visualisations finales** — Cartographie des résultats, graphiques pour le rapport (matplotlib / PowerBI)
