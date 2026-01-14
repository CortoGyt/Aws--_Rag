from config import langfuse
from data.chroma_client import populate_chroma
from tools.tool_manager import call_llm_with_tool
from guardrails.guardrail_output import validate_output

# Testing purpose
ENABLE_GUARDRAIL_OUTPUT = True

if __name__ == "__main__":
    populate_chroma()

    print("Votre question ? (tapez 'quit' pour quitter)\n")

    while True:
        user_question = input("Vous: ")
        if user_question.lower() in ["quit", "exit"]:
            print("Au revoir !")
            break

        # Root trace
        trace = langfuse.start_span(
            name="ChatBox", input=user_question
        )
        try:
            # Détection de tool + raw answer
            raw_answer = call_llm_with_tool(user_question, trace)

            # Guardrail sortie
            if ENABLE_GUARDRAIL_OUTPUT:
                final_answer = validate_output(
                    user_question=user_question,
                    assistant_answer=raw_answer,
                    parent_trace=trace
                )
            else:
                final_answer = raw_answer

            trace.update(output=final_answer)
            print("\nAssistant:", final_answer, "\n")

        except Exception as e:
            trace.update(status="error", output=str(e))
            raise

        finally:
            trace.end()
            # Flush après que toutes les spans enfants soient fermées
            langfuse.flush()
