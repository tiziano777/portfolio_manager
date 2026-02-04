# instrument_manager.py
import sqlite3
from database import get_connection

# ========== FUNZIONI PER I VOCABOLARI ==========

def get_instrument_types():
    """Recupera tutti i tipi di strumento."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, is_equity FROM instrument_types ORDER BY name")
    types = cursor.fetchall()
    conn.close()
    return types

def get_geographic_areas():
    """Recupera tutte le aree geografiche."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM geographic_areas ORDER BY name")
    areas = cursor.fetchall()
    conn.close()
    return areas

def get_sectors():
    """Recupera tutti i settori."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM sectors ORDER BY name")
    sectors = cursor.fetchall()
    conn.close()
    return sectors

def get_factors():
    """Recupera tutti i fattori."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM factors ORDER BY name")
    factors = cursor.fetchall()
    conn.close()
    return factors

def get_replication_types():
    """Recupera tutti i tipi di replica."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM replication_types ORDER BY name")
    rep_types = cursor.fetchall()
    conn.close()
    return rep_types

# ========== FUNZIONI PER I DETTAGLI STRUMENTO ==========

def get_instrument_details(asset_id):
    """
    Recupera i dettagli di uno strumento finanziario.
    Restituisce: (instrument_detail_id, instrument_type_id, instrument_type_name, 
                  is_equity, ter, tco, replication_type_id, replication_type_name)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            id.id,
            id.instrument_type_id,
            it.name,
            it.is_equity,
            id.ter,
            id.tco,
            id.replication_type_id,
            rt.name
        FROM instrument_details id
        JOIN instrument_types it ON id.instrument_type_id = it.id
        LEFT JOIN replication_types rt ON id.replication_type_id = rt.id
        WHERE id.asset_id = ?
    """, (asset_id,))
    details = cursor.fetchone()
    conn.close()
    return details

def save_instrument_details(asset_id, instrument_type_id, ter, tco, replication_type_id=None):
    """Salva o aggiorna i dettagli base di uno strumento."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Verifica se esistono già dettagli per questo asset
        cursor.execute("SELECT id FROM instrument_details WHERE asset_id = ?", (asset_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Aggiorna
            cursor.execute("""
                UPDATE instrument_details 
                SET instrument_type_id = ?,
                    ter = ?,
                    tco = ?,
                    replication_type_id = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE asset_id = ?
            """, (instrument_type_id, ter, tco, replication_type_id, asset_id))
            detail_id = existing[0]
        else:
            # Inserisce
            cursor.execute("""
                INSERT INTO instrument_details 
                (asset_id, instrument_type_id, ter, tco, replication_type_id)
                VALUES (?, ?, ?, ?, ?)
            """, (asset_id, instrument_type_id, ter, tco, replication_type_id))
            detail_id = cursor.lastrowid
        
        conn.commit()
        return detail_id
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ========== ALLOCAZIONI GEOGRAFICHE ==========

def get_geographic_allocations(instrument_detail_id):
    """Recupera le allocazioni geografiche di uno strumento."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ga.id, ga.name, iga.weight
        FROM instrument_geographic_allocation iga
        JOIN geographic_areas ga ON iga.geographic_area_id = ga.id
        WHERE iga.instrument_detail_id = ?
        ORDER BY iga.weight DESC
    """, (instrument_detail_id,))
    allocations = cursor.fetchall()
    conn.close()
    return allocations

def save_geographic_allocations(instrument_detail_id, allocations):
    """
    Salva le allocazioni geografiche.
    allocations: lista di tuple (geographic_area_id, weight)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Rimuovi le allocazioni esistenti
        cursor.execute("""
            DELETE FROM instrument_geographic_allocation 
            WHERE instrument_detail_id = ?
        """, (instrument_detail_id,))
        
        # Inserisci le nuove allocazioni
        for area_id, weight in allocations:
            if weight > 0:  # Inserisci solo pesi > 0
                cursor.execute("""
                    INSERT INTO instrument_geographic_allocation 
                    (instrument_detail_id, geographic_area_id, weight)
                    VALUES (?, ?, ?)
                """, (instrument_detail_id, area_id, weight))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ========== ALLOCAZIONI SETTORIALI ==========

def get_sector_allocations(instrument_detail_id):
    """Recupera le allocazioni settoriali di uno strumento."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, s.name, isa.weight
        FROM instrument_sector_allocation isa
        JOIN sectors s ON isa.sector_id = s.id
        WHERE isa.instrument_detail_id = ?
        ORDER BY isa.weight DESC
    """, (instrument_detail_id,))
    allocations = cursor.fetchall()
    conn.close()
    return allocations

def save_sector_allocations(instrument_detail_id, allocations):
    """
    Salva le allocazioni settoriali.
    allocations: lista di tuple (sector_id, weight)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Rimuovi le allocazioni esistenti
        cursor.execute("""
            DELETE FROM instrument_sector_allocation 
            WHERE instrument_detail_id = ?
        """, (instrument_detail_id,))
        
        # Inserisci le nuove allocazioni
        for sector_id, weight in allocations:
            if weight > 0:  # Inserisci solo pesi > 0
                cursor.execute("""
                    INSERT INTO instrument_sector_allocation 
                    (instrument_detail_id, sector_id, weight)
                    VALUES (?, ?, ?)
                """, (instrument_detail_id, sector_id, weight))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ========== ALLOCAZIONI FATTORIALI ==========

def get_factor_allocations(instrument_detail_id):
    """Recupera le allocazioni fattoriali di uno strumento."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT f.id, f.name
        FROM instrument_factor_allocation ifa
        JOIN factors f ON ifa.factor_id = f.id
        WHERE ifa.instrument_detail_id = ?
        ORDER BY f.name
    """, (instrument_detail_id,))
    allocations = cursor.fetchall()
    conn.close()
    return allocations

