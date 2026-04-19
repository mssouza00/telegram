import sqlite3
import os

DB_PATH = os.getenv("DATABASE_PATH", "bot_database.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabela de usuários para salvar chat_id e intervalo de verificação
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            chat_id INTEGER PRIMARY KEY,
            interval_hours INTEGER DEFAULT 2
        )
    ''')
    
    # Tabela de produtos monitorados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            name TEXT NOT NULL,
            target_price REAL NOT NULL,
            FOREIGN KEY (chat_id) REFERENCES users (chat_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_user(chat_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (chat_id) VALUES (?)", (chat_id,))
    conn.commit()
    conn.close()

def update_interval(chat_id, hours):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET interval_hours = ? WHERE chat_id = ?", (hours, chat_id))
    conn.commit()
    conn.close()

def get_user_interval(chat_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT interval_hours FROM users WHERE chat_id = ?", (chat_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 2

def add_product(chat_id, name, target_price):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (chat_id, name, target_price) VALUES (?, ?, ?)", (chat_id, name, target_price))
    conn.commit()
    conn.close()

def list_products(chat_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, target_price FROM products WHERE chat_id = ?", (chat_id,))
    products = cursor.fetchall()
    conn.close()
    return products

def remove_product(chat_id, product_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE chat_id = ? AND id = ?", (chat_id, product_id))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT chat_id, interval_hours FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def get_user_products(chat_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, target_price FROM products WHERE chat_id = ?", (chat_id,))
    products = cursor.fetchall()
    conn.close()
    return products
