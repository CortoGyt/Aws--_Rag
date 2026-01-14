"""LLM pour le guardrail de sortie - Meta-Llama-3.1-8B-Instruct"""

from config import hf_client


def call_llm_guardrail(system_prompt, user_prompt, parent_span=None):
    """Appel au modèle Llama pour le guardrail de sortie"""
    completion = hf_client.chat.completions.create(
        model="meta-llama/Meta-Llama-3.1-8B-Instruct",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    output = completion.choices[0].message["content"]
    return output
