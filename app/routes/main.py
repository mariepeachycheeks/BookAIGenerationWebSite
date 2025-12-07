from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Story
from app.services.lm_studio_client import lm_client
import threading

bp = Blueprint('main', __name__)

def generate_story_async(app, story_id, prompt, age, language, pages):
    """Génère l'histoire en arrière-plan"""
    with app.app_context():
        from app import db
        from app.models import Story
        from app.services.lm_studio_client import lm_client

        try:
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

            # Mettre à jour la story dans la base de données
            story = Story.query.get(story_id)
            if story:
                story.ai_response = ai_response
                story.detected_styles = styles_str
                db.session.commit()
                print(f"✅ Histoire {story_id} générée avec succès")
        except Exception as e:
            print(f"❌ Erreur lors de la génération de l'histoire {story_id}: {e}")
            # Sauvegarder l'erreur dans la base de données
            story = Story.query.get(story_id)
            if story:
                story.ai_response = f"Erreur: {str(e)}"
                db.session.commit()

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
            # Créer une nouvelle story SANS ai_response (sera généré en arrière-plan)
            new_story = Story(
                text=prompt,
                ai_response=None,  # Sera rempli par le thread
                user_id=current_user.id,
                age=age if age else None,
                language=language,
                nb_pages=int(pages) if pages else 10,
                detected_styles=None  # Sera rempli par le thread
            )

            db.session.add(new_story)
            db.session.commit()

            # Lancer la génération en arrière-plan
            from flask import current_app
            thread = threading.Thread(
                target=generate_story_async,
                args=(current_app._get_current_object(), new_story.id, prompt, age, language, pages)
            )
            thread.daemon = True
            thread.start()

            # Rediriger vers la page de génération
            return render_template('stories/generating_story.html',
                                 story_id=new_story.id,
                                 prompt=prompt)
        else:
            flash('Veuillez entrer un prompt', 'error')

    return render_template('index.html', user=current_user)
