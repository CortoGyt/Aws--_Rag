"""Reformulation légère et rapide - Sans appel LLM (post-processing uniquement)"""

import re


def call_llm_reformul(system_prompt, user_prompt, parent_span=None):
    """
    Reformulation ultra-rapide basée sur du post-processing regex.
    Éviite les problèmes d'API et est instantané.
    """
    try:
        # Extraire la réponse du prompt (après "Réponse originale:")
        response_match = re.search(
            r"Réponse originale:\s*(.+?)(?:Réponse améliorée|$)", user_prompt, re.DOTALL
        )
        if not response_match:
            return "Réponse non trouvée"

        response = response_match.group(1).strip()

        # Nettoyage et formatage simple
        # 1. Supprimer les explications texte inutiles
        response = re.sub(
            r"\*\*Explication.*?\*\*.*?(?=\n\n|\n[•\-]|$)",
            "",
            response,
            flags=re.DOTALL,
        )

        # 2. Améliorer le formatage des listes
        response = re.sub(r"^[-•]\s+", "• ", response, flags=re.MULTILINE)

        # 3. Ajouter des espaces entre les recommandations
        response = re.sub(r"(\n•\s+[^\n]+)(\n•)", r"\1\n\2", response)

        # 4. Limiter à un nombre raisonnable de recommandations (5 max)
        lines = response.split("\n")
        game_count = sum(1 for line in lines if line.strip().startswith("•"))
        if game_count > 5:
            # Garder les 5 premiers jeux
            kept_lines = []
            game_counter = 0
            for line in lines:
                if line.strip().startswith("•"):
                    game_counter += 1
                    if game_counter <= 5:
                        kept_lines.append(line)
                else:
                    kept_lines.append(line)
            response = "\n".join(kept_lines).strip()

        # 5. Nettoyer les doublons et les espaces excessifs
        response = re.sub(r"\n{3,}", "\n\n", response)

        print(f"[DEBUG] Réponse reformulée (len={len(response)}): {response[:150]}...")
        return response.strip() if response else "Réponse reformulée complète"

    except Exception as e:
        print(
            f"[ERREUR] Post-processing reformulation échoué: {type(e).__name__}: {str(e)}"
        )
        # Fallback: retourner juste du texte brut
        return (
            user_prompt.split("Réponse originale:")[-1].strip()
            if "Réponse originale:" in user_prompt
            else "Erreur reformulation"
        )
