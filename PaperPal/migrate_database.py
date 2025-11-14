#!/usr/bin/env python3
"""
Database migration script to add methodology and conclusion columns
"""

import pymysql
import os
from app import app

def migrate_database():
    """Add methodology and conclusion columns to research_papers table"""
    
    # Database configuration from app config
    db_url = app.config["SQLALCHEMY_DATABASE_URI"]
    
    # Parse the database URL
    # Format: mysql+pymysql://paperpal@localhost:3307/paperpal?charset=utf8mb4
    db_url = db_url.replace("mysql+pymysql://", "")
    parts = db_url.split("@")
    user = parts[0] if parts[0] else "paperpal"
    
    host_db = parts[1].split("/")
    host_port = host_db[0].split(":")
    host = host_port[0] if host_port[0] else "localhost"
    port = int(host_port[1]) if len(host_port) > 1 else 3307
    
    database = host_db[1].split("?")[0] if len(host_db) > 1 else "paperpal"
    
    try:
        # Connect to MySQL
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            database=database,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        print("Connected to MySQL database successfully!")
        
        # Check if columns already exist
        cursor.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'research_papers'
            AND COLUMN_NAME IN ('methodology', 'conclusion')
        """, (database,))
        
        existing_columns = [row[0] for row in cursor.fetchall()]
        print(f"Existing columns found: {existing_columns}")
        
        # Add methodology column if it doesn't exist
        if 'methodology' not in existing_columns:
            print("Adding methodology column...")
            cursor.execute("""
                ALTER TABLE research_papers 
                ADD COLUMN methodology TEXT DEFAULT NULL
            """)
            print("✓ Added methodology column")
        else:
            print("✓ Methodology column already exists")
        
        # Add conclusion column if it doesn't exist  
        if 'conclusion' not in existing_columns:
            print("Adding conclusion column...")
            cursor.execute("""
                ALTER TABLE research_papers 
                ADD COLUMN conclusion TEXT DEFAULT NULL
            """)
            print("✓ Added conclusion column")
        else:
            print("✓ Conclusion column already exists")
        
        # Commit the changes
        connection.commit()
        print("✓ Database migration completed successfully!")
        
        # Verify the columns were added
        cursor.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'research_papers'
            ORDER BY ORDINAL_POSITION
        """, (database,))
        
        all_columns = [row[0] for row in cursor.fetchall()]
        print(f"All columns in research_papers table: {all_columns}")
        
    except Exception as e:
        print(f"❌ Database migration failed: {e}")
        return False
    
    finally:
        if 'connection' in locals():
            connection.close()
            print("Database connection closed")
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("🔄 PaperPal Database Migration")
    print("=" * 60)
    print("Adding methodology and conclusion columns...")
    print()
    
    success = migrate_database()
    
    if success:
        print()
        print("✅ Migration completed! You can now restart the Flask server.")
        print("The home page should work properly now.")
    else:
        print()
        print("❌ Migration failed. Please check the error messages above.")