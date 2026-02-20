import pandas as pd
import os

# =============================================================================
# Script de nettoyage du fichier Revenus.xls
# Filtre : communes de la région Grand Est uniquement
# Colonnes du fichier (feuille ENSEMBLE, après skiprows=4) :
# CODGEO, LIBGEO, NBMEN16, NBPERS16, NBUC16, Q116, Q216, Q316, Q3_Q1,
# D116, D216, D316, D416, D616, D716, D816, D916, RD, S80S2016, GI16,
# PACT16, PTSA16, PCHO16, PBEN16, PPEN16, PPAT16, PPSOC16, PPFAM16,
# PPMINI16, PPLOGT16, PIMPOT16
# =============================================================================

# Chemin du fichier source
input_path = os.path.join("Dataset 2016", "Revenus.xls")
output_path = os.path.join("Dataset 2016", "clean_revenus_2016_grand_est.csv")

# ---- 1. Lecture du fichier Excel ----
# skiprows=4 pour ignorer les 4 premières lignes et avoir CODGEO comme en-tête
# sheet_name="ENSEMBLE" pour cibler la bonne feuille
print("=== Lecture du fichier source ===")
df = pd.read_excel(input_path, sheet_name="ENSEMBLE", skiprows=4, engine="xlrd")

print(f"Nombre de lignes : {len(df)}")
print(f"Nombre de colonnes : {len(df.columns)}")
print(f"Colonnes : {list(df.columns)}")
print(f"\nAperçu des premières lignes :")
print(df.head())

# ---- 2. Nettoyage de CODGEO ----
# S'assurer que les codes INSEE sont des chaînes sur 5 caractères
df["CODGEO"] = df["CODGEO"].astype(str).str.strip().str.zfill(5)

print(f"\n✅ CODGEO converti en chaîne de 5 caractères")
print(f"Exemples : {df['CODGEO'].head(10).tolist()}")

# ---- 3. Filtre géographique : Grand Est uniquement ----
# Départements du Grand Est : 08, 10, 51, 52, 54, 55, 57, 67, 68, 88
departements_grand_est = ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"]

df_grand_est = df[df["CODGEO"].str[:2].isin(departements_grand_est)].copy()

print(f"\n=== Filtre Grand Est ===")
print(f"Lignes avant filtre : {len(df)}")
print(f"Lignes après filtre (Grand Est) : {len(df_grand_est)}")
print(f"Lignes supprimées : {len(df) - len(df_grand_est)}")

# ---- 4. Sélection et renommage des colonnes ----
<<<<<<< HEAD
# On garde "CODGEO" (-> COM), "LIBGEO" (-> Commune) et "Q216" (médiane Q2 2016 -> Revenu_Median_2016)
df_clean = df_grand_est[["CODGEO", "LIBGEO", "Q216"]].copy()
df_clean = df_clean.rename(columns={
    "CODGEO": "COM",
    "LIBGEO": "Commune",
=======
# On ne garde que CODGEO (-> COM) et Q216 (-> Revenu_Median_2016)
df_clean = df_grand_est[["CODGEO", "Q216"]].copy()
df_clean = df_clean.rename(columns={
    "CODGEO": "COM",
>>>>>>> 2daec5aa425ca8de1bae09bd952cfb1852d99e6a
    "Q216": "Revenu_Median_2016"
})

print(f"\n✅ Colonnes sélectionnées et renommées : {list(df_clean.columns)}")

# ---- 5. Nettoyage de Revenu_Median_2016 ----
# Remplacer les virgules par des points et enlever les espaces
df_clean["Revenu_Median_2016"] = (
    df_clean["Revenu_Median_2016"]
    .astype(str)
    .str.replace("//, "." , regex=False)
    .str.replace(" ", "", regex=False)
    .str.strip()
)

# Conversion en float (les erreurs deviennent NaN)
df_clean["Revenu_Median_2016"] = pd.to_numeric(
    df_clean["Revenu_Median_2016"], errors="coerce"
)

print(f"\n✅ Revenu_Median_2016 converti en float")
print(f"Valeurs NaN détectées : {df_clean['Revenu_Median_2016'].isna().sum()}")

# ---- 6. Suppression des valeurs manquantes ----
nb_avant = len(df_clean)
df_clean = df_clean.dropna()
nb_apres = len(df_clean)

print(f"\n=== Suppression des NaN ===")
print(f"Lignes avant dropna : {nb_avant}")
print(f"Lignes après dropna : {nb_apres}")
print(f"Lignes supprimées : {nb_avant - nb_apres}")

# ---- 7. Export du fichier nettoyé ----
df_clean.to_csv(output_path, sep=";", index=False, encoding="utf-8")

print(f"\n{'='*50}")
print(f"💾 Fichier nettoyé exporté : {output_path}")
print(f"   Séparateur : ;")
print(f"   Encodage : utf-8")
print(f"   Nombre de lignes : {len(df_clean)}")
print(f"   Colonnes : {list(df_clean.columns)}")
print(f"\nAperçu du résultat final :")
print(df_clean.head(10))