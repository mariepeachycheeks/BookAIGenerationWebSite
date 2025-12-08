"""
Script pour corriger la base de données existante sans perdre les données
"""
import sqlite3
import os
import shutil
from datetime import datetime

DB_PATH = 'instance/fairytales.db'

def backup_database():
    """Créer une sauvegarde de la base de données"""
    if os.path.exists(DB_PATH):
        backup_path = f'instance/fairytales_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        shutil.copy(DB_PATH, backup_path)
        print(f"✅ Backup créé: {backup_path}")
        return backup_path
    return None

def fix_database():
    """Corriger la structure de la base de données"""

    # Créer une sauvegarde
    backup_path = backup_database()

    try:
        # Connexion à la base de données
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Vérifier si la colonne chosen_voice_id existe
        cursor.execute("PRAGMA table_info(stories)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]

        print(f"📊 Colonnes actuelles: {column_names}")

        if 'chosen_voice_id' in column_names:
            print("⚠️ La colonne chosen_voice_id existe déjà")

            # Recréer la table stories avec la bonne foreign key
            print("🔧 Recréation de la table stories...")

            # 1. Créer une nouvelle table temporaire
            cursor.execute("""
                CREATE TABLE stories_new (
                    id INTEGER PRIMARY KEY,
                    text TEXT NOT NULL,
                    ai_response TEXT,
                    created_at DATETIME NOT NULL,
                    user_id INTEGER,
                    age VARCHAR(10),
                    language VARCHAR(10) DEFAULT 'fr',
                    nb_pages INTEGER,
                    detected_styles VARCHAR(200),
                    chosen_voice_id INTEGER,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(chosen_voice_id) REFERENCES voice_recordings(id)
                )
            """)

            # 2. Copier les données
            cursor.execute("""
                INSERT INTO stories_new
                SELECT * FROM stories
            """)

            # 3. Supprimer l'ancienne table
            cursor.execute("DROP TABLE stories")

            # 4. Renommer la nouvelle table
            cursor.execute("ALTER TABLE stories_new RENAME TO stories")

            print("✅ Table stories recréée avec succès")

        # Valider les changements
        conn.commit()
        conn.close()

        print("✅ Base de données corrigée avec succès!")
        print(f"💾 Backup disponible: {backup_path}")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        if backup_path and os.path.exists(backup_path):
            print(f"⚠️ Restaurer depuis: {backup_path}")

if __name__ == "__main__":
    print("🔧 Correction de la base de données...")
    fix_database()
