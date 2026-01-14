from rag.rag import rag_answer

def game_recommendation_tool(user_question: str, parent_span=None) -> str:
    return rag_answer(user_question, parent_span)
