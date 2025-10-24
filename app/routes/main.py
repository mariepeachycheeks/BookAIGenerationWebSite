from flask import Blueprint, render_template, request, redirect, url_for, session
from app import db
from app.models import Story
from app.services.lm_studio_client import lm_client

bp = Blueprint('main', __name__)

@bp.route('/', methods=['GET', 'POST'])
def home():
    if "user" not in session:
        return render_template('auth/login.html')

    if request.method == 'POST':
        prompt = request.form.get('prompt', '').strip()
        if prompt:
            # Générer la réponse de l'IA
            ai_response = lm_client.generate_response(prompt)

            # Créer une nouvelle story dans la base de données
            new_story = Story(
                text=prompt,
                ai_response=ai_response,
                user_id=None  # TODO: Lier à l'utilisateur connecté quand l'auth sera complète
            )
            print("hereee")
            db.session.add(new_story)
            db.session.commit()

            return redirect(url_for('stories.show_demande', demande_id=new_story.id))

    return render_template('index.html')
