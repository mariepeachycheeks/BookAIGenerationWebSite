import os

class Config:
    """Configuration de base pour l'application"""

    # Clé secrète pour les sessions (IMPORTANT: Changez ceci en production!)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'votre-cle-secrete-tres-securisee-123'

    # Configuration de la base de données SQLite
    # La base de données sera créée dans le dossier 'instance'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'instance', 'fairytales.db')

    # Désactive le système de suivi des modifications de SQLAlchemy (économise de la mémoire)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Configuration optionnelle pour afficher les requêtes SQL dans la console (utile pour le debug)
    SQLALCHEMY_ECHO = True  # Mettre à False en production
