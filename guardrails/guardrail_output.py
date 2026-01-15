import json
import re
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
        
        print(f"[DEBUG] Réponse brute guardrail (len={len(raw)}): '{raw}'")
        
        # Debug logging
        if not raw or raw.strip() == "":
            print(f"[ERREUR] Réponse brute vide du guardrail")
            if guard_span:
                guard_span.update(status="error", output="Réponse vide du guardrail")
            return assistant_answer
        
        # Essayer d'extraire le JSON si du texte l'entoure
        json_match = re.search(r'\{.*\}', raw, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            print(f"[DEBUG] JSON extrait: {json_str[:200]}...")
            data = json.loads(json_str)
        else:
            print(f"[ERREUR] Aucun JSON trouvé dans la réponse: {raw}")
            if guard_span:
                guard_span.update(status="error", output=f"Pas de JSON dans la réponse: {raw[:100]}")
            return assistant_answer

        if data.get("valid") is True:
            result = assistant_answer
        elif data.get("corrected_answer"):
            result = data["corrected_answer"]
        else:
            # Même si le guardrail signale des problèmes, on retourne la réponse
            # (plutôt que de dire "je ne suis pas certain")
            print(f"[AVERTISSEMENT] Guardrail a trouvé des problèmes mais pas de correction proposée")
            result = assistant_answer

        if guard_span:
            guard_span.update(
                output={"valid": data.get("valid"), "issues": data.get("issues")}
            )

        return result

    except json.JSONDecodeError as e:
        print(f"[ERREUR] JSON invalide du guardrail: {e}")
        print(f"[DEBUG] Contenu brut: {raw[:500]}")
        if guard_span:
            guard_span.update(status="error", output=f"JSON invalide: {str(e)}")
        return assistant_answer
    except Exception as e:
        print(f"[ERREUR] Exception guardrail: {e}")
        if guard_span:
            guard_span.update(status="error", output=str(e))
        return assistant_answer

    finally:
        if guard_span:
            guard_span.end()
