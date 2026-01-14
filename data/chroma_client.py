import chromadb
from models.embeddings import embedding_fn
from data.loader import load_txt_file, load_csv_file

client = chromadb.Client()
collection = client.get_or_create_collection(name="games")

def populate_chroma():
    if collection.count() > 0:
        return

    all_entries = []
    all_entries.extend(load_txt_file("sources/games.txt"))
    all_entries.extend(load_csv_file("sources/video_games.csv"))

    texts = [text for text, _, _ in all_entries]
    embeddings = embedding_fn(texts)

    for (text, metadata, doc_id), emb in zip(all_entries, embeddings):
        collection.add(
            documents=[text],
            metadatas=[metadata],
            embeddings=[emb],
            ids=[doc_id],
        )

    print(f"Ajout de {len(all_entries)} jeux à Chroma (TXT + CSV).")
