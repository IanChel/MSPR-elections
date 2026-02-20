import pandas as pd
import os

# =============================================================================
# Script de nettoyage du fichier Presidentielle_2017_Resultats_Communes_Tour_1
# Filtre : communes de la region Grand Est uniquement
# =============================================================================

# Chemins des fichiers
input_path = os.path.join("Dataset 2016", "Presidentielle_2017_Resultats_Communes_Tour_1_c.csv")
output_path = os.path.join("Dataset 2016", "clean_elections_2017_grand_est.csv")

# ---- 1. Lecture du fichier CSV ----
# skiprows=3 : on saute les 3 premieres lignes (titre + lignes vides)
# La ligne 4 contient les vrais en-tetes
print("=== Lecture du fichier source ===")

# Les colonnes ont des noms dupliques (N Panneau, Sexe, Nom, Prenom, Voix, % pour chaque candidat)
# On les lit d'abord avec des noms generiques
df = pd.read_csv(input_path, sep=";", encoding="latin-1", skiprows=3, low_memory=False)

# Renommer les colonnes pour eviter les doublons
# Colonnes 0-17 : infos commune + participation
# Puis blocs de 7 colonnes par candidat (N Panneau, Sexe, Nom, Prenom, Voix, %Voix/Ins, %Voix/Exp)
cols = list(df.columns)
print(f"Nombre de lignes : {len(df)}")
print(f"Nombre de colonnes : {len(cols)}")

# ---- 2. Extraire les noms des candidats depuis la premiere ligne de donnees ----
# Chaque candidat occupe 7 colonnes a partir de la colonne 18
candidats = []
for i in range(18, len(cols), 7):
    if i + 3 < len(cols):
        nom = str(df.iloc[0, i + 2])   # colonne "Nom"
        prenom = str(df.iloc[0, i + 3]) # colonne "Prenom"
        candidats.append(f"{nom}_{prenom}")

print(f"\nCandidats detectes ({len(candidats)}) : {candidats}")

# ---- 3. Construire un code commune INSEE complet ----
# La colonne "Code du departement" peut etre sur 1 ou 2 chiffres
# La colonne "Code de la commune" peut etre sur 1 a 3 chiffres
# On combine les deux pour avoir le code INSEE sur 5 caracteres
df["Code du département"] = df["Code du département"].astype(str).str.strip().str.zfill(2)
df["Code de la commune"] = df["Code de la commune"].astype(str).str.strip().str.zfill(3)
df["COM"] = df["Code du département"] + df["Code de la commune"]

print(f"\n[OK] Code COM construit (dep + commune)")
print(f"Exemples : {df['COM'].head(10).tolist()}")

# ---- 4. Filtre geographique : Grand Est uniquement ----
departements_grand_est = ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"]

df_grand_est = df[df["Code du département"].isin(departements_grand_est)].copy()

print(f"\n=== Filtre Grand Est ===")
print(f"Lignes avant filtre : {len(df)}")
print(f"Lignes apres filtre (Grand Est) : {len(df_grand_est)}")
print(f"Lignes supprimees : {len(df) - len(df_grand_est)}")

# ---- 5. Extraire les votes par candidat ----
# Pour chaque candidat, on prend la colonne "% Voix/Exp" (pourcentage des voix exprimees)
# C'est l'indicateur le plus pertinent pour la prediction
result = df_grand_est[["COM", "Libellé de la commune"]].copy()
result = result.rename(columns={"Libellé de la commune": "Commune"})

# Conversion des colonnes de participation en numerique
for col_name in ["Inscrits", "Abstentions", "Votants", "Exprimés"]:
    if col_name in df_grand_est.columns:
        result[col_name] = pd.to_numeric(
            df_grand_est[col_name].astype(str).str.replace(",", "."), errors="coerce"
        )

# Taux d'abstention
result["Taux_Abstention"] = pd.to_numeric(
    df_grand_est["% Abs/Ins"].astype(str).str.replace(",", "."), errors="coerce"
)

# Pour chaque candidat, extraire son % des voix exprimees
for idx, candidat in enumerate(candidats):
    col_voix_exp = 18 + (idx * 7) + 6  # colonne "% Voix/Exp" pour ce candidat
    if col_voix_exp < len(cols):
        result[candidat] = pd.to_numeric(
            df_grand_est.iloc[:, col_voix_exp].astype(str).str.replace(",", "."),
            errors="coerce"
        )

print(f"\n[OK] Colonnes construites : {list(result.columns)}")

# ---- 6. Suppression des valeurs manquantes ----
nb_avant = len(result)
result = result.dropna()
nb_apres = len(result)

print(f"\n=== Suppression des NaN ===")
print(f"Lignes avant dropna : {nb_avant}")
print(f"Lignes apres dropna : {nb_apres}")
print(f"Lignes supprimees : {nb_avant - nb_apres}")

# ---- 7. Export du fichier nettoye ----
result.to_csv(output_path, sep=";", index=False, encoding="utf-8")

print(f"\n{'='*50}")
print(f"Fichier nettoye exporte : {output_path}")
print(f"   Separateur : ;")
print(f"   Encodage : utf-8")
print(f"   Nombre de lignes : {len(result)}")
print(f"   Colonnes : {list(result.columns)}")
print(f"\nApercu du resultat final :")
print(result.head(10))
