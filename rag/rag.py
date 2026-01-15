from data.chroma_client import collection
from models.embeddings import embedding_fn
from models.reranker import rerank_with_jina
from llm.reformul_llm import call_llm_reformul
from llm.llama import call_llm_llama, SYSTEM_PROMPT
from config import langfuse


def rag_answer(user_question, parent_span=None, n_results=50, rerank_k=5):
    try:
        # --- Retrieval span ---
        if parent_span:
            retrieval_span = parent_span.start_span(
                name="retrieval", input={"query": user_question, "n_results": n_results}
            )
        else:
            retrieval_span = langfuse.start_span(
                name="retrieval", input={"query": user_question, "n_results": n_results}
            )

        results = collection.query(
            query_embeddings=[embedding_fn([user_question])[0]], n_results=n_results
        )

        retrieved_docs = [
            f"{doc} | style: {meta['style']} | difficulté: {meta['execution']} | rng: {meta['rng']}"
            for doc, meta in zip(results["documents"][0], results["metadatas"][0])
        ]

        retrieval_span.update(output={"retrieved_count": len(retrieved_docs)})
        retrieval_span.end()

        # --- Reranking span (avec smol_llm) ---
        if parent_span:
            rerank_span = parent_span.start_span(
                name="reranking",
                input={"query": user_question, "documents_count": len(retrieved_docs)},
            )
        else:
            rerank_span = None

        print(f"[DEBUG] Début reranking avec {len(retrieved_docs)} documents")
        top_docs = rerank_with_jina(
            user_question, retrieved_docs, top_k=rerank_k, parent_span=rerank_span
        )
        print(f"[DEBUG] Reranking terminé: {len(top_docs)} documents sélectionnés")

        if rerank_span:
            rerank_span.update(output={"reranked_count": len(top_docs)})
            rerank_span.end()

        # --- LLM call (génération de réponse) ---
        context = "\n".join(f"- {doc}" for doc in top_docs)
        user_prompt = f"""
Contexte :
{context}

Question :
{user_question}

Réponds en français.
"""

        raw_answer = call_llm_llama(
            system_prompt=SYSTEM_PROMPT, user_prompt=user_prompt, parent_span=parent_span
        )
        print(f"[DEBUG] Réponse LLM générée, longueur: {len(raw_answer)}")

        # --- Reformulation span (avec Llama) ---
        if parent_span:
            reformat_span = parent_span.start_span(
                name="reformulation",
                input={"raw_answer": raw_answer[:100]},  # Preview
            )
        else:
            reformat_span = None

        print(f"[DEBUG] Début reformulation")
        # Post-processing simple (pas de LLM)
        reformatted_answer = call_llm_reformul(
            system_prompt="",  # Non utilisé
            user_prompt=f"Réponse originale:\n{raw_answer}",
            parent_span=reformat_span
        )
        print(f"[DEBUG] Reformulation terminée, longueur: {len(reformatted_answer)}")

        if reformat_span:
            reformat_span.update(output={"reformatted": True})
            reformat_span.end()
        
        return reformatted_answer
        
    except Exception as e:
        print(f"[ERROR] Erreur dans rag_answer: {e}")
        import traceback
        traceback.print_exc()
        raise
