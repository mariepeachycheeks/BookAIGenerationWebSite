from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Story
from app.services.lm_studio_client import lm_client

bp = Blueprint('main', __name__)

@bp.route('/', methods=['GET', 'POST'])
@login_required  # Authentification requise
def home():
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

            # Récupérer les styles détectés
            detected_styles = getattr(lm_client, 'last_detected_styles', [])
            styles_str = ', '.join(detected_styles) if detected_styles else None

            # Créer une nouvelle story liée à l'utilisateur connecté
            new_story = Story(
                text=prompt,
                ai_response=ai_response,
                user_id=current_user.id,  # Lier à l'utilisateur connecté
                age=age if age else None,
                language=language,
                nb_pages=int(pages) if pages else 10,
                detected_styles=styles_str  # Sauvegarder les styles détectés
            )

            db.session.add(new_story)
            db.session.commit()

            flash('Histoire générée avec succès !', 'success')

            # Redirection vers le format livre (story.html)
            return redirect(url_for('stories.view_story', story_id=new_story.id))
        else:
            flash('Veuillez entrer un prompt', 'error')

    return render_template('index.html', user=current_user)
