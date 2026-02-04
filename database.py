# database.py
import sqlite3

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
    
    # ========== NUOVE TABELLE PER DETTAGLI STRUMENTI ==========
    #cursor.execute('''DROP TABLE IF EXISTS instrument_types;''')
    #cursor.execute('''DROP TABLE IF EXISTS geographic_areas;''')
    #cursor.execute('''DROP TABLE IF EXISTS sectors;''')
    #cursor.execute('''DROP TABLE IF EXISTS factors;''')
    #cursor.execute('''DROP TABLE IF EXISTS replication_types;''')
    #cursor.execute('''DROP TABLE IF EXISTS instrument_details;''')
    #cursor.execute('''DROP TABLE IF EXISTS instrument_geographic_allocation;''')
    #cursor.execute('''DROP TABLE IF EXISTS instrument_sector_allocation;''')
    #cursor.execute('''DROP TABLE IF EXISTS instrument_factor_allocation;''')
    
    # Tabella vocabolario: Tipi di strumento (Asset Class Macro)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instrument_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            is_equity BOOLEAN DEFAULT 0
        )
    ''')
    
    # Tabella vocabolario: Aree geografiche
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS geographic_areas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Tabella vocabolario: Settori
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sectors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Tabella vocabolario: Fattori
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS factors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Tabella vocabolario: Tipi di replica
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS replication_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Tabella principale: Dettagli strumento
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instrument_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER UNIQUE NOT NULL,
            instrument_type_id INTEGER NOT NULL,
            ter REAL,
            tco REAL,
            replication_type_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE,
            FOREIGN KEY (instrument_type_id) REFERENCES instrument_types (id),
            FOREIGN KEY (replication_type_id) REFERENCES replication_types (id)
        )
    ''')
    
    # Tabella: Allocazione geografica (many-to-many con pesi)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instrument_geographic_allocation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instrument_detail_id INTEGER NOT NULL,
            geographic_area_id INTEGER NOT NULL,
            weight REAL NOT NULL CHECK(weight >= 0 AND weight <= 100),
            FOREIGN KEY (instrument_detail_id) REFERENCES instrument_details (id) ON DELETE CASCADE,
            FOREIGN KEY (geographic_area_id) REFERENCES geographic_areas (id),
            UNIQUE(instrument_detail_id, geographic_area_id)
        )
    ''')
    
    # Tabella: Allocazione settoriale (many-to-many con pesi)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instrument_sector_allocation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instrument_detail_id INTEGER NOT NULL,
            sector_id INTEGER NOT NULL,
            weight REAL NOT NULL CHECK(weight >= 0 AND weight <= 100),
            FOREIGN KEY (instrument_detail_id) REFERENCES instrument_details (id) ON DELETE CASCADE,
            FOREIGN KEY (sector_id) REFERENCES sectors (id),
            UNIQUE(instrument_detail_id, sector_id)
        )
    ''')
    
    # Tabella: Allocazione fattoriale (many-to-many)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instrument_factor_allocation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instrument_detail_id INTEGER NOT NULL,
            factor_id INTEGER NOT NULL,
            FOREIGN KEY (instrument_detail_id) REFERENCES instrument_details (id) ON DELETE CASCADE,
            FOREIGN KEY (factor_id) REFERENCES factors (id),
            UNIQUE(instrument_detail_id, factor_id)
        )
    ''')
    
    conn.commit()
    
    # Popola i vocabolari se vuoti
    _populate_vocabularies(cursor, conn)
    
    conn.close()

def _populate_vocabularies(cursor, conn):
    """Popola le tabelle dei vocabolari con i valori predefiniti."""
    
    # Tipi di strumento
    instrument_types = [
        ('ETF azionario core', 1),
        ('ETF obbligazionario Govt', 0),
        ('ETF obbligazionario Corporate', 0),
        ('ETF obbligazionario High Yield', 0),
        ('ETF obbligazionario Inflation Linked', 0),
        ('ETF obbligazionario Emerging Markets', 0),
        ('ETF azionario geografico', 1),
        ('ETF azionario settoriale', 1),
        ('ETF azionario fattoriale', 1),
        ('ETF Put write', 0),
        ('ETF managed futures', 0),
        ('Gold', 0),
        ('Stock', 1),
        ('ETF REIT', 1),
        ('ETF commodities', 0),
        ('ETF Alternative Risk Premia ARP', 0)
    ]
    
    cursor.execute("SELECT COUNT(*) FROM instrument_types")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO instrument_types (name, is_equity) VALUES (?, ?)",
            instrument_types
        )
    
    # Aree geografiche
    geographic_areas = [
        'USA', 'Japan', 'UK', 'China',
        'Italy', 'Germany', 'France', 'Ireland', 'Spain', 'Netherlands',
        'Belgio', 'Luxembourg', 'Canada', 'Australia', 'Greece',
        'Switzerland', 'Mexico', 'Brasil', 'Africa', 'Others', 'South Korea', 'Taiwan', 'India'
    ]
    
    cursor.execute("SELECT COUNT(*) FROM geographic_areas")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO geographic_areas (name) VALUES (?)",
            [(area,) for area in geographic_areas]
        )
    
    # Settori
    sectors = [
        'Financials', 'Technology', 'Consumer Discretionary', 'Health Care',
        'Consumer Staples', 'Energy', 'Utilities', 'Industrials',
        'Basic Materials', 'Real Estate', 'Telecommunication', 'Other'
    ]
    
    cursor.execute("SELECT COUNT(*) FROM sectors")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO sectors (name) VALUES (?)",
            [(sector,) for sector in sectors]
        )
    
    # Fattori
    factors = [
        'Value', 'Momentum', 'Quality', 'Size (Small Cap)',
        'Low Volatility', 'High-Dividend', 'Non-factorial'
    ]
    
    cursor.execute("SELECT COUNT(*) FROM factors")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO factors (name) VALUES (?)",
            [(factor,) for factor in factors]
        )
    
    # Tipi di replica
    replication_types = [
        'Fisica', 'Swap', 'Ibrido'
    ]
    
    cursor.execute("SELECT COUNT(*) FROM replication_types")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO replication_types (name) VALUES (?)",
            [(rep_type,) for rep_type in replication_types]
        )
    
    conn.commit()

# Inizializza il database all'avvio
init_db()