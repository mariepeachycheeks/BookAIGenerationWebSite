#!/usr/bin/env python3
"""Script pour vérifier les versions des bibliothèques"""

try:
    import numpy as np
    print(f"numpy version: {np.__version__}")
except ImportError:
    print("numpy not installed")

try:
    import TTS
    print(f"TTS version: {TTS.__version__}")
except ImportError:
    print("TTS not installed")
except AttributeError:
    print("TTS installed but no version attribute")

try:
    import torch
    print(f"torch version: {torch.__version__}")
except ImportError:
    print("torch not installed")

try:
    from sentence_transformers import SentenceTransformer
    print("sentence-transformers: installed")
except ImportError:
    print("sentence-transformers: not installed")
