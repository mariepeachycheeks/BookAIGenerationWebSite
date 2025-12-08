from flask import Blueprint, render_template, url_for, request, jsonify, redirect, abort, flash
from flask_login import login_required, current_user
from app.models import Story, VoiceRecording
from app import db
from app.services.lm_studio_client import lm_client
import os
import subprocess
import json
import shutil
from app.services.changeJson import changeJson
#from app.services.tts_service import generate_story_audio
try:
    from TTS.api import TTS as TTSModel
    TTS_AVAILABLE = True
except ImportError:
    TTSModel = None
    TTS_AVAILABLE = False
    print("⚠️ TTS module not available. Audio generation will be limited.")

try:
    from app.services.tts_service import TTSService
except ImportError:
    TTSService = None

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

    # Récupérer uniquement les stories de l'utilisateur connecté, triées par date de création (plus anciennes en premier)
    stories = Story.query.filter_by(user_id=current_user.id).order_by(Story.created_at.asc()).all()

    # Ajouter un numéro d'ordre relatif à chaque utilisateur
    stories_with_number = []
    for index, story in enumerate(stories, start=1):
        story.user_story_number = index
        stories_with_number.append(story)

    # Inverser l'ordre pour afficher les plus récentes en premier
    stories_with_number.reverse()

    return render_template('stories/list.html', stories=stories_with_number, user=current_user)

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
        # Vérifier si l'histoire contient un message d'erreur
        if story.ai_response.startswith("Erreur"):
            # Si c'est une erreur, afficher un message clair
            flash('Une erreur s\'est produite lors de la génération de l\'histoire. Veuillez réessayer.', 'error')
            return redirect(url_for('stories.list_stories'))

        # Supposons qu'on divise par paragraphes ou par nombre de caractères
        text = story.ai_response
        print(text)
        pages_list = changeJson(text)
        print ('I print now changed text')
        print(text)
        tts_service = TTSService()

        directory_path = f"static/output_audio/story_{story_id}"

        if not(os.path.exists(directory_path)):
            os.makedirs(directory_path, exist_ok=True)
            #speaker = tts_service.change_format_to_wav("app/static/input_audio/audio_test_fr.m4a")
        speaker_wav_path = "app/static/voices_input/voice_fr.wav"
        
        if story.chosen_voice_id:
            voice_recording = VoiceRecording.query.filter_by(id=story.chosen_voice_id).first()
            
            if voice_recording and voice_recording.file_path:
                speaker_wav_path = voice_recording.file_path
        try:
            tts_service.generate_story_audio(story_id, pages_list, language ="fr-fr", speaker_wav=speaker_wav_path)
            #message pour yassine - il faut sauvegarder cette nouvelle version de storydans la base de donnée sinon il faut recreer audio a chaque fois
            print("❤️‍🔥i print story with an audio")
            print(pages_list)
        except Exception as e:
            print(f"⚠️ Erreur lors de la génération audio: {e}")
            # Continuer sans audio en cas d'erreur
            for page in pages_list:
                page['audio_url'] = None

        # Ajouter les URLs audio aux pages
        for page in pages_list:
            page_num = page['page']
            audio_path = f"output_audio/story_{story_id}/page_{page_num}.wav"
            if os.path.exists(os.path.join('app/static', audio_path)):
                page['audio_url'] = url_for('static', filename=audio_path)
            else:
                page['audio_url'] = None

        # Chercher les images générées par ComfyUI
        comfy_output_dir = os.path.expanduser("~/Documents/ComfyUI/output")
        story_prefix = f"Story_{story_id}_"

        for i, page in enumerate(pages_list, start=1):
            page['image_url'] = None

            # Chercher l'image correspondant à cette page
            if os.path.exists(comfy_output_dir):
                for filename in os.listdir(comfy_output_dir):
                    # Chercher les fichiers qui correspondent à Story_{id}_*_Img{i}_*
                    if filename.startswith(story_prefix) and f"Img{i}_" in filename and filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                        # Copier l'image dans le dossier static pour la servir
                        static_images_dir = os.path.join('app', 'static', 'images', 'generated', f'story_{story_id}')
                        os.makedirs(static_images_dir, exist_ok=True)

                        source_path = os.path.join(comfy_output_dir, filename)
                        dest_filename = f"page_{i}.png"
                        dest_path = os.path.join(static_images_dir, dest_filename)

                        # Copier uniquement si le fichier n'existe pas ou est plus récent
                        if not os.path.exists(dest_path) or os.path.getmtime(source_path) > os.path.getmtime(dest_path):
                            shutil.copy2(source_path, dest_path)

                        page['image_url'] = url_for('static', filename=f'images/generated/story_{story_id}/page_{i}.png')
                        break

    return render_template('stories/story.html', stories=pages_list)

