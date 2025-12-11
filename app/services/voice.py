try:
    import torch
    from TTS.api import TTS as TTSModel
    TTS_AVAILABLE = True

    original_load = torch.load
    def patched_load(*args, **kwargs):
        kwargs['weights_only'] = False
        return original_load(*args, **kwargs)

    torch.load = patched_load
except ImportError:
    TTS_AVAILABLE = False
    TTSModel = None
    print("WARNING: TTS module not available in voice.py")

from datetime import datetime

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    AudioSegment = None
    print("WARNING: pydub not available")

def change_format_to_wav (audioname):
    if not PYDUB_AVAILABLE:
        print("WARNING: pydub not available, cannot convert audio format")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    sound = AudioSegment.from_file(audioname, format="m4a")
    output_file = f"voices_input/voices_input{timestamp}.wav"
    sound.export(output_file, format="wav")
    return output_file

#tts = TTSModel("tts_models/multilingual/multi-dataset/xtts_v2" )


def generate_audio (text="test text to be transitioned to audio", output_file = "static/output_audio",tts=None, voice = 'voices_input/voices_input20251002_122401.wav' ):
    if not TTS_AVAILABLE:
        print("WARNING: TTS not available, skipping audio generation")
        return None

    if tts is None:
        tts = TTSModel("tts_models/multilingual/multi-dataset/your_tts")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if output_file == "static/output_audio":
        output_file = f"static/output_audio/output_{timestamp}.wav"
    tts.tts_to_file(
            text=text,
            language="en",
            speaker_wav=voice,
            file_path=output_file
        )
    return "static/output_audio/output.wav"

#audioMariia = change_format_to_wav("voices_input/Nowe nagranie 47.m4a")
#generate_audio(tts,"hi boobichka, it is your baby, have a nice day", audioMariia)
#generate_audio("Masha is the best and Karina is most creative lova love kisses", "/Users/mariyavashchenko/Desktop/ProjetL3/fairytailes/voices_input/voices_input20251002_122848.wav")
