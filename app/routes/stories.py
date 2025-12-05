from flask import Blueprint, render_template, url_for
from app.models import Story
from app import db
from app.services.lm_studio_client import lm_client
import os
from app.services.changeJson import changeJson
#from app.services.tts_service import generate_story_audio
from TTS.api import TTS as TTSModel
from app.services.tts_service import TTSService
from app.services.voice import generate_audio
from datetime import datetime
import uuid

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
    """Liste toutes les stories de l'utilisateur connecté"""
    from flask_login import login_required, current_user

    # Si l'utilisateur n'est pas connecté, rediriger vers login
    if not current_user.is_authenticated:
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

    # Récupérer uniquement les stories de l'utilisateur connecté
    stories = Story.query.filter_by(user_id=current_user.id).order_by(Story.created_at.desc()).all()
    return render_template('stories/list.html', stories=stories, user=current_user)

@bp.route('/story/<int:story_id>')
def view_story(story_id):
    """Affiche l'histoire en format livre avec pages"""
    from flask_login import current_user
    from flask import abort

    story = Story.query.get_or_404(story_id)

    # Vérifier que l'utilisateur est le propriétaire de cette histoire
    if current_user.is_authenticated and story.user_id != current_user.id:
        abort(403)  # Interdit

    
    # Diviser le texte de l'histoire en pages
    if story.ai_response:
        # Supposons qu'on divise par paragraphes ou par nombre de caractères
        text = story.ai_response
        print(text)
        story = changeJson(text)
        print ('I print now changed text')
        print(text)
        tts_service = TTSService()

        directory_path = f"static/output_audio/story_{story_id}"
      
        if not(os.path.exists(directory_path)):
            os.makedirs(directory_path, exist_ok=True)
            #speaker = tts_service.change_format_to_wav("app/static/input_audio/audio_test_fr.m4a")
        tts_service.generate_story_audio(story_id, story, language ="fr-fr", speaker_wav="app/static/voices_input/voice_fr.wav")
        #message pour yassine - il faut sauvegarder cette nouvelle version de storydans la base de donnée sinon il faut recreer audio a chaque fois
        print("❤️‍🔥i print story with an audio")
        print(story)
       
    return render_template('stories/story.html', stories=story)


   
"""    # Division simple : environ 500 caractères par page
        chars_per_page = 500
        pages_list = []

        # Si nb_pages est défini, on utilise ça
        if hasattr(story, 'nb_pages') and story.nb_pages:
            num_pages = int(story.nb_pages)
            chars_per_page = len(text) // num_pages if num_pages > 0 else 500

        page_num = 1
        start = 0
        while start < len(text):
            end = start + chars_per_page
            # Essayer de couper à la fin d'une phrase
            if end < len(text):
                # Chercher le dernier point
                last_period = text[start:end].rfind('.')
                if last_period > chars_per_page // 2:  # Au moins à mi-page
                    end = start + last_period + 1

            page_text = text[start:end].strip()

            # Vérifier si un fichier audio existe pour cette page
            audio_path = f"output_audio/story_{story_id}/page_{page_num}.wav"
            audio_url = None
            if os.path.exists(os.path.join('app/static', audio_path)):
                audio_url = url_for('static', filename=audio_path)

            pages_list.append({
                'page': page_num,
                'text': page_text,
                'audio_url': audio_url
            })

            page_num += 1
            start = end
    else:
        # Pas de réponse IA, juste afficher la demande
        pages_list = [{
            'page': 1,
            'text': story.text,
            'audio_url': None
        }]

    return render_template('stories/story.html', stories=pages_list, story=story)*/"""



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

@bp.route('/voice_recorder')
def voice_recorder():
    """Serve the voice recorder page"""
    return render_template('voice_recorder.html')

from flask import Blueprint, render_template, url_for, request, jsonify
from app.models import Story
from app import db
from app.services.lm_studio_client import lm_client
import os
from app.services.changeJson import changeJson
from TTS.api import TTS as TTSModel
from app.services.tts_service import TTSService
from app.services.voice import generate_audio
from datetime import datetime
import uuid

bp = Blueprint('stories', __name__)

# ... (your existing routes here) ...

@bp.route('/voice_recorder')
def voice_recorder():
    return render_template('voice_recorder.html')

@bp.route('/upload_audio', methods=['POST'])
def upload_audio():
    try:
        # Check if audio file is in request
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename'}), 400
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        filename = f"voice_{timestamp}_{unique_id}.wav"
        
        # Define upload folder (absolute path)
        upload_folder = 'app/static/input_audio'
        os.makedirs(upload_folder, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_folder, filename)
        audio_file.save(file_path)
        
        print(f"✅ Audio saved successfully: {file_path}")
        
        # Store relative path for web access
        relative_path = f"input_audio/{filename}"
        
        # Optional: Save to database if you have a UserVoice model
        # Uncomment and modify if you want to track uploads in DB
        """
        from flask_login import current_user
        user_voice = UserVoice(
            user_id=current_user.id,
            filename=filename,
            file_path=relative_path,
            created_at=datetime.utcnow()
        )
        db.session.add(user_voice)
        db.session.commit()
        voice_id = user_voice.id
        """
        
        # Return success response
        return jsonify({
            'success': True,
            'message': 'Audio uploaded successfully! 🎉',
            'filename': filename,
            'file_url': url_for('static', filename=relative_path),
            'file_path': file_path
            # 'voice_id': voice_id  # Uncomment if using database
        }), 200
        
    except Exception as e:
        # db.session.rollback()  # Uncomment if using database
        print(f"❌ Error uploading audio: {e}")
        return jsonify({
            'success': False,
            'error': f'Upload failed: {str(e)}'
        }), 500