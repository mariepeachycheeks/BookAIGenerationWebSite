#!/usr/bin/env python3
"""
Script simple pour visualiser le contenu de la base de données
Sans avoir besoin de connaître SQL
"""

import sqlite3
import os
from datetime import datetime

def view_database(db_path='fairytales.db'):
    """Affiche le contenu de la base de données de façon lisible"""

    if not os.path.exists(db_path):
        print(f"❌ Le fichier {db_path} n'existe pas")
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Pour accéder aux colonnes par nom
    cursor = conn.cursor()

    print("=" * 80)
    print("📊 CONTENU DE LA BASE DE DONNÉES FAIRYTALES")
    print("=" * 80)
    print()

    # Lister toutes les tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    if not tables:
        print("⚠️  La base de données est vide (aucune table)")
        conn.close()
        return

    print(f"📋 Tables trouvées : {len(tables)}")
    for table in tables:
        print(f"   - {table['name']}")
    print()

    # Pour chaque table, afficher son contenu
    for table in tables:
        table_name = table['name']
        print("=" * 80)
        print(f"📖 TABLE : {table_name.upper()}")
        print("=" * 80)

        # Compter les lignes
        cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
        count = cursor.fetchone()['count']
        print(f"Nombre d'entrées : {count}")
        print()

        if count == 0:
            print("   (vide)")
            print()
            continue

        # Récupérer toutes les données
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()

        # Afficher chaque ligne
        for i, row in enumerate(rows, 1):
            print(f"--- Entrée #{i} ---")
            for key in row.keys():
                value = row[key]

                # Formatage spécial pour les longues valeurs
                if isinstance(value, str) and len(value) > 100:
                    value = value[:100] + "..."

                print(f"  {key:20s}: {value}")
            print()

    conn.close()
    print("=" * 80)
    print("✅ Analyse terminée")
    print("=" * 80)

if __name__ == "__main__":
    view_database()
