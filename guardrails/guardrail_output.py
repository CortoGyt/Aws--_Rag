import json
from llm.guardrail_llm import call_llm_guardrail
from guardrails.guardrails_prompt import OUTPUT_GUARD_PROMPT
from config import langfuse


def validate_output(
    user_question: str, assistant_answer: str, parent_trace=None
) -> str:
    # print pour contrôle guardrail sortie
    # print(f"[DEBUG] Guardrail appelé. parent_trace type: {type(parent_trace)}, is None: {parent_trace is None}")

    guard_span = None

    if parent_trace is None:
        print(
            "[ERREUR] parent_trace est None! Les traces du guardrail ne seront pas enregistrées."
        )
    else:
        try:
            guard_span = parent_trace.start_span(
                name="guardrail_output",
                input={"question": user_question, "answer": assistant_answer},
            )
            # print(f"[DEBUG] guard_span créée avec succès: {guard_span}")
            guard_span.update(output={"status": "started"})
        except Exception as e:
            print(f"[ERREUR] Impossible de créer guard_span: {e}")
            guard_span = None

    user_prompt = f"""
QUESTION UTILISATEUR :
{user_question}

RÉPONSE DE L'ASSISTANT :
{assistant_answer}
"""

    try:
        raw = call_llm_guardrail(
            system_prompt=OUTPUT_GUARD_PROMPT,
            user_prompt=user_prompt,
            parent_span=guard_span,
        )

        data = json.loads(raw)

        if data.get("valid") is True:
            result = assistant_answer
        elif data.get("corrected_answer"):
            result = data["corrected_answer"]
        else:
            result = "Je ne suis pas certain de pouvoir répondre correctement."

        if guard_span:
            guard_span.update(
                output={"valid": data.get("valid"), "issues": data.get("issues")}
            )

        return result

    except Exception as e:
        if guard_span:
            guard_span.update(status="error", output=str(e))
        return assistant_answer

    finally:
        if guard_span:
            guard_span.end()
