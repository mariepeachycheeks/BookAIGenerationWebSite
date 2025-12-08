from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    """Modèle représentant un utilisateur dans la base de données"""

    __tablename__ = 'users'

    # Colonnes de la table
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Relation avec les stories : un utilisateur peut avoir plusieurs stories
    # backref='user' permet d'accéder à l'utilisateur depuis une story : story.user
    stories = db.relationship('Story', backref='user', lazy=True, cascade='all, delete-orphan')

    # Relation avec les enregistrements de voix
    voice_recordings = db.relationship('VoiceRecording', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash le mot de passe avant de le stocker"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Vérifie si le mot de passe est correct"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'
