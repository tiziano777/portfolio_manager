# database.py
import sqlite3
import streamlit as st

def get_connection():
    """Crea una connessione al database SQLite."""
    return sqlite3.connect('portfolio.db', check_same_thread=False)

def init_db():
    """Inizializza il database creando le tabelle se non esistono."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabella per i portafogli
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS portfolios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabella per gli asset (collegata a un portafoglio)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            portfolio_id INTEGER NOT NULL,
            isin TEXT NOT NULL,
            ticker TEXT NOT NULL,
            name TEXT NOT NULL,
            quantity REAL NOT NULL,
            average_price REAL NOT NULL,
            exchange_code TEXT,
            currency TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (portfolio_id) REFERENCES portfolios (id),
            UNIQUE(portfolio_id, ticker)
        )
    ''')
    
    # Tabella per le transazioni (storico completo)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            portfolio_id INTEGER NOT NULL,
            asset_id INTEGER NOT NULL,
            isin TEXT NOT NULL,
            ticker TEXT NOT NULL,
            transaction_type TEXT NOT NULL, -- 'BUY' or 'SELL'
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (portfolio_id) REFERENCES portfolios (id),
            FOREIGN KEY (asset_id) REFERENCES assets (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Inizializza il database all'avvio
init_db()