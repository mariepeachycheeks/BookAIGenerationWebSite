"""
Script de migration de la base de données
Ajoute les nouveaux champs au modèle Story
"""
import sqlite3
import sys
from app import create_app, db

def migrate_database():
    """Ajoute les nouveaux champs à la table stories"""
    print("🔄 Migration de la base de données...")

    app = create_app()

    with app.app_context():
        # Connexion directe à SQLite pour ajouter les colonnes
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Liste des nouvelles colonnes à ajouter
        new_columns = [
            ("age", "VARCHAR(10)"),
            ("language", "VARCHAR(10) DEFAULT 'fr'"),
            ("nb_pages", "INTEGER"),
            ("detected_styles", "VARCHAR(200)")
        ]

        for column_name, column_type in new_columns:
            try:
                # Vérifier si la colonne existe déjà
                cursor.execute(f"PRAGMA table_info(stories)")
                columns = [col[1] for col in cursor.fetchall()]

                if column_name not in columns:
                    # Ajouter la colonne
                    cursor.execute(f"ALTER TABLE stories ADD COLUMN {column_name} {column_type}")
                    print(f"  ✅ Colonne '{column_name}' ajoutée")
                else:
                    print(f"  ℹ️  Colonne '{column_name}' existe déjà")

            except Exception as e:
                print(f"  ❌ Erreur pour '{column_name}': {e}")

        conn.commit()
        conn.close()

        print("✅ Migration terminée!")
        print("\n📊 Structure actuelle de la table stories:")

        # Afficher la structure de la table
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(stories)")
        columns = cursor.fetchall()

        for col in columns:
            print(f"   - {col[1]:20} {col[2]:15} {'NOT NULL' if col[3] else ''}")

        conn.close()


if __name__ == '__main__':
    migrate_database()
