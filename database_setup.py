import sqlite3

def setup_database():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor() #cursor allows us to execute SQL commands.
    print("Database connected. Creating tables...")

    # --- VIRTUAL TRADING SIMULATOR TABLES ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS portfolios (
        user_id INTEGER PRIMARY KEY,
        cash_balance REAL NOT NULL DEFAULT 100000.00,
        total_value REAL NOT NULL DEFAULT 100000.00
    );
    """)

    #This table will log every single buy or sell action a user makes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trades (
        trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        stock_ticker TEXT NOT NULL,
        trade_type TEXT NOT NULL, -- 'BUY' or 'SELL'
        quantity INTEGER NOT NULL,
        price_per_share REAL NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES portfolios (user_id)
    );
    """)

    # --- USER PROGRESS & GAMIFICATION TABLES ---
    #This table stores basic user information.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL
    );
    """)

    #This table tracks completed lessons and quiz scores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS progress (
        progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_id INTEGER,
        item_type TEXT, -- 'lesson' or 'quiz'
        score REAL,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    );
    """)

    #This table will link users to the badges they've earned
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_badges (
        user_badge_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        badge_name TEXT NOT NULL,
        earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    );
    """)

    print("Tables created successfully!")
    conn.commit()
    conn.close() 
    print("Database connection closed.")


#This part makes the script runnable from the command line.
if __name__ == '__main__':
    setup_database()