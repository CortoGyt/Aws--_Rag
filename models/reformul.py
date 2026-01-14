"""Reformulation et amélioration des réponses - Meta-Llama-3.1-8B-Instruct"""

from llm.guardrail_llm import call_llm_guardrail


def reformat_answer(question: str, raw_answer: str, parent_span=None) -> str:
    """Reformatage et amélioration de la réponse"""
    try:
        prompt = f"""Améliore et reformate cette réponse pour la rendre plus claire et structurée.
Garde le contenu original mais améliore la présentation.
Propose des recommandations argumentées.
Pour chaque recommandation, inclut une phrase explicative sur ton choix.

Question: {question}

Réponse originale:
{raw_answer}

Réponse améliorée:"""

        response = call_llm_guardrail(
            system_prompt="Tu es un expert en reformatage et amélioration de contenu. Réponds en français de manière claire et structurée.",
            user_prompt=prompt,
            parent_span=parent_span,
        )
        
        return response if response else raw_answer
        
    except Exception as e:
        print(f"[ERROR] Erreur dans reformat_answer: {e}")
        return raw_answer
