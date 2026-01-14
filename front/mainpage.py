import streamlit as st
import time
import os
import sys
# Ajouter le dossier racine du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.tool_manager import call_llm_with_tool
from config import langfuse
from data.chroma_client import populate_chroma

populate_chroma()

st.set_page_config(page_title="RAG + LLM Chat", page_icon="🎮")

st.title("Assistant Speedrun & Jeux Vidéo")

# Initialiser l'historique des messages et les étapes du pipeline
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Bonjour ! Je suis ton assistant speedrun & jeux vidéo. Pose-moi une question pour commencer ! Je peux aussi te dire quelle heure il est à Antananarivo !"}
    ]

if "pipeline_steps" not in st.session_state:
    st.session_state.pipeline_steps = {}


# Afficher les messages précédents
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Fonction machine à écrire
def display_typing_effect(text: str, container=None, delay=0.005):
    if container is None:
        container = st.empty()
    displayed = ""
    for char in text:
        displayed += char
        container.markdown(displayed)
        time.sleep(delay)


# Fonction pour mettre à jour les étapes du pipeline
def update_pipeline_step(step_name, status, details=""):
    """Met à jour l'affichage des étapes du pipeline"""
    st.session_state.pipeline_steps[step_name] = {"status": status, "details": details}


def render_pipeline_steps():
    """Affiche les étapes du pipeline avec des indicateurs"""
    if not st.session_state.pipeline_steps:
        return
    
    st.markdown("### 📊 Progression du pipeline")
    
    steps_order = ["retrieval", "reranking", "llm_call", "reformulation", "guardrail"]
    step_labels = {
        "retrieval": "Retrieval (recherche de documents)",
        "reranking": "Reranking (classement)",
        "llm_call": "LLM (génération de réponse)",
        "reformulation": "Reformulation",
        "guardrail": "Guardrail (validation)"
    }
    
    status_icons = {
        "pending": "⏳",
        "running": "⚙️",
        "done": "✅",
        "error": "❌"
    }
    
    for step in steps_order:
        if step in st.session_state.pipeline_steps:
            step_data = st.session_state.pipeline_steps[step]
            icon = status_icons.get(step_data["status"], "❓")
            label = step_labels.get(step, step)
            
            if step_data["status"] == "running":
                st.markdown(f"{icon} **{label}** (en cours...)")
            elif step_data["status"] == "done":
                st.markdown(f"{icon} **{label}**")
                if step_data.get("details"):
                    st.caption(f"   {step_data['details']}")
            elif step_data["status"] == "error":
                st.markdown(f"{icon} **{label}** - Erreur")
                if step_data.get("details"):
                    st.error(f"   {step_data['details']}")


# Entrée utilisateur
if prompt := st.chat_input("Posez votre question..."):
    # Ajouter le message utilisateur
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Créer la trace racine Langfuse
    trace = langfuse.start_span(
        name="ChatBox",
        input=prompt
    )

    # Conteneur pour le message "réfléchit"
    thinking_container = st.empty()
    thinking_container.markdown("⏳ L'agent réfléchit...")

    # Réinitialiser les étapes pour cette requête
    st.session_state.pipeline_steps = {}

    try:
        # Appel RAG + LLM avec la trace (sans afficher les étapes intermédiaires)
        raw_response = call_llm_with_tool(prompt, trace)

        # Guardrail de sortie
        from guardrails.guardrail_output import validate_output
        final_response = validate_output(
            user_question=prompt,
            assistant_answer=raw_response,
            parent_trace=trace
        )

        response = final_response

        # Mettre à jour la trace avec la réponse finale
        trace.update(output=response)

    except Exception as e:
        response = f"Erreur : {str(e)}"
        trace.update(status="error", output=str(e))

    finally:
        trace.end()
        langfuse.flush()

    # Effacer le message "réfléchit"
    thinking_container.empty()

    # Afficher la réponse finale avec animation
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        container = st.empty()
        display_typing_effect(response, container)
