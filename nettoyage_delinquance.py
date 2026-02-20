import pandas as pd
import os

# Chemins des fichiers
input_path = os.path.join("Dataset 2016", "Délinquance.csv")
output_path = os.path.join("Dataset 2016", "Délinquance_2016.csv")

# Lecture du fichier CSV
# On essaie avec le séparateur ";" (courant pour les CSV français), sinon ","
try:
    df = pd.read_csv(input_path, sep=";", encoding="utf-8")
except Exception:
    df = pd.read_csv(input_path, sep=",", encoding="utf-8")

# Afficher les informations sur le dataset original
print("=== Informations sur le dataset original ===")
print(f"Nombre de lignes : {len(df)}")
print(f"Nombre de colonnes : {len(df.columns)}")
print(f"Colonnes : {list(df.columns)}")
print(f"\nAperçu des premières lignes :")
print(df.head())

# Recherche de la colonne contenant l'année (insensible à la casse)
colonne_annee = None
for col in df.columns:
    if col.strip().lower() in ["annee", "année", "année"]:
        colonne_annee = col
        break

if colonne_annee is None:
    print("\n❌ Erreur : Aucune colonne 'annee' trouvée dans le fichier.")
    print("Colonnes disponibles :", list(df.columns))
    exit(1)

print(f"\n✅ Colonne année détectée : '{colonne_annee}'")
print(f"Valeurs uniques dans '{colonne_annee}' : {sorted(df[colonne_annee].unique())}")

# Filtrage : garder uniquement les lignes où annee == 2016
df_2016 = df[df[colonne_annee] == 2016]

# Si le filtre entier ne marche pas, essayer en string
if len(df_2016) == 0:
    df_2016 = df[df[colonne_annee].astype(str).str.strip() == "2016"]

print(f"\n=== Résultat du nettoyage ===")
print(f"Nombre de lignes conservées (année 2016) : {len(df_2016)}")
print(f"Nombre de lignes supprimées : {len(df) - len(df_2016)}")

# Sauvegarde du fichier nettoyé
df_2016.to_csv(output_path, sep=";", index=False, encoding="utf-8")
print(f"\n💾 Fichier nettoyé sauvegardé : {output_path}")