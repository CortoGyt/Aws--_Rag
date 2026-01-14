from llm.llama import call_llm_llama, SYSTEM_PROMPT
from config import langfuse
from tools.antananarivo import antananarivo_time_tool
from tools.game_recommendation import game_recommendation_tool

TOOLS = {
    "game_recommendation": game_recommendation_tool,
    "antananarivo_time": antananarivo_time_tool,
}

def call_llm_with_tool(user_input: str, trace):
    user_lower = user_input.lower()

    if "heure" in user_lower or "antananarivo" in user_lower:
        span = trace.start_span(
            name="tool_antananarivo",
            input=user_input
        )
        result = antananarivo_time_tool(user_input, parent_span=span)
        span.update(output=result)
        span.end()
        return result

    if any(w in user_lower for w in ["jeu", "jeux", "recommande", "speedrun", "mario"]):
        span = trace.start_span(
            name="tool_game_recommendation",
            input=user_input
        )
        result = game_recommendation_tool(user_input, span)
        span.update(output="RAG exécuté")
        span.end()
        return result

    span = trace.start_span(
        name="llm_direct_call",
        input=user_input
    )
    result = call_llm_llama(system_prompt=SYSTEM_PROMPT, user_prompt=user_input, parent_span=span)
    span.update(output=result)
    span.end()
    return result