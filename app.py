# app.py
import streamlit as st
import pandas as pd
import plotly.express as px

from database import init_db
from portfolio_manager import (
    create_portfolio, add_asset, sell_asset, delete_portfolio,
    get_portfolio_assets, get_all_portfolios, get_transaction_history
)
from data_fetcher import find_eur_ticker, fetch_portfolio_prices
from ui_instrument_details import render_instrument_details_tab
from ui_portfolio_analysis import render_aggregated_analysis_tab

# Configura la pagina
st.set_page_config(
    page_title="Portfolio Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inizializza il database
init_db()

# CSS personalizzato
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .positive { color: #00d100; font-weight: bold; }
    .negative { color: #ff0000; font-weight: bold; }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .instrument-header {
        background-color: #e8f4f8;
        padding: 0.5rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Titolo principale
st.markdown('<h1 class="main-header">💰 Portfolio Tracker</h1>', unsafe_allow_html=True)

# Inizializzazione dello stato della sessione
if 'selected_portfolio_id' not in st.session_state:
    st.session_state.selected_portfolio_id = None
if 'refresh_prices' not in st.session_state:
    st.session_state.refresh_prices = False
if 'show_delete_confirmation' not in st.session_state:
    st.session_state.show_delete_confirmation = False

# Sidebar per la navigazione
with st.sidebar:
    st.title("Navigazione")
    
    # Creazione di un nuovo portafoglio
    with st.form("crea_portafoglio"):
        st.subheader("Crea Nuovo Portafoglio")
        new_portfolio_name = st.text_input("Nome Portafoglio")
        submitted = st.form_submit_button("Crea Portafoglio")
        if submitted and new_portfolio_name:
            if create_portfolio(new_portfolio_name):
                st.success(f"Portafoglio '{new_portfolio_name}' creato!")
                st.rerun()
            else:
                st.error("Errore: Il portafoglio potrebbe già esistere.")
    
    # Selezione del portafoglio attivo
    portfolios = get_all_portfolios()
    if portfolios:
        portfolio_names = {name: id for id, name in portfolios}
        selected_portfolio_name = st.selectbox(
            "Seleziona Portafoglio", 
            options=list(portfolio_names.keys()),
            key="portfolio_selector"
        )
        st.session_state.selected_portfolio_id = portfolio_names[selected_portfolio_name]
        
        # Pulsante per eliminare il portafoglio con conferma
        if st.button("🗑️ Elimina Portafoglio", type="secondary"):
            st.session_state.show_delete_confirmation = True
            st.session_state.portfolio_to_delete = st.session_state.selected_portfolio_id
            st.session_state.portfolio_to_delete_name = selected_portfolio_name
        
        # Mostra conferma eliminazione se richiesto
        if st.session_state.show_delete_confirmation and st.session_state.portfolio_to_delete == st.session_state.selected_portfolio_id:
            st.markdown("---")
            st.markdown('<div class="warning-box">', unsafe_allow_html=True)
            st.warning(f"⚠️ **CONFERMA ELIMINAZIONE**")
            st.error(f"Stai per eliminare il portafoglio: **{st.session_state.portfolio_to_delete_name}**")
            st.write("Questa azione è **IRREVERSIBILE** e cancellerà:")
            st.write("• Tutti gli asset nel portafoglio")
            st.write("• Tutta la cronologia delle transazioni")
            st.write("• Tutti i dati delle performance")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ CONFERMA ELIMINAZIONE", type="primary", use_container_width=True):
                    if delete_portfolio(st.session_state.portfolio_to_delete):
                        st.success("Portafoglio eliminato con successo!")
                        st.session_state.selected_portfolio_id = None
                        st.session_state.show_delete_confirmation = False
                        st.session_state.portfolio_to_delete = None
                        st.rerun()
                    else:
                        st.error("Errore durante l'eliminazione del portafoglio!")
            with col2:
                if st.button("❌ ANNULLA", type="secondary", use_container_width=True):
                    st.session_state.show_delete_confirmation = False
                    st.session_state.portfolio_to_delete = None
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
            
    else:
        st.info("Crea il tuo primo portafoglio per iniziare.")
        st.session_state.selected_portfolio_id = None

# Main content area
if st.session_state.selected_portfolio_id:
    portfolio_id = st.session_state.selected_portfolio_id
    portfolio_name = next(name for id, name in portfolios if id == portfolio_id)
    
    # Se stiamo mostrando la conferma di eliminazione, mostra un avviso anche nel main content
    if st.session_state.show_delete_confirmation and st.session_state.portfolio_to_delete == portfolio_id:
        st.warning(f"⛔ **ELIMINAZIONE IN CORSO** - Stai eliminando il portafoglio: **{portfolio_name}**")
        st.info("Completa l'operazione nella sidebar o annullala.")
    
    else:
        st.header(f"Portafoglio: {portfolio_name}")
        
        # Tab per diverse operazioni
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📊 Dashboard", "➕ Nuovo Acquisto", "➖ Registra Vendita", 
            "📋 Cronologia Transazioni", "🔍 Dettagli Portafoglio",
            "🎯 Dettagli Strumenti", "📈 Analisi Aggregata"
        ])
        
        with tab1:
            st.subheader("Dashboard del Portafoglio")
            
            col1, col2 = st.columns([3, 1])
            with col2:
                if st.button("🔄 Aggiorna Prezzi", use_container_width=True):
                    st.session_state.refresh_prices = True
                    st.rerun()
            
            assets = get_portfolio_assets(portfolio_id)
            if assets:
                # Recupera e mostra i prezzi
                portfolio_data = fetch_portfolio_prices(assets)
                
                if portfolio_data:
                    # Crea DataFrame per visualizzazione
                    df = pd.DataFrame(portfolio_data)
                    
                    # Metriche aggregate
                    total_invested = df['invested_value'].sum()
                    total_current = df['current_value'].sum()
                    total_pnl = total_current - total_invested
                    total_pnl_percentage = (total_pnl / total_invested) * 100 if total_invested > 0 else 0
                    total_daily_change = df['daily_change'].sum()
                    total_daily_change_percent = (total_daily_change / total_current) * 100 if total_current > 0 else 0
                    
                    # Mostra metriche principali
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Totale Investito", f"€ {total_invested:,.2f}")
                    
                    with col2:
                        st.metric("Valore Corrente", f"€ {total_current:,.2f}")
                    
                    with col3:
                        pnl_color = "normal" if total_pnl >= 0 else "inverse"
                        st.metric(
                            "Guadagno/Perdita", 
                            f"€ {total_pnl:,.2f}", 
                            f"{total_pnl_percentage:.2f}%",
                            delta_color=pnl_color
                        )
                    
                    with col4:
                        daily_color = "normal" if total_daily_change >= 0 else "inverse"
                        st.metric(
                            "Variazione Giornaliera",
                            f"€ {total_daily_change:,.2f}",
                            f"{total_daily_change_percent:.2f}%",
                            delta_color=daily_color
                        )
                    
                    # Tabella dettagliata degli asset
                    st.subheader("Dettaglio Asset")
                    
                    display_df = df[[
                        'ticker', 'name', 'quantity', 'avg_price', 'current_price',
                        'currency', 'current_value', 'pnl', 'pnl_percentage', 'weight'
                    ]].copy()
                    
                    display_df.columns = [
                        'Ticker', 'Nome', 'Quantità', 'Prezzo Medio', 'Prezzo Corrente',
                        'Valuta', 'Valore Corrente', 'P&L', 'P&L %', 'Peso %'
                    ]
                    
                    # Formatta i numeri
                    for col in ['Prezzo Medio', 'Prezzo Corrente', 'Valore Corrente', 'P&L']:
                        display_df[col] = display_df[col].apply(lambda x: f"€ {x:,.2f}")
                    
                    display_df['P&L %'] = display_df['P&L %'].apply(lambda x: f"{x:.2f}%")
                    display_df['Peso %'] = display_df['Peso %'].apply(lambda x: f"{x:.1f}%")
                    
                    st.dataframe(display_df, use_container_width=True)
                    
                    # Grafici
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Grafico a torta per allocazione
                        fig_pie = px.pie(
                            df, 
                            values='current_value', 
                            names='name',
                            title='Allocazione del Portafoglio per Asset',
                            hover_data=['ticker']
                        )
                        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                        st.plotly_chart(fig_pie, use_container_width=True)
                    
                    with col2:
                        # Grafico a barre per P&L
                        fig_bar = px.bar(
                            df,
                            x='name',
                            y='pnl_percentage',
                            title='Performance per Asset (%)',
                            color='pnl_percentage',
                            color_continuous_scale=['red', 'green']
                        )
                        fig_bar.update_layout(xaxis_title='Asset', yaxis_title='P&L %')
                        st.plotly_chart(fig_bar, use_container_width=True)
                    
            else:
                st.info("Nessun asset trovato in questo portafoglio. Aggiungi il primo acquisto!")
        
        with tab2:
            st.subheader("Aggiungi Operazione di Acquisto")
            
            with st.form("buy_form", clear_on_submit=True):
                isin = st.text_input("ISIN dello Strumento*", 
                                   help="Es: US0378331005 per Apple").strip().upper()
                
                col1, col2 = st.columns(2)
                with col1:
                    quantity = st.number_input("Quantità*", min_value=0.0001, step=0.0001, format="%.4f")
                with col2:
                    price = st.number_input("Prezzo di Acquisto per Share (€)*", min_value=0.0, step=0.01, format="%.2f")
                
                submitted_buy = st.form_submit_button("Aggiungi Acquisto")
                
                if submitted_buy:
                    if not isin or quantity <= 0 or price <= 0:
                        st.error("Per favore compila tutti i campi obbligatori (*)")
                    else:
                        with st.spinner("Ricerca strumento finanziario..."):
                            ticker_info = find_eur_ticker(isin)
                            
                            if ticker_info:
                                success = add_asset(
                                    portfolio_id, 
                                    isin, 
                                    ticker_info['ticker'],
                                    ticker_info['name'],
                                    quantity, 
                                    price,
                                    ticker_info['exchange_code'],
                                    ticker_info['currency']
                                )
                                
                                if success:
                                    st.success(f"Acquisto di {quantity} share di {ticker_info['name']} aggiunto al portafoglio!")
                                    st.session_state.refresh_prices = True
                                else:
                                    st.error("Errore durante l'aggiunta dell'acquisto.")
                            else:
                                st.error("Impossibile trovare lo strumento finanziario. Verifica l'ISIN.")
        
        with tab3:
            st.subheader("Registra Operazione di Vendita")
            
            assets = get_portfolio_assets(portfolio_id)
            if assets:
                asset_tickers = [f"{ticker} - {name}" for _, _, ticker, name, _, _, _, _ in assets]
                selected_asset = st.selectbox("Seleziona Asset da Vendere", options=asset_tickers, key="sell_select")
                
                if selected_asset:
                    selected_ticker = selected_asset.split(' - ')[0]
                    
                    # Trova la quantità corrente dell'asset selezionato
                    current_quantity = next((qty for _, _, ticker, _, qty, _, _, _ in assets if ticker == selected_ticker), 0)
                    current_asset_name = next((name for _, _, ticker, name, _, _, _, _ in assets if ticker == selected_ticker), "")
                    
                    st.write(f"**Asset selezionato:** {current_asset_name}")
                    st.write(f"**Quantità corrente posseduta:** {current_quantity:.4f}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        sell_quantity = st.number_input("Quantità da Vendere*", 
                                                       min_value=0.0001, 
                                                       max_value=float(current_quantity), 
                                                       step=0.0001, 
                                                       format="%.4f")
                    with col2:
                        sell_price = st.number_input("Prezzo di Vendita per Share (€)*", 
                                                   min_value=0.0, step=0.01, format="%.2f")
                    
                    if st.button("Conferma Vendita", type="primary"):
                        if sell_quantity > 0 and sell_price > 0:
                            if sell_asset(portfolio_id, selected_ticker, sell_quantity, sell_price):
                                st.success(f"Vendita di {sell_quantity} share di {current_asset_name} registrata!")
                                st.session_state.refresh_prices = True
                                st.rerun()
                            else:
                                st.error("Errore durante la registrazione della vendita.")
                        else:
                            st.error("Inserisci una quantità e un prezzo validi.")
            else:
                st.info("Nessun asset disponibile per la vendita in questo portafoglio.")
        
        with tab4:
            st.subheader("Cronologia Transazioni")
            
            transactions = get_transaction_history(portfolio_id)
            if transactions:
                trans_df = pd.DataFrame(transactions, columns=[
                    'Tipo', 'Ticker', 'Quantità', 'Prezzo', 'Data', 'Nome'
                ])
                
                # Formatta la data
                trans_df['Data'] = pd.to_datetime(trans_df['Data']).dt.strftime('%d/%m/%Y %H:%M')
                
                # Formatta i prezzi
                trans_df['Prezzo'] = trans_df['Prezzo'].apply(lambda x: f"€ {x:,.2f}")
                
                # Colora le righe
                def color_transaction_type(val):
                    color = 'green' if val == 'BUY' else 'red'
                    return f'color: {color}'
                
                styled_df = trans_df.style.applymap(color_transaction_type, subset=['Tipo'])
                st.dataframe(styled_df, use_container_width=True)
            else:
                st.info("Nessuna transazione registrata per questo portafoglio.")
        
        with tab5:
            st.subheader("Analisi Dettagliata del Portafoglio")
            
            assets = get_portfolio_assets(portfolio_id)
            if assets:
                portfolio_data = fetch_portfolio_prices(assets)
                
                if portfolio_data:
                    df = pd.DataFrame(portfolio_data)
                    
                    # Statistiche di rischio
                    total_volatility = df['daily_change_percent'].std()
                    portfolio_beta = 1.0  # Placeholder - calcolo semplificato
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Volatilità Giornaliera Stimata", f"{total_volatility:.2f}%")
                    
                    with col2:
                        st.metric("Beta del Portafoglio", f"{portfolio_beta:.2f}")
                    
                    with col3:
                        sharpe_ratio = (df['pnl_percentage'].mean() / total_volatility) if total_volatility > 0 else 0
                        st.metric("Sharpe Ratio", f"{sharpe_ratio:.2f}")
                    
                    # Dettaglio per asset
                    st.subheader("Dettaglio Tecnico per Asset")
                    
                    tech_df = df[['name', 'ticker', 'daily_change_percent', 'pnl_percentage', 'weight']].copy()
                    tech_df.columns = ['Nome', 'Ticker', 'Var. Giornaliera %', 'P&L %', 'Peso %']
                    tech_df['Var. Giornaliera %'] = tech_df['Var. Giornaliera %'].apply(lambda x: f"{x:.2f}%")
                    tech_df['P&L %'] = tech_df['P&L %'].apply(lambda x: f"{x:.2f}%")
                    tech_df['Peso %'] = tech_df['Peso %'].apply(lambda x: f"{x:.1f}%")
                    
                    st.dataframe(tech_df, use_container_width=True)
        
        with tab6:
            # Usa il modulo refactorizzato per i dettagli strumenti
            assets = get_portfolio_assets(portfolio_id)
            render_instrument_details_tab(portfolio_id, assets)
        
        with tab7:
            # Usa il modulo refactorizzato per l'analisi aggregata
            assets = get_portfolio_assets(portfolio_id)
            render_aggregated_analysis_tab(portfolio_id, assets)

else:
    # Schermata di benvenuto
    st.markdown("""
    ## Benvenuto nel tuo Portfolio Tracker Personale! 📈
    
    Questo strumento ti permette di:
    
    - ✅ **Creare e gestire** multipli portafogli
    - 💰 **Tracciare** acquisti e vendite di azioni ed ETF
    - 📊 **Monitorare** le performance in tempo reale
    - 🌍 **Utilizzare quotazioni in Euro** per i tuoi investimenti
    - 📈 **Visualizzare** analisi e grafici del portafoglio
    - 🎯 **Configurare dettagli** degli strumenti (allocazioni, costi, fattori)
    - 📊 **Analizzare allocazioni aggregate** per geografia, settore e fattori
    
    ### Per iniziare:
    1. Crea un nuovo portafoglio dalla sidebar 👈
    2. Aggiungi il tuo primo acquisto
    3. Configura i dettagli degli strumenti
    4. Monitora le tue performance e allocazioni!
    
    *I dati dei prezzi sono forniti da EODHD APIs*
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Portfolio Tracker v2.1 - Refactorizzato e Modulare - Realizzato con Streamlit e EODHD API"
    "</div>",
    unsafe_allow_html=True
)