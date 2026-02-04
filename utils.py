# utils.py
"""
Modulo con funzioni di utilità, validazioni e helper comuni.
"""

def validate_percentage_sum(values, max_sum=100.0, tolerance=0.01):
    """
    Valida che la somma di valori percentuali non superi un massimo.
    
    Args:
        values: lista di valori numerici
        max_sum: somma massima permessa (default 100.0)
        tolerance: tolleranza per gli errori di arrotondamento (default 0.01)
    
    Returns:
        tuple: (is_valid: bool, total: float, message: str)
    """
    # Verifica se ci sono valori negativi
    if any(v < 0 for v in values):
        total = sum(values)
        return False, total, "I valori percentuali non possono essere negativi"
    
    total = sum(values)
    
    if total > (max_sum + tolerance):
        return False, total, f"La somma ({total:.2f}%) supera il massimo consentito ({max_sum:.2f}%)"
    else:
        return True, total, "OK"


def format_currency(value, symbol="€", decimals=2):
    """
    Formatta un valore numerico come valuta.
    
    Args:
        value: valore numerico
        symbol: simbolo della valuta (default €)
        decimals: numero di decimali (default 2)
    
    Returns:
        str: valore formattato
    """
    return f"{symbol} {value:,.{decimals}f}"


def format_percentage(value, decimals=2, include_sign=False):
    """
    Formatta un valore numerico come percentuale.
    
    Args:
        value: valore numerico (es. 12.34 per 12.34%)
        decimals: numero di decimali (default 2)
        include_sign: se True, include il segno + per valori positivi
    
    Returns:
        str: valore formattato
    """
    sign = "+" if include_sign and value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def safe_division(numerator, denominator, default=0.0):
    """
    Esegue una divisione sicura gestendo la divisione per zero.
    
    Args:
        numerator: numeratore
        denominator: denominatore
        default: valore di default se denominatore è zero
    
    Returns:
        float: risultato della divisione o valore di default
    """
    try:
        return numerator / denominator if denominator != 0 else default
    except (TypeError, ZeroDivisionError):
        return default


def calculate_weighted_average(values, weights):
    """
    Calcola la media ponderata di una lista di valori.
    
    Args:
        values: lista di valori
        weights: lista di pesi (devono avere la stessa lunghezza di values)
    
    Returns:
        float: media ponderata
    """
    if not values or not weights or len(values) != len(weights):
        return 0.0
    
    total_weight = sum(weights)
    if total_weight == 0:
        return 0.0
    
    weighted_sum = sum(v * w for v, w in zip(values, weights))
    return weighted_sum / total_weight


def validate_isin(isin):
    """
    Valida il formato base di un codice ISIN.
    
    Args:
        isin: stringa da validare
    
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    if not isin:
        return False, "ISIN non può essere vuoto"
    
    isin = isin.strip().upper()
    
    if len(isin) != 12:
        return False, "ISIN deve essere di 12 caratteri"
    
    if not isin[:2].isalpha():
        return False, "I primi due caratteri devono essere lettere (codice paese)"
    
    if not isin[2:].isalnum():
        return False, "I caratteri dal 3° in poi devono essere alfanumerici"
    
    return True, "ISIN valido"


def group_by_threshold(items, threshold=5, group_name="Altri"):
    """
    Raggruppa elementi sotto una soglia in una categoria "Altri".
    Utile per semplificare grafici con molte categorie piccole.
    
    Args:
        items: dizionario {nome: valore}
        threshold: soglia minima di valore per non essere raggruppato
        group_name: nome del gruppo "Altri"
    
    Returns:
        dict: dizionario con elementi raggruppati
    """
    result = {}
    other_sum = 0
    
    for name, value in items.items():
        if value >= threshold:
            result[name] = value
        else:
            other_sum += value
    
    if other_sum > 0:
        result[group_name] = other_sum
    
    return result


def get_color_for_value(value, positive_color="#00d100", negative_color="#ff0000"):
    """
    Restituisce un colore basato sul segno del valore.
    
    Args:
        value: valore numerico
        positive_color: colore per valori positivi
        negative_color: colore per valori negativi
    
    Returns:
        str: codice colore hex
    """
    return positive_color if value >= 0 else negative_color


def truncate_text(text, max_length=50, suffix="..."):
    """
    Tronca un testo alla lunghezza massima specificata.
    
    Args:
        text: testo da troncare
        max_length: lunghezza massima
        suffix: suffisso da aggiungere se troncato
    
    Returns:
        str: testo troncato
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def sort_dict_by_value(d, reverse=True):
    """
    Ordina un dizionario per valore.
    
    Args:
        d: dizionario da ordinare
        reverse: se True, ordina in ordine decrescente
    
    Returns:
        dict: dizionario ordinato
    """
    return dict(sorted(d.items(), key=lambda x: x[1], reverse=reverse))


def calculate_portfolio_metrics(total_value, invested_value):
    """
    Calcola metriche base del portafoglio.
    
    Args:
        total_value: valore corrente totale
        invested_value: valore investito totale
    
    Returns:
        dict: dizionario con metriche calcolate
    """
    pnl = total_value - invested_value
    pnl_percentage = safe_division(pnl * 100, invested_value, 0)
    
    return {
        'pnl': pnl,
        'pnl_percentage': pnl_percentage,
        'total_return': pnl_percentage,
        'is_profit': pnl >= 0
    }