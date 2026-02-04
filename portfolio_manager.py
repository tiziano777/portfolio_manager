# portfolio_manager.py
import sqlite3
from database import get_connection

def create_portfolio(portfolio_name):
    """Crea un nuovo portafoglio."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO portfolios (name) VALUES (?)", (portfolio_name,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Il portafoglio esiste già
    finally:
        conn.close()

def add_asset(portfolio_id, isin, ticker, name, quantity, average_price, exchange_code, currency):
    """Aggiunge un nuovo asset o aggiorna un asset esistente in un portafoglio."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Verifica se l'asset esiste già in questo portafoglio
        cursor.execute("""
            SELECT id, quantity, average_price FROM assets 
            WHERE portfolio_id=? AND ticker=?
        """, (portfolio_id, ticker))
        existing_asset = cursor.fetchone()
        
        if existing_asset:
            # Calcola il nuovo prezzo medio e la nuova quantità (operazione di BUY)
            asset_id, old_qty, old_avg = existing_asset
            new_quantity = old_qty + quantity
            new_average_price = ((old_avg * old_qty) + (average_price * quantity)) / new_quantity
            
            cursor.execute("""
                UPDATE assets 
                SET quantity=?, average_price=?
                WHERE id=?
            """, (new_quantity, new_average_price, asset_id))
            
            # Registra la transazione
            cursor.execute("""
                INSERT INTO transactions 
                (portfolio_id, asset_id, isin, ticker, transaction_type, quantity, price)
                VALUES (?, ?, ?, ?, 'BUY', ?, ?)
            """, (portfolio_id, asset_id, isin, ticker, quantity, average_price))
            
        else:
            # Inserisce un nuovo asset
            cursor.execute("""
                INSERT INTO assets 
                (portfolio_id, isin, ticker, name, quantity, average_price, exchange_code, currency)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (portfolio_id, isin, ticker, name, quantity, average_price, exchange_code, currency))
            
            asset_id = cursor.lastrowid
            
            # Registra la transazione
            cursor.execute("""
                INSERT INTO transactions 
                (portfolio_id, asset_id, isin, ticker, transaction_type, quantity, price)
                VALUES (?, ?, ?, ?, 'BUY', ?, ?)
            """, (portfolio_id, asset_id, isin, ticker, quantity, average_price))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def sell_asset(portfolio_id, ticker, quantity_to_sell, sell_price):
    """Gestisce una operazione di VENDITA per un asset."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, quantity, isin FROM assets 
            WHERE portfolio_id=? AND ticker=?
        """, (portfolio_id, ticker))
        existing_asset = cursor.fetchone()
        
        if not existing_asset:
            return False  # Asset non trovato
        
        asset_id, current_quantity, isin = existing_asset
        
        if quantity_to_sell > current_quantity:
            return False  # Tentativo di vendere più di quanto posseduto
        
        new_quantity = current_quantity - quantity_to_sell
        
        if new_quantity == 0:
            # Se la quantità diventa zero, elimina l'asset
            cursor.execute("DELETE FROM assets WHERE id=?", (asset_id,))
        else:
            # Altrimenti, aggiorna la quantità (il prezzo medio rimane lo stesso)
            cursor.execute("UPDATE assets SET quantity=? WHERE id=?", (new_quantity, asset_id))
        
        # Registra la transazione di vendita
        cursor.execute("""
            INSERT INTO transactions 
            (portfolio_id, asset_id, isin, ticker, transaction_type, quantity, price)
            VALUES (?, ?, ?, ?, 'SELL', ?, ?)
        """, (portfolio_id, asset_id, isin, ticker, quantity_to_sell, sell_price))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_portfolio_assets(portfolio_id):
    """Recupera tutti gli asset di un portafoglio."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, isin, ticker, name, quantity, average_price, exchange_code, currency 
        FROM assets WHERE portfolio_id=?
    """, (portfolio_id,))
    assets = cursor.fetchall()
    conn.close()
    return assets

def get_all_portfolios():
    """Recupera tutti i portafogli."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM portfolios ORDER BY created_at DESC")
    portfolios = cursor.fetchall()
    conn.close()
    return portfolios

def get_transaction_history(portfolio_id, limit=50):
    """Recupera la cronologia delle transazioni per un portafoglio."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.transaction_type, t.ticker, t.quantity, t.price, t.transaction_date, a.name
        FROM transactions t
        JOIN assets a ON t.asset_id = a.id
        WHERE t.portfolio_id = ?
        ORDER BY t.transaction_date DESC
        LIMIT ?
    """, (portfolio_id, limit))
    transactions = cursor.fetchall()
    conn.close()
    return transactions

def delete_portfolio(portfolio_id):
    """Elimina un portafoglio e tutti i suoi asset e transazioni."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Elimina le transazioni
        cursor.execute("DELETE FROM transactions WHERE portfolio_id=?", (portfolio_id,))
        # Elimina gli asset
        cursor.execute("DELETE FROM assets WHERE portfolio_id=?", (portfolio_id,))
        # Elimina il portafoglio
        cursor.execute("DELETE FROM portfolios WHERE id=?", (portfolio_id,))
        
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

