"""Reranking des documents"""

from sentence_transformers import CrossEncoder

# Local reranker - CrossEncoder pour la qualité
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_documents_local(query, documents, top_k=5, parent_span=None):
    """Reranking local via CrossEncoder"""
    if not documents:
        return []
    
    pairs = [[query, doc] for doc in documents]
    scores = reranker.predict(pairs)
    ranked = sorted(zip(documents, scores), key=lambda x: x[1], reverse=True)
    
    top_ranked = [doc for doc, _ in ranked[:top_k]]
    
    # Log dans Langfuse si une span parent est fournie
    if parent_span:
        parent_span.update(output={
            "reranked_count": len(top_ranked),
            "total_documents": len(documents)
        })
    
    return top_ranked


# Alias pour compatibilité
def rerank_with_jina(query, documents, top_k=5, parent_span=None):
    """Reranking - utilise CrossEncoder local (Jina API non disponible)"""
    return rerank_documents_local(query, documents, top_k, parent_span)


