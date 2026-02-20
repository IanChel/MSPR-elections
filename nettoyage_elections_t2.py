import pandas as pd
import os

# =============================================================================
# Script de nettoyage - Presidentielle 2017 Tour 2 par commune
# Source : Presidentielle_2017_Resultats_Communes_Tour_2_c.xls
# Filtre : Grand Est uniquement
# =============================================================================

input_path = os.path.join("Dataset 2016", "Presidentielle_2017_Resultats_Communes_Tour_2_c.xls")
output_path = os.path.join("Dataset 2016", "clean_elections_2017_T2_grand_est.csv")

# ---- 1. Lecture du fichier Excel ----
# header=None + skiprows=4 : on saute le titre, lignes vides ET la ligne d'en-tetes
# On accede aux colonnes par index numerique pour eviter les doublons
print("=== Lecture du fichier source (Tour 2) ===")
df = pd.read_excel(input_path, sheet_name=0, header=None, skiprows=4, engine="xlrd")

print(f"Nombre de lignes : {len(df)}")
print(f"Nombre de colonnes : {len(df.columns)}")

# ---- 2. Identifier les deux candidats ----
candidat1 = str(df.iloc[0, 20])  # Nom candidat 1 = MACRON
candidat2 = str(df.iloc[0, 27])  # Nom candidat 2 = LE PEN
print(f"Candidat 1 : {candidat1} {df.iloc[0, 21]}")
print(f"Candidat 2 : {candidat2} {df.iloc[0, 28]}")

# ---- 3. Construire le code commune INSEE ----
# Col 0 = Code departement, Col 2 = Code commune
df[0] = df[0].astype(str).str.strip().str.zfill(2)
df[2] = df[2].astype(str).str.strip().str.zfill(3)
df["COM"] = df[0] + df[2]

print(f"\n[OK] Code COM construit")
print(f"Exemples : {df['COM'].head(5).tolist()}")

# ---- 4. Filtre Grand Est ----
departements_grand_est = ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"]
df_grand_est = df[df[0].isin(departements_grand_est)].copy()

print(f"\n=== Filtre Grand Est ===")
print(f"Lignes avant : {len(df)}")
print(f"Lignes apres : {len(df_grand_est)}")

# ---- 5. Construire le dataset propre ----
result = pd.DataFrame()
result["COM"] = df_grand_est["COM"].values
result["Commune"] = df_grand_est[3].values  # Col 3 = Libelle commune

# Participation
result["Inscrits"] = pd.to_numeric(df_grand_est[4], errors="coerce").values
result["Abstentions"] = pd.to_numeric(df_grand_est[5], errors="coerce").values
result["Votants"] = pd.to_numeric(df_grand_est[7], errors="coerce").values
result["Exprimes"] = pd.to_numeric(df_grand_est[15], errors="coerce").values
result["Taux_Abstention"] = pd.to_numeric(df_grand_est[6], errors="coerce").values
result["Blancs_Nuls_pct"] = pd.to_numeric(df_grand_est[10], errors="coerce").values + \
                            pd.to_numeric(df_grand_est[13], errors="coerce").values

# % voix / exprimes pour chaque candidat
# Col 24 = % Voix/Exp candidat 1 (MACRON)
# Col 31 = % Voix/Exp candidat 2 (LE PEN)
result["MACRON"] = pd.to_numeric(df_grand_est[24], errors="coerce").values
result["LE_PEN"] = pd.to_numeric(df_grand_est[31], errors="coerce").values

# Vainqueur
result["Vainqueur"] = result.apply(
    lambda row: "MACRON" if row["MACRON"] > row["LE_PEN"]
    else "LE PEN" if row["LE_PEN"] > row["MACRON"]
    else "Egalite",
    axis=1
)

print(f"\n[OK] Colonnes construites : {list(result.columns)}")
print(f"\nRepartition des vainqueurs :")
print(result["Vainqueur"].value_counts().to_string())

# ---- 6. Suppression des NaN ----
nb_avant = len(result)
result = result.dropna()
nb_apres = len(result)

print(f"\n=== Suppression des NaN ===")
print(f"Avant : {nb_avant} | Apres : {nb_apres} | Supprimees : {nb_avant - nb_apres}")

# ---- 7. Export ----
result.to_csv(output_path, sep=";", index=False, encoding="utf-8")

print(f"\n{'='*50}")
print(f"Fichier exporte : {output_path}")
print(f"  Lignes : {len(result)}")
print(f"  Colonnes : {list(result.columns)}")
print(f"\nApercu :")
print(result.head(10).to_string())
