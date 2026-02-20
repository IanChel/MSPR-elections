import pandas as pd
import os

# =============================================================================
# Script de nettoyage du fichier base_cc_comparateur.csv
# Extraction : Population, Emploi, Chômage (2016) – Grand Est uniquement
# =============================================================================

# Chemins des fichiers
input_path = os.path.join("Dataset 2016", "base_cc_comparateur.csv")
output_path = os.path.join("Dataset 2016", "clean_comparateur_2016_grand_est.csv")

# ---- 1. Lecture du fichier CSV ----
print("=== Lecture du fichier source ===")
df = pd.read_csv(input_path, sep=";", encoding="latin-1", low_memory=False)

print(f"Nombre de lignes : {len(df)}")
print(f"Nombre de colonnes : {len(df.columns)}")
print(f"Colonnes : {list(df.columns)}")
print(f"\nApercu des premieres lignes :")
print(df.head())

# ---- 2. Nettoyage de CODGEO ----
df["CODGEO"] = df["CODGEO"].astype(str).str.strip().str.zfill(5)

print(f"\n[OK] CODGEO converti en chaine de 5 caracteres")
print(f"Exemples : {df['CODGEO'].head(10).tolist()}")

# ---- 3. Filtre geographique : Grand Est uniquement ----
departements_grand_est = ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"]

df_grand_est = df[df["CODGEO"].str[:2].isin(departements_grand_est)].copy()

print(f"\n=== Filtre Grand Est ===")
print(f"Lignes avant filtre : {len(df)}")
print(f"Lignes apres filtre (Grand Est) : {len(df_grand_est)}")
print(f"Lignes supprimees : {len(df) - len(df_grand_est)}")

# ---- 4. Selection et renommage des colonnes ----
df_clean = df_grand_est[["CODGEO", "P16_POP", "P16_EMPLT", "SUPERF"]].copy()
df_clean = df_clean.rename(columns={
    "CODGEO": "COM",
    "P16_POP": "Population_2016",
    "P16_EMPLT": "Emploi_2016",
    "SUPERF": "Superficie_km2"
})

print(f"\n[OK] Colonnes selectionnees et renommees : {list(df_clean.columns)}")

# ---- 5. Conversion en numerique ----
df_clean["Population_2016"] = pd.to_numeric(df_clean["Population_2016"], errors="coerce")
df_clean["Emploi_2016"] = pd.to_numeric(df_clean["Emploi_2016"], errors="coerce")
df_clean["Superficie_km2"] = pd.to_numeric(df_clean["Superficie_km2"], errors="coerce")

# ---- 6. Calcul du taux de chomage ----
# Approximation : (Population - Emploi) / Population * 100
# Note : c'est un proxy car P16_EMPLT = emplois localises dans la commune
df_clean["Chomage_2016"] = df_clean.apply(
    lambda row: round(
        (row["Population_2016"] - row["Emploi_2016"]) / row["Population_2016"] * 100, 2
    ) if row["Population_2016"] > 0 else None,
    axis=1
)

print(f"\n[OK] Chomage_2016 calcule (taux en %)")
print(f"Moyenne : {df_clean['Chomage_2016'].mean():.2f}%")
print(f"Min : {df_clean['Chomage_2016'].min():.2f}%")
print(f"Max : {df_clean['Chomage_2016'].max():.2f}%")

# ---- 7. Suppression des valeurs manquantes ----
nb_avant = len(df_clean)
df_clean = df_clean.dropna()
nb_apres = len(df_clean)

print(f"\n=== Suppression des NaN ===")
print(f"Lignes avant dropna : {nb_avant}")
print(f"Lignes apres dropna : {nb_apres}")
print(f"Lignes supprimees : {nb_avant - nb_apres}")

# ---- 8. Export du fichier nettoye ----
df_clean.to_csv(output_path, sep=";", index=False, encoding="utf-8")

print(f"\n{'='*50}")
print(f"Fichier nettoye exporte : {output_path}")
print(f"   Separateur : ;")
print(f"   Encodage : utf-8")
print(f"   Nombre de lignes : {len(df_clean)}")
print(f"   Colonnes : {list(df_clean.columns)}")
print(f"\nApercu du resultat final :")
print(df_clean.head(10))
