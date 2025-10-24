from flask import Blueprint, render_template
from app.models import Story
from app import db
from app.services.lm_studio_client import lm_client

bp = Blueprint('stories', __name__)

@bp.route('/demande/<int:demande_id>')
def show_demande(demande_id):
    """Affiche une demande et sa réponse"""
    # Récupérer la story depuis la base de données
    story = Story.query.get_or_404(demande_id)

    # Convertir en dict pour compatibilité avec le template existant
    demande = {
        'id': story.id,
        'text': story.text,
        'timestamp': story.created_at.strftime("%Y-%m-%d %H:%M:%S")
    }

    reponse = {
        'id': story.id,
        'ai_response': story.ai_response
    } if story.ai_response else None

    return render_template('stories/demande.html',
                         demande=demande,
                         reponse=reponse)

@bp.route('/stories')
def list_stories():
    """Liste toutes les stories"""
    stories = Story.query.order_by(Story.created_at.desc()).all()
    return render_template('stories/list.html', stories=stories)

@bp.route('/generer_reponses')
def generer_reponses():
    """Route pour régénérer les réponses IA pour les stories qui n'en ont pas"""
    stories_without_response = Story.query.filter(Story.ai_response.is_(None)).all()

    count = 0
    for story in stories_without_response:
        ai_response = lm_client.generate_response(story.text)
        story.ai_response = ai_response
        count += 1

    db.session.commit()

    return f"Succès: {count} réponses générées"
