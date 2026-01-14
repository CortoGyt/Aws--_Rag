import pandas as pd

# 🔹 Chemin du fichier texte brut
input_file = "games2.txt"       # fichier texte brut
output_file = "video_games.csv"  # CSV final

# 🔹 Lire toutes les lignes du fichier
with open(input_file, "r", encoding="utf-8") as f:
    lines = f.readlines()

# 🔹 Nettoyer les lignes et séparer sur ';'
data = []
for line in lines:
    line = line.strip()
    if line:  # ignore les lignes vides
        columns = [col.strip() for col in line.split(";")]
        data.append(columns)

# 🔹 Vérifier que le fichier contient au moins une ligne pour le header
if len(data) < 2:
    raise ValueError("Le fichier texte doit contenir au moins une ligne de header et une ligne de données.")

# 🔹 Première ligne = headers
headers = data[0]
rows = data[1:]

# 🔹 Créer le DataFrame
df = pd.DataFrame(rows, columns=headers)

# 🔹 Exporter en CSV propre
df.to_csv(output_file, sep=";", index=False, encoding="utf-8")

print(f"CSV généré avec succès : {output_file}")
