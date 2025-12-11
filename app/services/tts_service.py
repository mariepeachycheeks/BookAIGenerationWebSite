"""
Service de synthèse vocale (Text-to-Speech)
Utilise Coqui TTS pour générer de l'audio à partir de texte
"""
import os
from datetime import datetime
from flask import url_for

# Imports optionnels pour TTS
try:
    import torch
    from TTS.api import TTS as TTSModel
    from pydub import AudioSegment
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    torch = None
    TTSModel = None
    AudioSegment = None


# Patch pour éviter l'erreur weights_only
if TTS_AVAILABLE and torch:
    try:
        original_load = torch.load
        def patched_load(*args, **kwargs):
            kwargs['weights_only'] = False
            return original_load(*args, **kwargs)
        torch.load = patched_load
    except:
        pass


class TTSService:
    """Service de génération audio pour les histoires"""

    def __init__(self, model_name="tts_models/multilingual/multi-dataset/your_tts"):
        """
        Initialise le service TTS

        Args:
            model_name: Nom du modèle TTS à utiliser
        """
        self.model_name = model_name
        self.tts = None

        if not TTS_AVAILABLE:
            print("WARNING: Service TTS désactivé (bibliothèque TTS non installée)")

    def _get_tts(self):
        """Charge le modèle TTS (lazy loading)"""
        if not TTS_AVAILABLE:
            raise RuntimeError("TTS non disponible. Installez avec: pip install TTS")

        if self.tts is None:
            print(f"LOADING: Chargement du modèle TTS: {self.model_name}")
            self.tts = TTSModel(self.model_name)
        return self.tts

    def change_format_to_wav(self, audio_file):
        """
        Convertit un fichier audio (m4a, mp3, etc.) en WAV

        Args:
            audio_file: Chemin vers le fichier audio source

        Returns:
            str: Chemin vers le fichier WAV converti
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Détecter le format du fichier
        file_format = audio_file.split('.')[-1].lower()

        sound = AudioSegment.from_file(audio_file, format=file_format)
        output_file = f"app/static/voices_input/voice_{timestamp}.wav"

        # Créer le dossier si nécessaire
        os.makedirs(os.path.dirname(output_file), exist_ok=True)

        sound.export(output_file, format="wav")
        return output_file

    def generate_audio(self, text, output_file=None, language="en",
                      speaker_wav=None):
        """
        Génère un fichier audio à partir de texte

        Args:
            text: Texte à convertir en audio
            output_file: Chemin du fichier de sortie (optionnel)
            language: Langue du texte ("en", "fr", etc.)
            speaker_wav: Chemin vers un échantillon de voix pour le clonage (optionnel)

        Returns:
            str: Chemin vers le fichier audio généré
        """
        if not TTS_AVAILABLE:
            raise RuntimeError("TTS non disponible. Installez avec: pip install TTS")

        tts = self._get_tts()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Définir le fichier de sortie
        if output_file is None:
            output_dir = "app/static/output_audio"
            os.makedirs(output_dir, exist_ok=True)
            output_file = f"{output_dir}/output_{timestamp}.wav"
        else:
            # Créer le dossier parent si nécessaire
            os.makedirs(os.path.dirname(output_file), exist_ok=True)

        # Générer l'audio
        try:
            if speaker_wav and os.path.exists(speaker_wav):
                # Avec clonage de voix
                tts.tts_to_file(
                    text=text,
                    language=language,
                    speaker_wav=speaker_wav,
                    file_path=output_file
                )
            else:
                # Sans clonage de voix (voix par défaut)
                tts.tts_to_file(
                    text=text,
                    language=language,
                    file_path=output_file
                )

            print(f"SUCCESS: Audio généré: {output_file}")
            return output_file

        except Exception as e:
            print(f"ERROR: Erreur lors de la génération audio: {e}")
            raise

    def generate_story_audio(self, story_id, pages_text, language="en",
                            speaker_wav=None):
        """
        Génère l'audio pour toutes les pages d'une histoire

        Args:
            story_id: ID de l'histoire
            pages_text: Liste de dictionnaires {page: int, text: str}
            language: Langue du texte
            speaker_wav: Échantillon de voix pour le clonage

        Returns:
            list: Liste des chemins vers les fichiers audio générés
        """
        if not TTS_AVAILABLE:
            raise RuntimeError("TTS non disponible")

        output_dir = f"app/static/output_audio/story_{story_id}"
        os.makedirs(output_dir, exist_ok=True)

        audio_files = []
        tts = self._get_tts()

        for page_data in pages_text:
            page_num = page_data['page']
            text = page_data['text']

            output_file = f"{output_dir}/page_{page_num}.wav"
             #for page in story:    
            page_data['audio_url'] = url_for('static', filename = f"/output_audio/story_{story_id}/page_{page_num}.wav")
            #print(page['page'], page['audio_url'])


            try:
                self.generate_audio(
                    text=text,
                    output_file=output_file,
                    language=language,
                    speaker_wav=speaker_wav
                )
                audio_files.append({
                    'page': page_num,
                    'audio_path': output_file
                })
            except Exception as e:
                print(f"WARNING: Erreur page {page_num}: {e}")
                audio_files.append({
                    'page': page_num,
                    'audio_path': None,
                    'error': str(e)
                })

        return audio_files


# Instance globale du service (singleton)
tts_service = TTSService()
