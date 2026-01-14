import pandas as pd

def load_txt_file(file_path):
    """Charge un fichier TXT et retourne une liste de tuples (texte, metadata, id)"""
    entries = []
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    header = [h.strip() for h in lines[0].split(";")]
    data_lines = lines[1:]

    for i, line in enumerate(data_lines):
        cols = [c.strip() for c in line.split(";")]
        if len(cols) != len(header):
            continue  # Ignorer les lignes mal formées
        metadata = dict(zip(header, cols))
        text = (
            f"{metadata['game_name']} est un jeu de type {metadata['style']}. "
            f"Catégorie: {metadata['category']}. "
            f"Durée: {metadata['run_length']}. "
            f"Exécution: {metadata['execution']}, "
            f"RNG: {metadata['rng']}, glitch: {metadata['glitch']}."
        )
        doc_id = f"{metadata['game_name']}_txt_{i}"
        entries.append((text, metadata, doc_id))
    return entries


def load_csv_file(file_path):
    """Charge un fichier CSV et retourne une liste de tuples (texte, metadata, id)"""
    entries = []
    df = pd.read_csv(file_path)
    for i, row in df.iterrows():
        metadata = {
            "game_name": row.get("game_name", f"game_{i}"),
            "style": row.get("style", "inconnu"),
            "category": row.get("category", "inconnu"),
            "run_length": row.get("run_length", "inconnu"),
            "execution": row.get("execution", "inconnu"),
            "rng": row.get("rng", "inconnu"),
            "glitch": row.get("glitch", "inconnu"),
        }
        text = (
            f"{metadata['game_name']} est un jeu de type {metadata['style']}. "
            f"Catégorie: {metadata['category']}. "
            f"Durée: {metadata['run_length']}. "
            f"Exécution: {metadata['execution']}, "
            f"RNG: {metadata['rng']}, glitch: {metadata['glitch']}."
        )
        doc_id = f"{metadata['game_name']}_csv_{i}"
        entries.append((text, metadata, doc_id))
    return entries

