import sqlite3
import os

def init_db():
    db_path = os.path.join('database', 'smart_room.db')
    schema_path = os.path.join('database', 'schema.sql')
    
    # Create database directory if it doesn't exist
    if not os.path.exists('database'):
        os.makedirs('database')
        
    connection = sqlite3.connect(db_path)
    
    with open(schema_path, 'r') as f:
        connection.executescript(f.read())
        
    connection.commit()
    connection.close()
    print(f"Database initialized at {db_path}")

if __name__ == "__main__":
    init_db()
