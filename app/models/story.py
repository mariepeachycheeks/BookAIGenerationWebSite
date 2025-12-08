from app import db
from datetime import datetime

class Story(db.Model):
    """Modèle représentant une histoire/demande d'utilisateur"""

    __tablename__ = 'stories'

    # Colonnes de la table
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)  # Le prompt de l'utilisateur
    ai_response = db.Column(db.Text)  # La réponse générée par l'IA
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relation avec l'utilisateur (clé étrangère)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Paramètres de génération (ajoutés depuis Nadia's version)
    age = db.Column(db.String(10), nullable=True)  # Âge cible (ex: "8", "8-10")
    language = db.Column(db.String(10), nullable=True, default='fr')  # Langue (fr, en, es)
    nb_pages = db.Column(db.Integer, nullable=True)  # Nombre de pages
    detected_styles = db.Column(db.String(200), nullable=True)  # Styles détectés (CSV)
    chosen_voice_id = db.Column(db.Integer, db.ForeignKey('voice_recordings.id'), nullable=True)
    # Relation inverse : story.user donne l'utilisateur qui a créé cette story
    # Défini dans User avec backref='stories'

    def __repr__(self):
        return f'<Story {self.id}: {self.text[:30]}...>'

    def to_dict(self):
        """Convertit le modèle en dictionnaire (utile pour JSON)"""
        return {
            'id': self.id,
            'text': self.text,
            'ai_response': self.ai_response,
            'timestamp': self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            'user_id': self.user_id
        }
