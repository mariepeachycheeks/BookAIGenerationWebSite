from app import db
from datetime import datetime

class VoiceRecording(db.Model):
    """Modèle représentant un enregistrement de voix dans la base de données"""

    __tablename__ = 'voice_recordings'

    # Colonnes de la table
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)  # Nom personnalisé par l'utilisateur
    filename = db.Column(db.String(255), nullable=False)  # Nom du fichier audio
    file_path = db.Column(db.String(500), nullable=False)  # Chemin complet du fichier
    duration = db.Column(db.Float, nullable=True)  # Durée en secondes
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_default = db.Column(db.Boolean, default=False)  # Voix par défaut de l'utilisateur

    def __repr__(self):
        return f'<VoiceRecording {self.name} (User: {self.user_id})>'
