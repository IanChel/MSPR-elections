import pandas as pd
import os

# =============================================================================
# Script de fusion de tous les datasets nettoyes
# Jointure sur le code commune (COM) + departement pour la delinquance
# Utilise les resultats du 2eme tour (MACRON vs LE PEN)
# =============================================================================

output_path = os.path.join("Dataset 2016", "dataset_final_grand_est.csv")

# ---- 1. Chargement des datasets nettoyes ----
print("=== Chargement des datasets ===")

df_revenus = pd.read_csv("Dataset 2016/clean_revenus_2016_grand_est.csv", sep=";", dtype={"COM": str})
print(f"  Revenus       : {len(df_revenus)} lignes")

df_comparateur = pd.read_csv("Dataset 2016/clean_comparateur_2016_grand_est.csv", sep=";", dtype={"COM": str})
print(f"  Comparateur   : {len(df_comparateur)} lignes")

df_diplomes = pd.read_csv("Dataset 2016/clean_diplomes_2016_grand_est.csv", sep=";", dtype={"COM": str})
print(f"  Diplomes      : {len(df_diplomes)} lignes")

df_elections = pd.read_csv("Dataset 2016/clean_elections_2017_T2_grand_est.csv", sep=";", dtype={"COM": str})
print(f"  Elections T2  : {len(df_elections)} lignes")

df_delinquance = pd.read_csv("Dataset 2016/Délinquance_2016.csv", sep=";")
print(f"  Delinquance   : {len(df_delinquance)} lignes")

# ---- 2. Normaliser les codes COM sur 5 caracteres ----
for df in [df_revenus, df_comparateur, df_diplomes, df_elections]:
    df["COM"] = df["COM"].astype(str).str.strip().str.zfill(5)

print("\n[OK] Codes COM normalises sur 5 caracteres")

# ---- 3. Fusion des datasets communaux ----
print("\n=== Fusion des datasets ===")

# Base : Elections Tour 2 (avec Vainqueur deja calcule)
df_merged = df_elections.copy()
print(f"  Base (elections T2) : {len(df_merged)} lignes")

# + Revenus
df_merged = df_merged.merge(df_revenus[["COM", "Revenu_Median_2016"]], on="COM", how="left")
print(f"  + Revenus           : {len(df_merged)} lignes ({df_merged['Revenu_Median_2016'].notna().sum()} matchs)")

# + Population / Emploi / Chomage
df_merged = df_merged.merge(
    df_comparateur[["COM", "Population_2016", "Emploi_2016", "Superficie_km2", "Chomage_2016"]],
    on="COM", how="left"
)
print(f"  + Comparateur       : {len(df_merged)} lignes ({df_merged['Population_2016'].notna().sum()} matchs)")

# + Diplomes
df_merged = df_merged.merge(
    df_diplomes[["COM", "Taux_Diplome_Sup_2016"]],
    on="COM", how="left"
)
print(f"  + Diplomes          : {len(df_merged)} lignes ({df_merged['Taux_Diplome_Sup_2016'].notna().sum()} matchs)")

# ---- 4. Jointure delinquance (par departement) ----
df_merged["Code_departement"] = df_merged["COM"].str[:2]

df_delinquance["Code_departement"] = df_delinquance["Code_departement"].astype(str).str.strip().str.zfill(2)

# Convertir les virgules en points et caster en float
df_delinquance["taux_pour_mille"] = (
    df_delinquance["taux_pour_mille"]
    .astype(str)
    .str.replace(",", ".", regex=False)
)
df_delinquance["taux_pour_mille"] = pd.to_numeric(df_delinquance["taux_pour_mille"], errors="coerce")

# Sommer les 18 types de delits par departement = Indice global d'insecurite
df_delinq_total = df_delinquance.groupby("Code_departement")["taux_pour_mille"].sum().reset_index()
df_delinq_total = df_delinq_total.rename(columns={"taux_pour_mille": "Indice_Insecurite_Total"})
df_delinq_total["Indice_Insecurite_Total"] = df_delinq_total["Indice_Insecurite_Total"].round(2)

df_merged = df_merged.merge(df_delinq_total, on="Code_departement", how="left")
print(f"  + Delinquance       : {len(df_merged)} lignes (Indice_Insecurite_Total = somme des 18 taux pour mille)")

# Supprimer la colonne temporaire
df_merged = df_merged.drop(columns=["Code_departement"])

# ---- 5. Afficher la repartition des vainqueurs ----
print(f"\n[OK] Repartition des vainqueurs (Tour 2) :")
print(df_merged["Vainqueur"].value_counts().to_string())

# ---- 6. Nettoyage final ----
nb_avant = len(df_merged)
df_clean = df_merged.dropna(subset=["Revenu_Median_2016", "Population_2016", "Taux_Diplome_Sup_2016"])
nb_apres = len(df_clean)

print(f"\n=== Nettoyage final ===")
print(f"Lignes avant : {nb_avant}")
print(f"Lignes apres (sans NaN sur indicateurs cles) : {nb_apres}")
print(f"Lignes supprimees : {nb_avant - nb_apres}")

# ---- 7. Export ----
df_clean.to_csv(output_path, sep=";", index=False, encoding="utf-8")

print(f"\n{'='*50}")
print(f"Dataset final exporte : {output_path}")
print(f"   Nombre de lignes : {len(df_clean)}")
print(f"   Nombre de colonnes : {len(df_clean.columns)}")
print(f"   Colonnes : {list(df_clean.columns)}")
print(f"\nApercu :")
print(df_clean[["COM", "Commune", "Vainqueur", "MACRON", "LE_PEN", "Revenu_Median_2016", "Taux_Diplome_Sup_2016", "Indice_Insecurite_Total"]].head(10))
