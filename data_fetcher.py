# data_fetcher.py
import requests
import streamlit as st
import pandas as pd
from datetime import datetime

@st.cache_data(ttl=86400)  # Cache per 24 ore
def find_eur_ticker(isin):
    """
    Data un'ISIN, cerca il ticker negoziato in Euro.
    Restituisce il ticker in formato 'CODICE.BORSA'
    """
    api_key = st.secrets["eodhd"]["api_key"]
    url = f"https://eodhd.com/api/search/{isin}"
    
    params = {
        'api_token': api_key,
        'fmt': 'json'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            st.error(f"Nessuno strumento trovato per ISIN: {isin}")
            return None
        
        # Cerca ticker in EUR
        eur_tickers = [inst for inst in data if inst.get('Currency') == 'EUR']
        
        # Cerca ticker principale
        primary_ticker = next((inst for inst in data if inst.get('isPrimary')), None)
        
        # Logica di selezione
        chosen_instrument = None
        
        if eur_tickers:
            # Preferisce XETRA se disponibile, altrimenti il primo in EUR
            xetra_ticker = next((inst for inst in eur_tickers if inst.get('Exchange') == 'XETRA'), None)
            chosen_instrument = xetra_ticker or eur_tickers[0]
        elif primary_ticker:
            chosen_instrument = primary_ticker
        else:
            chosen_instrument = data[0]  # Primo disponibile
        
        if chosen_instrument:
            ticker_info = {
                'ticker': f"{chosen_instrument['Code']}.{chosen_instrument['Exchange']}",
                'name': chosen_instrument['Name'],
                'exchange_code': chosen_instrument['Exchange'],
                'currency': chosen_instrument['Currency'],
                'country': chosen_instrument.get('Country', 'N/A'),
                'type': chosen_instrument.get('Type', 'N/A')
            }
            return ticker_info
        else:
            st.error(f"Nessuno strumento valido trovato per ISIN: {isin}")
            return None
            
    except requests.exceptions.RequestException as e:
        st.error(f"Errore di connessione durante la ricerca di {isin}: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Errore imprevisto durante la ricerca di {isin}: {str(e)}")
        return None

@st.cache_data(ttl=3600)  # Cache per 1 ora
def fetch_current_price(ticker):
    """
    Recupera il prezzo corrente per un ticker specifico.
    """
    api_key = st.secrets["eodhd"]["api_key"]
    url = f"https://eodhd.com/api/real-time/{ticker}"
    
    params = {
        'api_token': api_key,
        'fmt': 'json'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if 'close' in data:
            return {
                'price': data['close'],
                'previous_close': data.get('previousClose', data['close']),
                'change': data.get('change', 0),
                'change_percent': data.get('change_p', 0),
                'last_updated': data.get('last_trade_time', datetime.now().isoformat())
            }
        else:
            st.error(f"Dati prezzi non disponibili per {ticker}: {data}")
            return None
            
    except requests.exceptions.RequestException as e:
        st.error(f"Errore di connessione per {ticker}: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Errore imprevisto per {ticker}: {str(e)}")
        return None

def fetch_portfolio_prices(assets):
    """
    Recupera i prezzi per tutti gli asset del portafoglio.
    """
    portfolio_data = []
    
    for asset in assets:
        asset_id, isin, ticker, name, quantity, avg_price, exchange, currency = asset
        
        price_data = fetch_current_price(ticker)
        
        if price_data:
            current_price = price_data['price']
            invested_value = quantity * avg_price
            current_value = quantity * current_price
            pnl = current_value - invested_value
            pnl_percentage = (pnl / invested_value) * 100 if invested_value > 0 else 0
            daily_change = quantity * price_data['change']
            daily_change_percent = (price_data['change'] / price_data['previous_close']) * 100 if price_data['previous_close'] else 0
            
            portfolio_data.append({
                'asset_id': asset_id,
                'isin': isin,
                'ticker': ticker,
                'name': name,
                'quantity': quantity,
                'avg_price': avg_price,
                'current_price': current_price,
                'currency': currency,
                'invested_value': invested_value,
                'current_value': current_value,
                'pnl': pnl,
                'pnl_percentage': pnl_percentage,
                'daily_change': daily_change,
                'daily_change_percent': daily_change_percent,
                'weight': 0  # Sarà calcolato dopo
            })
    
    # Calcola i pesi percentuali
    if portfolio_data:
        total_value = sum(asset['current_value'] for asset in portfolio_data)
        for asset in portfolio_data:
            asset['weight'] = (asset['current_value'] / total_value) * 100 if total_value > 0 else 0
    
    return portfolio_data