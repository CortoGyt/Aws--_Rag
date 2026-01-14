from sentence_transformers import SentenceTransformer

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def embedding_fn(texts):
    """Retourne les embeddings pour une liste de textes"""
    return embed_model.encode(texts).tolist()
