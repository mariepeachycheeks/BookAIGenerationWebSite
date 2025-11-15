"""
Migration script to add new columns to the stories table
Adds: age, language, nb_pages, detected_styles
"""

import sqlite3
import os

DB_PATH = 'instance/fairytales.db'

def migrate():
    print("🔄 Adding new columns to stories table...")

    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check which columns already exist
    cursor.execute("PRAGMA table_info(stories)")
    existing_columns = [col[1] for col in cursor.fetchall()]
    print(f"📊 Existing columns: {', '.join(existing_columns)}")

    columns_to_add = [
        ("age", "VARCHAR(10)"),
        ("language", "VARCHAR(10) DEFAULT 'fr'"),
        ("nb_pages", "INTEGER"),
        ("detected_styles", "VARCHAR(200)")
    ]

    added = 0
    for col_name, col_type in columns_to_add:
        if col_name not in existing_columns:
            try:
                cursor.execute(f"ALTER TABLE stories ADD COLUMN {col_name} {col_type}")
                print(f"✅ Added column: {col_name}")
                added += 1
            except Exception as e:
                print(f"❌ Error adding column {col_name}: {e}")
        else:
            print(f"ℹ️  Column {col_name} already exists")

    conn.commit()
    conn.close()

    print(f"\n🎉 Migration complete! Added {added} new columns.")
    print("📋 Stories table now has columns for: age, language, nb_pages, detected_styles")

if __name__ == '__main__':
    migrate()