@bp.route('/story/<int:story_id>/generate-images')
@login_required
def generate_images(story_id):
    """Génère les images pour une histoire via ComfyUI en utilisant LM Studio pour les prompts"""
    import requests
    import time
    import sys

    story = Story.query.get_or_404(story_id)

    # Vérifier que l'utilisateur est le propriétaire
    if story.user_id != current_user.id:
        abort(403)

    if not story.ai_response:
        flash('L\'histoire doit être générée avant de créer les images', 'error')
        return redirect(url_for('stories.list_stories'))

    # Créer le fichier de prompts pour ComfyUI
    pages_list = changeJson(story.ai_response)

    # Chemin du script de génération de prompts
    prompts_generator_path = os.path.join(os.path.dirname(__file__), '..', '..', 'PromptsImages', 'generate_for_story.py')
    prompts_output_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Comfy', 'prompts', 'prompts.json')

    # Vérifier si le script existe
    if not os.path.exists(prompts_generator_path):
        flash('Erreur: Script de génération de prompts introuvable', 'error')
        return redirect(url_for('stories.list_stories'))

    try:
        # Ajouter le chemin PromptsImages au PYTHONPATH pour l'import de LMStudioClient
        prompts_images_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'PromptsImages')

        print(f"📁 PromptsImages directory: {prompts_images_dir}")
        print(f"📄 Story response type: {type(story.ai_response)}")
        print(f"📝 Story response preview: {story.ai_response[:200] if story.ai_response else 'None'}...")

        # Importer le module de génération
        sys.path.insert(0, prompts_images_dir)
        from generate_for_story import generate_prompts_json

        # Générer les prompts avec LM Studio
        print(f"🎨 Generating AI-powered prompts for Story #{story_id}...")
        print(f"🔗 Calling LM Studio at http://127.0.0.1:1234/v1")

        success = generate_prompts_json(story.ai_response, story_id, prompts_output_path)

        if not success:
            # Fallback: créer les prompts manuellement si LM Studio échoue
            print("⚠️ LM Studio generation failed, using fallback method...")
            prompts_data = {
                "Personnage": f"Story_{story_id}",
                "POSITIVE": "children's storybook illustration, colorful, friendly, magical",
                "NEGATIVE": "ngtvH, ngtv, ngtvB, nudity, scary, dark, violent, inappropriate"
            }

            # Ajouter les prompts pour chaque page (jusqu'à 6 pages max)
            for i, page in enumerate(pages_list[:6], start=1):
                page_text = page.get('text', '')
                prompts_data[f"POSITIVE_Img{i}"] = f"{page_text}, children's storybook art, colorful illustration, fantasy style lora:COOLKIDS_MERGE_V2.5:1"
                prompts_data[f"NEGATIVE_Img{i}"] = "ngtvH, ngtv, ngtvB"

            # Sauvegarder le fichier de prompts
            print(f"💾 Saving fallback prompts to: {prompts_output_path}")
            with open(prompts_output_path, 'w', encoding='utf-8') as f:
                json.dump([prompts_data], f, indent=2, ensure_ascii=False)

            flash('Prompts générés avec la méthode de secours (LM Studio non disponible)', 'warning')
        else:
            print(f"✅ AI-powered prompts generated successfully!")
            print(f"📄 Prompts saved to: {prompts_output_path}")
            flash('Prompts AI générés avec succès! Génération des images en cours...', 'success')

    except Exception as e:
        import traceback
        print(f"❌ Error generating prompts: {e}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        flash(f'Erreur lors de la génération des prompts: {str(e)}', 'error')
        return redirect(url_for('stories.list_stories'))

    # Vérifier que le fichier prompts.json a bien été créé
    if not os.path.exists(prompts_output_path):
        print(f"❌ Error: prompts.json not found at {prompts_output_path}")
        flash('Erreur: Le fichier prompts.json n\'a pas été créé', 'error')
        return redirect(url_for('stories.list_stories'))

    print(f"\n{'='*60}")
    print(f"✅ prompts.json successfully created!")
    print(f"📄 File location: {prompts_output_path}")
    print(f"{'='*60}\n")

    # Maintenant on peut lancer ComfyUI
    print(f"🚀 Launching ComfyUI...")
    script_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Comfy', 'run-mac.command')

    try:
        # Lancer le script complet en arrière-plan
        process = subprocess.Popen(
            ['bash', script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
            cwd=os.path.join(os.path.dirname(__file__), '..', '..', 'Comfy')
        )
        print(f"✅ ComfyUI process started (PID: {process.pid})")
    except Exception as e:
        flash(f'Erreur lors du lancement de ComfyUI: {str(e)}', 'error')
        return redirect(url_for('stories.view_story', story_id=story_id))

    # Rediriger vers la page de progression
    return render_template('stories/generating_images.html', story_id=story_id)

@bp.route('/story/<int:story_id>/check-images')
@login_required
def check_images(story_id):
    """Vérifie le statut de génération des images"""
    import requests
    from flask import jsonify

    story = Story.query.get_or_404(story_id)

    # Vérifier que l'utilisateur est le propriétaire
    if story.user_id != current_user.id:
        abort(403)

    # Vérifier si ComfyUI est lancé
    comfy_running = False
    for port in [8000, 8188]:
        try:
            response = requests.get(f"http://127.0.0.1:{port}/system_stats", timeout=1)
            if response.ok:
                comfy_running = True
                break
        except:
            continue

    if not comfy_running:
        return jsonify({
            'status': 'comfy_not_running',
            'images_found': 0,
            'total_pages': len(changeJson(story.ai_response))
        })

    # Compter les images générées
    comfy_output_dir = os.path.expanduser("~/Documents/ComfyUI/output")
    story_prefix = f"Story_{story_id}_"
    pages_list = changeJson(story.ai_response)
    total_pages = len(pages_list)
    images_found = 0

    if os.path.exists(comfy_output_dir):
        for i in range(1, total_pages + 1):
            for filename in os.listdir(comfy_output_dir):
                if filename.startswith(story_prefix) and f"Img{i}_" in filename and filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    images_found += 1
                    break

    # Déterminer le statut
    if images_found >= total_pages:
        status = 'complete'
    else:
        status = 'generating'

    return jsonify({
        'status': status,
        'images_found': images_found,
        'total_pages': total_pages
    })

@bp.route('/story/<int:story_id>/check-status')
@login_required
def check_story_status(story_id):
    """Vérifie le statut de génération de l'histoire"""
    from flask import jsonify

    story = Story.query.get_or_404(story_id)

    # Vérifier que l'utilisateur est le propriétaire
    if story.user_id != current_user.id:
        abort(403)

    # Vérifier si l'histoire est générée
    if story.ai_response:
        # Vérifier si c'est une erreur
        if story.ai_response.startswith("Erreur"):
            return jsonify({
                'status': 'error',
                'message': story.ai_response
            })
        else:
            return jsonify({
                'status': 'complete'
            })
    else:
        return jsonify({
            'status': 'generating'
        })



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
@login_required
def voice_recorder():
    """Page pour enregistrer une nouvelle voix"""
    return render_template('voice_recorder.html')

@bp.route('/upload_audio', methods=['POST'])
@login_required
def upload_audio():
    """Enregistre un fichier audio de voix pour l'utilisateur connecté"""
    try:
        # Vérifier le fichier audio
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']

        if audio_file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename'}), 400

        # Récupérer le nom de la voix (optionnel)
        voice_name = request.form.get('voice_name', 'Ma voix').strip()
        if not voice_name:
            voice_name = f"Voix {datetime.now().strftime('%d/%m/%Y %H:%M')}"

        # Générer un nom de fichier unique
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        filename = f"voice_user{current_user.id}_{timestamp}_{unique_id}.wav"

        # Dossier de sauvegarde
        upload_folder = 'app/static/voice_input'
        os.makedirs(upload_folder, exist_ok=True)

        # Sauvegarder le fichier
        file_path = os.path.join(upload_folder, filename)
        audio_file.save(file_path)

        print(f"✅ Audio saved successfully: {file_path}")

        # Chemin relatif pour l'accès web
        relative_path = f"voice_input/{filename}"

        # Créer l'enregistrement dans la base de données
        voice_recording = VoiceRecording(
            user_id=current_user.id,
            name=voice_name,
            filename=filename,
            file_path=file_path
        )

        # Si c'est la première voix de l'utilisateur, la définir par défaut
        if len(current_user.voice_recordings) == 0:
            voice_recording.is_default = True

        db.session.add(voice_recording)
        db.session.commit()

        print(f"✅ Voice recording saved to database: {voice_recording.id}")

        # Retourner la réponse de succès
        return jsonify({
            'success': True,
            'message': 'Voix enregistrée avec succès! 🎉',
            'voice_id': voice_recording.id,
            'voice_name': voice_name,
            'filename': filename,
            'file_url': url_for('static', filename=relative_path),
            'is_default': voice_recording.is_default
        }), 200

    except Exception as e:
        print(f"❌ Error uploading audio: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Upload failed: {str(e)}'
        }), 500


@bp.route('/my_voices')
@login_required
def my_voices():
    """Page pour gérer les voix enregistrées de l'utilisateur"""
    voices = VoiceRecording.query.filter_by(user_id=current_user.id).order_by(VoiceRecording.created_at.desc()).all()
    return render_template('my_voices.html', voices=voices)


@bp.route('/api/voices')
@login_required
def get_voices():
    """API pour récupérer les voix de l'utilisateur (pour le sélecteur)"""
    voices = VoiceRecording.query.filter_by(user_id=current_user.id).order_by(VoiceRecording.is_default.desc(), VoiceRecording.created_at.desc()).all()

    voices_data = [{
        'id': voice.id,
        'name': voice.name,
        'filename': voice.filename,
        'is_default': voice.is_default,
        'created_at': voice.created_at.strftime('%d/%m/%Y %H:%M')
    } for voice in voices]

    return jsonify({
        'success': True,
        'voices': voices_data
    })


@bp.route('/voice/<int:voice_id>/set_default', methods=['POST'])
@login_required
def set_default_voice(voice_id):
    """Définit une voix comme voix par défaut"""
    voice = VoiceRecording.query.get_or_404(voice_id)

    # Vérifier que la voix appartient à l'utilisateur
    if voice.user_id != current_user.id:
        abort(403)

    # Retirer le statut par défaut de toutes les autres voix
    VoiceRecording.query.filter_by(user_id=current_user.id).update({'is_default': False})

    # Définir cette voix comme par défaut
    voice.is_default = True
    db.session.commit()

    flash(f'Voix "{voice.name}" définie comme voix par défaut', 'success')
    return redirect(url_for('stories.my_voices'))


@bp.route('/voice/<int:voice_id>/delete', methods=['POST'])
@login_required
def delete_voice(voice_id):
    """Supprime une voix enregistrée"""
    voice = VoiceRecording.query.get_or_404(voice_id)

    # Vérifier que la voix appartient à l'utilisateur
    if voice.user_id != current_user.id:
        abort(403)

    # Supprimer le fichier audio
    try:
        if os.path.exists(voice.file_path):
            os.remove(voice.file_path)
            print(f"✅ Audio file deleted: {voice.file_path}")
    except Exception as e:
        print(f"⚠️ Could not delete audio file: {e}")

    # Supprimer de la base de données
    voice_name = voice.name
    db.session.delete(voice)
    db.session.commit()

    flash(f'Voix "{voice_name}" supprimée avec succès', 'success')
    return redirect(url_for('stories.my_voices'))