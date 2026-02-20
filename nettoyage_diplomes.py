import pandas as pd
import os

# =============================================================================
# Script de nettoyage du fichier base-cc-diplomes-formation-2016.xls
# Extraction : Niveau de diplome 2016 – Grand Est uniquement
# Feuille : COM_2016
# =============================================================================

# Chemins des fichiers
input_path = os.path.join("Dataset 2016", "base-cc-diplomes-formation-2016.xls")
output_path = os.path.join("Dataset 2016", "clean_diplomes_2016_grand_est.csv")

# ---- 1. Lecture du fichier Excel ----
print("=== Lecture du fichier source ===")
df = pd.read_excel(input_path, sheet_name="COM_2016", skiprows=5, engine="xlrd")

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

# ---- 4. Selection des colonnes de diplome ----
# P16_NSCOL15P         = Pop non scolarisee 15 ans+ (total)
# P16_NSCOL15P_DIPLMIN = Sans diplome / diplome minimal
# P16_NSCOL15P_CAPBEP  = CAP / BEP
# P16_NSCOL15P_BAC     = Baccalaureat
# P16_NSCOL15P_SUP     = Diplome superieur (Bac+2 et plus)
colonnes = ["CODGEO", "P16_NSCOL15P", "P16_NSCOL15P_DIPLMIN",
            "P16_NSCOL15P_CAPBEP", "P16_NSCOL15P_BAC", "P16_NSCOL15P_SUP"]

df_clean = df_grand_est[colonnes].copy()
df_clean = df_clean.rename(columns={
    "CODGEO": "COM",
    "P16_NSCOL15P": "Pop_NonScol_15plus",
    "P16_NSCOL15P_DIPLMIN": "Sans_Diplome",
    "P16_NSCOL15P_CAPBEP": "CAP_BEP",
    "P16_NSCOL15P_BAC": "Baccalaureat",
    "P16_NSCOL15P_SUP": "Diplome_Superieur"
})

print(f"\n[OK] Colonnes selectionnees et renommees : {list(df_clean.columns)}")

# ---- 5. Conversion en numerique ----
for col in ["Pop_NonScol_15plus", "Sans_Diplome", "CAP_BEP", "Baccalaureat", "Diplome_Superieur"]:
    df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

# ---- 6. Calcul du taux de diplomes du superieur ----
# Taux = Diplome_Superieur / Pop_NonScol_15plus * 100
df_clean["Taux_Diplome_Sup_2016"] = df_clean.apply(
    lambda row: round(
        row["Diplome_Superieur"] / row["Pop_NonScol_15plus"] * 100, 2
    ) if row["Pop_NonScol_15plus"] > 0 else None,
    axis=1
)

print(f"\n[OK] Taux_Diplome_Sup_2016 calcule (en %)")
print(f"Moyenne : {df_clean['Taux_Diplome_Sup_2016'].mean():.2f}%")
print(f"Min : {df_clean['Taux_Diplome_Sup_2016'].min():.2f}%")
print(f"Max : {df_clean['Taux_Diplome_Sup_2016'].max():.2f}%")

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
