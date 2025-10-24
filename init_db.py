"""
Script d'initialisation et de gestion de la base de données
Usage:
    python init_db.py init     - Crée les tables
    python init_db.py migrate  - Migre les données du JSON vers la DB
    python init_db.py reset    - Supprime et recrée toutes les tables
"""

import sys
import json
import os
from datetime import datetime
from app import create_app, db
from app.models import User, Story

def init_database():
    """Crée toutes les tables de la base de données"""
    print("🔧 Création des tables de la base de données...")
    db.create_all()
    print("✅ Tables créées avec succès!")

    # Afficher les tables créées
    inspector = db.inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"📊 Tables dans la base de données: {', '.join(tables)}")

def migrate_from_json():
    """Migre les données depuis demandes.json et responses.json vers la base de données"""
    print("🔄 Migration des données depuis demandes.json et responses.json...")

    demandes_file = 'demandes.json'
    responses_file = 'responses.json'

    if not os.path.exists(demandes_file):
        print(f"❌ Fichier {demandes_file} non trouvé!")
        return

    # Charger les demandes
    with open(demandes_file, 'r', encoding='utf-8') as f:
        demandes = json.load(f)

    print(f"📁 {len(demandes)} demandes trouvées dans demandes.json")

    # Charger les réponses si le fichier existe
    responses_dict = {}
    if os.path.exists(responses_file):
        with open(responses_file, 'r', encoding='utf-8') as f:
            responses = json.load(f)
        print(f"📁 {len(responses)} réponses trouvées dans responses.json")

        # Créer un dictionnaire {id: réponse} pour faciliter l'association
        for response in responses:
            responses_dict[response['id']] = response['text']
    else:
        print("ℹ️  Fichier responses.json non trouvé, migration des demandes uniquement")

    # Vérifier combien sont déjà migrées
    existing_count = Story.query.count()

    migrated = 0
    responses_added = 0
    updated = 0

    for demande in demandes:
        # Vérifier si cette demande existe déjà (par text)
        existing = Story.query.filter_by(text=demande['text']).first()

        if existing:
            # Si la story existe déjà, mais n'a pas de réponse, l'ajouter
            if not existing.ai_response:
                ai_response = responses_dict.get(demande['id'])
                if ai_response:
                    existing.ai_response = ai_response
                    responses_added += 1
                    updated += 1
        else:
            # Convertir le timestamp du JSON en datetime
            timestamp_str = demande.get('timestamp', '')
            try:
                created_at = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
            except:
                created_at = datetime.utcnow()

            # Récupérer la réponse correspondante si elle existe
            ai_response = responses_dict.get(demande['id'])
            if ai_response:
                responses_added += 1

            story = Story(
                text=demande['text'],
                ai_response=ai_response,
                created_at=created_at,
                user_id=None  # Pas d'utilisateur pour les anciennes données
            )
            db.session.add(story)
            migrated += 1

    db.session.commit()

    print(f"✅ {migrated} nouvelles stories migrées avec succès!")
    print(f"✅ {updated} stories existantes mises à jour avec leurs réponses!")
    print(f"✅ {responses_added} réponses d'IA associées au total!")
    print(f"📊 Total dans la base de données: {Story.query.count()} stories")

def reset_database():
    """Supprime et recrée toutes les tables (ATTENTION: Supprime toutes les données!)"""
    response = input("⚠️  ATTENTION: Cela supprimera TOUTES les données! Continuer? (yes/no): ")
    if response.lower() != 'yes':
        print("❌ Reset annulé")
        return

    print("🗑️  Suppression des tables...")
    db.drop_all()
    print("✅ Tables supprimées")

    print("🔧 Recréation des tables...")
    db.create_all()
    print("✅ Base de données réinitialisée!")

def create_test_user():
    """Crée un utilisateur de test"""
    print("👤 Création d'un utilisateur de test...")

    # Vérifier si l'utilisateur existe déjà
    existing_user = User.query.filter_by(username='admin').first()
    if existing_user:
        print("ℹ️  L'utilisateur 'admin' existe déjà")
        return

    user = User(
        username='admin',
        email='admin@fairytales.com'
    )
    user.set_password('motdepasse')  # Même mot de passe que dans votre code actuel

    db.session.add(user)
    db.session.commit()

    print("✅ Utilisateur de test créé:")
    print("   Username: admin")
    print("   Password: motdepasse")

def show_stats():
    """Affiche les statistiques de la base de données"""
    print("\n📊 Statistiques de la base de données:")
    print(f"   👥 Utilisateurs: {User.query.count()}")
    print(f"   📖 Stories: {Story.query.count()}")

    # Afficher les dernières stories
    recent_stories = Story.query.order_by(Story.created_at.desc()).limit(5).all()
    if recent_stories:
        print("\n   📝 Dernières stories:")
        for story in recent_stories:
            text_preview = story.text[:50] + '...' if len(story.text) > 50 else story.text
            print(f"      - [{story.id}] {text_preview}")

if __name__ == '__main__':
    app = create_app()

    with app.app_context():
        if len(sys.argv) < 2:
            print("Usage: python init_db.py [init|migrate|reset|user|stats]")
            print("\nCommandes:")
            print("  init     - Crée les tables de la base de données")
            print("  migrate  - Migre les données depuis demandes.json")
            print("  reset    - Réinitialise complètement la base de données")
            print("  user     - Crée un utilisateur de test")
            print("  stats    - Affiche les statistiques")
            sys.exit(1)

        command = sys.argv[1].lower()

        if command == 'init':
            init_database()
        elif command == 'migrate':
            migrate_from_json()
            show_stats()
        elif command == 'reset':
            reset_database()
        elif command == 'user':
            create_test_user()
        elif command == 'stats':
            show_stats()
        else:
            print(f"❌ Commande inconnue: {command}")
            sys.exit(1)
