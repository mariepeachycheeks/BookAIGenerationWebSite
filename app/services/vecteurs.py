import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


# from sentence_transformers import SentenceTransformer


from app.services.style_descrip import STYLES_WITH_DESCRIPTIONS

import os

# Force CPU usage to prevent GPU memory issues
os.environ['PYTORCH_MPS_DISABLE'] = '1'  # Disable MPS for Apple Silicon
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Disable CUDA


class StyleVec:
    def __init__(self):
        # self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.model = None 
        self.style_vec= {}
        self.style_descriptions = STYLES_WITH_DESCRIPTIONS

    def _load_model(self):
        """Load the model only when needed"""
        if self.model is None:
            from sentence_transformers import SentenceTransformer
            # Load on CPU with smaller model
            self.model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
        return self.model

    def initial_style_vec(self):
        model = self._load_model()
        descriptions = list(self.style_descriptions.values())
        # vecteurs = self.model.encode(descriptions)
        vecteurs = model.encode(descriptions)

        for i, (style_id, description) in enumerate(self.style_descriptions.items()):
            self.style_vec[style_id] = vecteurs[i]

    def chercher_style(self, user_prompt, top_k=2):
        try:
            model = self._load_model()
            if not self.style_vec:
                self.initial_style_vec()

            prompt_vec = model.encode([user_prompt])
            print(f"DEBUG: prompt_vec shape = {prompt_vec.shape}")

            styles_proches = {}
            for style_id, style_vec in self.style_vec.items():
                print(f"DEBUG: style_vec shape = {style_vec.shape}")
                reshaped_vec = style_vec.reshape(1, -1)
                print(f"DEBUG: reshaped_vec shape = {reshaped_vec.shape}")
                proche = cosine_similarity(prompt_vec, reshaped_vec)[0][0]
                styles_proches[style_id] = proche


            styles_proches_tries = sorted(styles_proches.items(),
                            key=lambda x: x[1],
                            reverse=True)[:top_k]

            return [style_id for style_id, score in styles_proches_tries]
        except Exception as e:
            print(f"ERREUR dans chercher_style: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            # Retourner des styles par défaut en cas d'erreur
            return [1, 2]  # fairy tale et adventure par défaut