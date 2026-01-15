"""LLM pour le guardrail de sortie - Meta-Llama-3.1-8B-Instruct"""

from config import hf_client


def call_llm_guardrail(system_prompt, user_prompt, parent_span=None):
    """Appel au modèle Llama pour le guardrail de sortie"""
    try:
        completion = hf_client.chat.completions.create(
            model="meta-llama/Meta-Llama-3.1-8B-Instruct",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        output = completion.choices[0].message["content"]
        
        # Debug logging
        if not output or output.strip() == "":
            print(f"[ERREUR] Réponse vide du guardrail LLM")
            return '{"valid": false, "issues": ["Erreur du modèle: réponse vide"], "corrected_answer": null}'
        
        return output
    except Exception as e:
        print(f"[ERREUR] Appel au guardrail LLM échoué: {e}")
        return '{"valid": false, "issues": ["Erreur du modèle: ' + str(e) + '"], "corrected_answer": null}'
