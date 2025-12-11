"""
Service de filtrage et détection de styles d'histoires
Utilise LM Studio pour analyser les prompts et détecter les styles
"""
import requests


class StyleFilterService:
    """Service de détection de styles d'histoires"""

    # Styles disponibles et leurs mots-clés
    AVAILABLE_STYLES = {
        "fairytales": "magic, princesses, dragons, castles, witches, enchanted worlds",
        "adventure": "journeys, quests, exploration, treasure hunts, discoveries, excitement",
        "fiction": "imaginative stories, fantasy worlds, mythical creatures, legends",
        "animals": "animal characters, pets, wildlife with human-like qualities",
        "science-fiction": "future, space, aliens, robots, technology, time travel",
        "detective": "mysteries, puzzles, investigations, clues, secrets, solving cases",
        "nature": "environment, forests, seasons, plants, ecological themes, outdoor settings",
        "other": "anything that doesn't fit the above categories"
    }

    def __init__(self, base_url="http://127.0.0.1:1234", model="qwen/qwen3-8b"):
        """
        Initialise le service de filtrage

        Args:
            base_url: URL du serveur LM Studio
            model: Nom du modèle à utiliser
        """
        self.base_url = base_url
        self.model = model
        self.chat_endpoint = f"{base_url}/v1/chat/completions"

    def _build_style_detection_prompt(self, user_prompt):
        """
        Construit le prompt système pour la détection de styles

        Args:
            user_prompt: Prompt de l'utilisateur à analyser

        Returns:
            list: Messages pour l'API chat
        """
        # Description des styles
        styles_description = "\n".join([
            f"- {style}: {keywords}"
            for style, keywords in self.AVAILABLE_STYLES.items()
        ])

        system_content = (
            "You are an API. Your response must be exactly 2 style names from this list separated by a comma.\n"
            f"Available styles:\n{styles_description}\n\n"
            "CRITICAL: Your response must contain ONLY the 2 style names, nothing else.\n"
            "No prefixes, no suffixes, no explanations, no thinking, no tags, no examples.\n\n"
            "Correct: fairytales,adventure\n"
            "Incorrect: <think>fairytales,adventure</think>\n"
            "Incorrect: I think this is fairytales,adventure\n"
            "Incorrect: The styles are: fairytales,adventure\n\n"
            "Order by priority: most relevant first\n"
            "Your response should look like this exactly: style1,style2\n"
            "NEVER give your comments, ONLY the chosen styles"
        )

        user_content = f"Classify this story request: '{user_prompt}'"

        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content}
        ]

    def detect_styles(self, user_prompt):
        """
        Détecte les styles dominants d'une histoire à partir du prompt

        Args:
            user_prompt: Prompt de l'utilisateur

        Returns:
            list: Liste de 2 styles détectés (ex: ['fairytales', 'adventure'])
        """
        messages = self._build_style_detection_prompt(user_prompt)

        try:
            response = requests.post(
                self.chat_endpoint,
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.1,  # Basse température pour des réponses cohérentes
                    "max_tokens": 200
                },
                timeout=30
            )

            if response.status_code == 200:
                llm_response = response.json()["choices"][0]["message"]["content"]

                # Nettoyer la réponse
                llm_response = llm_response.strip()

                print(f"🎨 Styles détectés: {llm_response}")

                # Parser la réponse (format: "style1,style2")
                if "," in llm_response:
                    detected_styles = [style.strip() for style in llm_response.split(",")]
                else:
                    # Si un seul style ou format inattendu
                    detected_styles = [llm_response]

                # Valider que les styles sont dans la liste
                valid_styles = [
                    style for style in detected_styles
                    if style in self.AVAILABLE_STYLES
                ]

                # Si aucun style valide, retourner "other"
                if not valid_styles:
                    return ["other", "fiction"]

                # Si un seul style valide, ajouter "fiction" comme second
                if len(valid_styles) == 1:
                    valid_styles.append("fiction")

                return valid_styles[:2]  # Retourner au maximum 2 styles

            else:
                print(f"ERROR: Erreur HTTP {response.status_code}: {response.text}")
                return ["other", "fiction"]

        except requests.exceptions.Timeout:
            print("WARNING: Timeout lors de la détection de styles")
            return ["other", "fiction"]

        except Exception as e:
            print(f"ERROR: Erreur lors de la détection de styles: {e}")
            return ["other", "fiction"]

    def get_style_description(self, style_name):
        """
        Récupère la description d'un style

        Args:
            style_name: Nom du style

        Returns:
            str: Description du style
        """
        return self.AVAILABLE_STYLES.get(style_name, "Unknown style")

    def get_all_styles(self):
        """
        Retourne tous les styles disponibles

        Returns:
            dict: Dictionnaire {style: description}
        """
        return self.AVAILABLE_STYLES.copy()


# Instance globale du service (singleton)
style_filter = StyleFilterService()
