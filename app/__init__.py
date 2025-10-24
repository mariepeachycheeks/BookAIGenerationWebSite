from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Initialisation des extensions Flask
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)

    # Charger la configuration
    from app.config import Config
    app.config.from_object(Config)

    # Initialiser les extensions avec l'app
    db.init_app(app)
    login_manager.init_app(app)

    # Configuration de Flask-Login
    login_manager.login_view = 'auth.login'  # Redirige vers login si non authentifié
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'

    # Fonction pour charger un utilisateur
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # Enregistrer les blueprints (routes)
    from app.routes import auth, stories, main
    app.register_blueprint(auth.bp)
    app.register_blueprint(stories.bp)
    app.register_blueprint(main.bp)

    # Créer les tables de la base de données
    with app.app_context():
        db.create_all()

    return app
