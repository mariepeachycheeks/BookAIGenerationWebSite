"""
Script pour visualiser le contenu de la base de données
Usage: python view_db.py [users|stories|all]
"""

import sys
from app import create_app, db
from app.models import User, Story
from datetime import datetime

def print_separator(title=""):
    """Affiche une ligne de séparation"""
    if title:
        print(f"\n{'=' * 70}")
        print(f"  {title}")
        print('=' * 70)
    else:
        print('-' * 70)

def view_users():
    """Affiche tous les utilisateurs"""
    print_separator("👥 UTILISATEURS")

    users = User.query.all()

    if not users:
        print("Aucun utilisateur trouvé.")
        return

    print(f"\nTotal: {len(users)} utilisateur(s)\n")

    for user in users:
        print(f"ID:       {user.id}")
        print(f"Username: {user.username}")
        print(f"Email:    {user.email}")
        print(f"Créé le:  {user.created_at}")
        print(f"Stories:  {len(user.stories)} story(ies)")
        print_separator()

def view_stories(limit=None):
    """Affiche toutes les stories"""
    print_separator("📖 STORIES")

    query = Story.query.order_by(Story.created_at.desc())

    if limit:
        stories = query.limit(limit).all()
        total = Story.query.count()
        print(f"\nAffichage des {limit} dernières stories (Total: {total})\n")
    else:
        stories = query.all()
        print(f"\nTotal: {len(stories)} story(ies)\n")

    if not stories:
        print("Aucune story trouvée.")
        return

    for story in stories:
        print(f"ID:         {story.id}")
        print(f"Texte:      {story.text}")
        print(f"Réponse IA: {story.ai_response[:80] + '...' if story.ai_response and len(story.ai_response) > 80 else story.ai_response or 'Pas de réponse'}")
        print(f"Créé le:    {story.created_at}")
        print(f"User ID:    {story.user_id or 'Non assigné'}")
        if story.user:
            print(f"User:       {story.user.username}")
        print_separator()

def view_table_structure():
    """Affiche la structure des tables"""
    print_separator("🗂️  STRUCTURE DES TABLES")

    # Inspecter la base de données
    inspector = db.inspect(db.engine)

    for table_name in inspector.get_table_names():
        print(f"\n📋 Table: {table_name}")
        print("Colonnes:")

        columns = inspector.get_columns(table_name)
        for col in columns:
            nullable = "NULL" if col['nullable'] else "NOT NULL"
            col_type = str(col['type'])
            default = f" DEFAULT {col.get('default', '')}" if col.get('default') else ""
            print(f"  - {col['name']:20} {col_type:15} {nullable:10} {default}")

        # Relations (foreign keys)
        fks = inspector.get_foreign_keys(table_name)
        if fks:
            print("\nClés étrangères:")
            for fk in fks:
                print(f"  - {fk['constrained_columns']} → {fk['referred_table']}.{fk['referred_columns']}")

        print_separator()

def view_stats():
    """Affiche des statistiques"""
    print_separator("📊 STATISTIQUES")

    user_count = User.query.count()
    story_count = Story.query.count()
    stories_with_response = Story.query.filter(Story.ai_response.isnot(None)).count()
    stories_without_response = Story.query.filter(Story.ai_response.is_(None)).count()
    stories_assigned = Story.query.filter(Story.user_id.isnot(None)).count()
    stories_unassigned = Story.query.filter(Story.user_id.is_(None)).count()

    print(f"\n👥 Utilisateurs:              {user_count}")
    print(f"📖 Stories totales:           {story_count}")
    print(f"✅ Stories avec réponse IA:   {stories_with_response}")
    print(f"❌ Stories sans réponse IA:   {stories_without_response}")
    print(f"👤 Stories assignées:         {stories_assigned}")
    print(f"🔓 Stories non assignées:     {stories_unassigned}")

    # Dernière story créée
    latest_story = Story.query.order_by(Story.created_at.desc()).first()
    if latest_story:
        print(f"\n🕐 Dernière story créée:")
        print(f"   {latest_story.text[:50]}...")
        print(f"   {latest_story.created_at}")

    print()

def search_stories(search_term):
    """Recherche des stories par mot-clé"""
    print_separator(f"🔍 RECHERCHE: '{search_term}'")

    stories = Story.query.filter(Story.text.like(f'%{search_term}%')).all()

    if not stories:
        print(f"\nAucune story trouvée contenant '{search_term}'")
        return

    print(f"\n{len(stories)} story(ies) trouvée(s):\n")

    for story in stories:
        print(f"[{story.id}] {story.text}")
        print(f"    Créée le: {story.created_at}")
        print()

if __name__ == '__main__':
    app = create_app()

    with app.app_context():
        if len(sys.argv) < 2:
            print("Usage: python view_db.py [command]")
            print("\nCommandes disponibles:")
            print("  users             - Afficher tous les utilisateurs")
            print("  stories [limit]   - Afficher les stories (optionnel: limiter le nombre)")
            print("  structure         - Afficher la structure des tables")
            print("  stats             - Afficher les statistiques")
            print("  search <term>     - Rechercher des stories")
            print("  all               - Afficher tout")
            print("\nExemples:")
            print("  python view_db.py users")
            print("  python view_db.py stories 10")
            print("  python view_db.py search pirates")
            sys.exit(1)

        command = sys.argv[1].lower()

        if command == 'users':
            view_users()

        elif command == 'stories':
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
            view_stories(limit)

        elif command == 'structure':
            view_table_structure()

        elif command == 'stats':
            view_stats()

        elif command == 'search':
            if len(sys.argv) < 3:
                print("❌ Erreur: Spécifiez un terme de recherche")
                print("Usage: python view_db.py search <terme>")
                sys.exit(1)
            search_term = sys.argv[2]
            search_stories(search_term)

        elif command == 'all':
            view_stats()
            view_users()
            view_stories(10)

        else:
            print(f"❌ Commande inconnue: {command}")
            sys.exit(1)