def save_factor_allocations(instrument_detail_id, factor_ids):
    """
    Salva le allocazioni fattoriali.
    factor_ids: lista di factor_id
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Rimuovi le allocazioni esistenti
        cursor.execute("""
            DELETE FROM instrument_factor_allocation 
            WHERE instrument_detail_id = ?
        """, (instrument_detail_id,))
        
        # Inserisci le nuove allocazioni
        for factor_id in factor_ids:
            cursor.execute("""
                INSERT INTO instrument_factor_allocation 
                (instrument_detail_id, factor_id)
                VALUES (?, ?)
            """, (instrument_detail_id, factor_id))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ========== FUNZIONI DI AGGREGAZIONE PER IL PORTAFOGLIO ==========

def get_portfolio_aggregated_data(portfolio_id):
    """
    Recupera i dati aggregati di un portafoglio per l'analisi.
    Restituisce un dizionario con:
    - allocazioni geografiche aggregate
    - allocazioni settoriali aggregate
    - allocazioni fattoriali aggregate
    - TER/TCO medi
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Ottieni tutti gli asset del portafoglio con i loro dettagli
    cursor.execute("""
        SELECT 
            a.id,
            a.ticker,
            a.name,
            a.quantity,
            a.average_price,
            id.id as detail_id,
            it.name as instrument_type,
            it.is_equity,
            id.ter,
            id.tco
        FROM assets a
        LEFT JOIN instrument_details id ON a.id = id.asset_id
        LEFT JOIN instrument_types it ON id.instrument_type_id = it.id
        WHERE a.portfolio_id = ?
    """, (portfolio_id,))
    
    assets_data = cursor.fetchall()
    conn.close()
    
    if not assets_data:
        return None
    
    # Calcola il valore totale e i pesi
    total_value = sum(qty * avg_price for _, _, _, qty, avg_price, _, _, _, _, _ in assets_data)
    
    # Prepara le strutture per l'aggregazione
    geographic_weights = {}
    sector_weights = {}
    factor_weights = {}
    
    total_ter = 0
    total_tco = 0
    total_value_with_costs = 0
    
    equity_ter = 0
    equity_tco = 0
    equity_value = 0
    
    non_equity_ter = 0
    non_equity_tco = 0
    non_equity_value = 0
    
    factored_ter = 0
    factored_tco = 0
    factored_value = 0
    
    for asset in assets_data:
        (asset_id, ticker, name, qty, avg_price, detail_id, 
         instrument_type, is_equity, ter, tco) = asset
        
        asset_value = qty * avg_price
        asset_weight = (asset_value / total_value) if total_value > 0 else 0
        
        # Aggregazione costi
        if ter is not None:
            total_ter += ter * asset_weight
            total_value_with_costs += asset_value
        
        if tco is not None:
            total_tco += tco * asset_weight
        
        # Se è equity, aggiungi ai costi equity
        if is_equity and ter is not None:
            equity_ter += ter * asset_weight
            equity_tco += (tco if tco else 0) * asset_weight
            equity_value += asset_value
        # Se NON è equity, aggiungi ai costi non-equity
        elif not is_equity and ter is not None:
            non_equity_ter += ter * asset_weight
            non_equity_tco += (tco if tco else 0) * asset_weight
            non_equity_value += asset_value
        
        # Se ha dettagli, aggrega le allocazioni
        if detail_id:
            # Geografia
            geo_allocs = get_geographic_allocations(detail_id)
            for _, area_name, weight in geo_allocs:
                if area_name not in geographic_weights:
                    geographic_weights[area_name] = 0
                geographic_weights[area_name] += (weight / 100) * asset_weight * 100
            
            # Settori (solo equity)
            if is_equity:
                sector_allocs = get_sector_allocations(detail_id)
                for _, sector_name, weight in sector_allocs:
                    if sector_name not in sector_weights:
                        sector_weights[sector_name] = 0
                    sector_weights[sector_name] += (weight / 100) * asset_weight * 100
            
            # Fattori (solo equity)
            if is_equity:
                factor_allocs = get_factor_allocations(detail_id)
                is_factored = False
                for _, factor_name in factor_allocs:
                    if factor_name != 'Non-factorial':
                        is_factored = True
                    if factor_name not in factor_weights:
                        factor_weights[factor_name] = 0
                    factor_weights[factor_name] += asset_weight * 100
                
                # Se è fattoriale, aggiungi ai costi fattoriali
                if is_factored and ter is not None:
                    factored_ter += ter * asset_weight
                    factored_tco += (tco if tco else 0) * asset_weight
                    factored_value += asset_value
    
    # Calcola le medie pesate finali
    avg_ter = (total_ter / (total_value_with_costs / total_value)) if total_value_with_costs > 0 else 0
    avg_tco = (total_tco / (total_value_with_costs / total_value)) if total_value_with_costs > 0 else 0
    
    equity_avg_ter = (equity_ter / (equity_value / total_value)) if equity_value > 0 else 0
    equity_avg_tco = (equity_tco / (equity_value / total_value)) if equity_value > 0 else 0
    
    non_equity_avg_ter = (non_equity_ter / (non_equity_value / total_value)) if non_equity_value > 0 else 0
    non_equity_avg_tco = (non_equity_tco / (non_equity_value / total_value)) if non_equity_value > 0 else 0
    
    factored_avg_ter = (factored_ter / (factored_value / total_value)) if factored_value > 0 else 0
    factored_avg_tco = (factored_tco / (factored_value / total_value)) if factored_value > 0 else 0
    
    return {
        'geographic_allocations': geographic_weights,
        'sector_allocations': sector_weights,
        'factor_allocations': factor_weights,
        'avg_ter': avg_ter,
        'avg_tco': avg_tco,
        'equity_avg_ter': equity_avg_ter,
        'equity_avg_tco': equity_avg_tco,
        'non_equity_avg_ter': non_equity_avg_ter,
        'non_equity_avg_tco': non_equity_avg_tco,
        'factored_avg_ter': factored_avg_ter,
        'factored_avg_tco': factored_avg_tco,
        'total_value': total_value,
        'equity_value': equity_value,
        'non_equity_value': non_equity_value,
        'factored_value': factored_value
    }