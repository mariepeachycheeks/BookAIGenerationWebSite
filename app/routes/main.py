from flask import Blueprint, render_template, request, redirect, url_for, session
from app import db
from app.models import Story
from app.services.lm_studio_client import lm_client

bp = Blueprint('main', __name__)

@bp.route('/', methods=['GET', 'POST'])
def home():
    # Temporairement désactivé - TODO: Réactiver l'authentification
    # if "user" not in session:
    #     return render_template('auth/login.html')

    if request.method == 'POST':
        # Récupérer tous les paramètres du formulaire
        prompt = request.form.get('prompt', '').strip()
        age = request.form.get('age', '').strip()
        language = request.form.get('language', 'fr').strip()
        pages = request.form.get('pages', '10').strip()

        if prompt:
            # Générer la réponse avec le système de Nadia
            ai_response = lm_client.generate_response(
                prompt_text=prompt,
                age=int(age) if age else None,
                lang=language,
                pages=int(pages) if pages else 10
            )

            # Créer une nouvelle story dans la base de données
            new_story = Story(
                text=prompt,
                ai_response=ai_response,
                user_id=None,  # TODO: Lier à l'utilisateur connecté
                age=age if age else None,
                language=language,
                nb_pages=int(pages) if pages else 10
            )

            db.session.add(new_story)
            db.session.commit()

            # Redirection vers le format livre (story.html)
            return redirect(url_for('stories.view_story', story_id=new_story.id))

    return render_template('index.html')
