# add_voice_column.py
import sqlite3
import os

# Use the correct absolute path to your database
DB_PATH = '/Users/mariyavashchenko/Desktop/L3ProjetS1/fairytailes/instance/fairytales.db'

try:
    # Check if database exists
    if not os.path.exists(DB_PATH):
        print(f"ERROR: Database not found at: {DB_PATH}")
        print("WARNING: Please verify the path is correct.")
        exit(1)
    
    print(f"📂 Connecting to database: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # First, let's check what tables and columns exist
    cursor.execute("PRAGMA table_info(stories)")
    columns = cursor.fetchall()
    print("📊 Current columns in 'stories' table:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Check if column already exists
    column_exists = any(col[1] == 'chosen_voice_id' for col in columns)
    
    if column_exists:
        print("ℹ️ Column 'chosen_voice_id' already exists!")
    else:
        # Add the column
        print("🔄 Adding 'chosen_voice_id' column...")
        cursor.execute("""
            ALTER TABLE stories 
            ADD COLUMN chosen_voice_id INTEGER
        """)
        conn.commit()
        print("SUCCESS: Column 'chosen_voice_id' added successfully!")
    
    # Verify the column was added
    cursor.execute("PRAGMA table_info(stories)")
    columns = cursor.fetchall()
    print("\n📊 Updated columns in 'stories' table:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
except sqlite3.OperationalError as e:
    if "no such table" in str(e):
        print(f"ERROR: Error: The 'stories' table doesn't exist!")
        # List all tables to help debug
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("📋 Available tables:")
        for table in tables:
            print(f"  - {table[0]}")
    elif "duplicate column name" in str(e):
        print("WARNING: Column 'chosen_voice_id' already exists!")
    else:
        print(f"ERROR: SQL Error: {e}")
except Exception as e:
    print(f"ERROR: Unexpected error: {e}")
finally:
    if 'conn' in locals():
        conn.close()
        print("🔌 Database connection closed.")