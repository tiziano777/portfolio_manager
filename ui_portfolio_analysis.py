# ui_portfolio_analysis.py
"""
Modulo per la gestione dell'interfacce di analisi aggregata del portafoglio.
Visualizza allocazioni, costi e metriche aggregate.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from instrument_manager import get_portfolio_aggregated_data


def render_cost_metrics(aggregated_data):
    """
    Renderizza le metriche sui costi del portafoglio.
    """
    st.markdown("### 💰 Costi del Portafoglio")
    
    # Prima riga: Costi totali
    st.markdown("#### Costi Totali (Intero Portafoglio)")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("TER Medio Totale", f"{aggregated_data['avg_ter']:.2f}%")
    with col2:
        st.metric("TCO Medio Totale", f"{aggregated_data['avg_tco']:.2f}%")
    
    st.markdown("---")
    
    # Seconda riga: Costi equity vs non-equity
    st.markdown("#### Costi per Tipologia Asset")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("TER Parte Azionaria", f"{aggregated_data['equity_avg_ter']:.2f}%")
    with col2:
        st.metric("TCO Parte Azionaria", f"{aggregated_data['equity_avg_tco']:.2f}%")
    with col3:
        st.metric("TER Parte Non-Azionaria", f"{aggregated_data['non_equity_avg_ter']:.2f}%")
    with col4:
        st.metric("TCO Parte Non-Azionaria", f"{aggregated_data['non_equity_avg_tco']:.2f}%")
    
    # Info aggiuntiva sui valori
    equity_pct = (aggregated_data['equity_value'] / aggregated_data['total_value'] * 100) if aggregated_data['total_value'] > 0 else 0
    non_equity_pct = (aggregated_data['non_equity_value'] / aggregated_data['total_value'] * 100) if aggregated_data['total_value'] > 0 else 0
    
    col1, col2 = st.columns(2)
    with col1:
        st.caption(f"Valore parte azionaria: €{aggregated_data['equity_value']:,.2f} ({equity_pct:.1f}%)")
    with col2:
        st.caption(f"Valore parte non-azionaria: €{aggregated_data['non_equity_value']:,.2f} ({non_equity_pct:.1f}%)")


def render_geographic_allocation(aggregated_data):
    """
    Renderizza la visualizzazione dell'allocazione geografica.
    """
    if not aggregated_data['geographic_allocations']:
        st.info("Nessuna allocazione geografica configurata. Compila i dettagli degli strumenti azionari.")
        return
    
    st.markdown("### 🌍 Allocazione Geografica Aggregata (Solo Equity)")
    
    geo_df = pd.DataFrame([
        {'Area': area, 'Peso (%)': weight}
        for area, weight in aggregated_data['geographic_allocations'].items()
    ]).sort_values('Peso (%)', ascending=False)
    
    # Identifica le aree principali (top 5) e raggruppa le altre
    if len(geo_df) > 8:
        top_areas = geo_df.head(7).copy()
        other_weight = geo_df.tail(len(geo_df) - 7)['Peso (%)'].sum()
        if other_weight > 0:
            other_row = pd.DataFrame([{'Area': 'Altri', 'Peso (%)': other_weight}])
            geo_df_display = pd.concat([top_areas, other_row], ignore_index=True)
        else:
            geo_df_display = top_areas
    else:
        geo_df_display = geo_df
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Grafico a barre orizzontali
        fig_geo = px.bar(
            geo_df_display,
            y='Area',
            x='Peso (%)',
            title='Distribuzione Geografica del Portafoglio',
            color='Peso (%)',
            color_continuous_scale='Blues',
            orientation='h'
        )
        fig_geo.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            height=400
        )
        st.plotly_chart(fig_geo, use_container_width=True)
    
    with col2:
        st.markdown("**Dettaglio Completo**")
        st.dataframe(
            geo_df.style.format({'Peso (%)': '{:.2f}%'}),
            use_container_width=True,
            hide_index=True,
            height=400
        )
    
    # Mostra totale
    total_geo = geo_df['Peso (%)'].sum()
    if total_geo < 95:
        st.warning(f"⚠️ Allocazione geografica totale: {total_geo:.1f}% - Potrebbero mancare dati")
    else:
        st.success(f"✅ Allocazione geografica totale: {total_geo:.1f}%")


def render_sector_allocation(aggregated_data):
    """
    Renderizza la visualizzazione dell'allocazione settoriale.
    """
    if not aggregated_data['sector_allocations']:
        st.info("Nessuna allocazione settoriale configurata. Compila i dettagli degli strumenti azionari.")
        return
    
    st.markdown("### 🏭 Allocazione Settoriale Aggregata (Solo Equity)")
    
    sector_df = pd.DataFrame([
        {'Settore': sector, 'Peso (%)': weight}
        for sector, weight in aggregated_data['sector_allocations'].items()
    ]).sort_values('Peso (%)', ascending=False)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Grafico a torta
        fig_sector = px.pie(
            sector_df,
            values='Peso (%)',
            names='Settore',
            title='Distribuzione Settoriale del Portafoglio',
            hole=0.4  # Crea un grafico a ciambella
        )
        fig_sector.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Peso: %{value:.2f}%<extra></extra>'
        )
        fig_sector.update_layout(height=500)
        st.plotly_chart(fig_sector, use_container_width=True)
    
    with col2:
        st.markdown("**Dettaglio Completo**")
        st.dataframe(
            sector_df.style.format({'Peso (%)': '{:.2f}%'}),
            use_container_width=True,
            hide_index=True,
            height=500
        )
    
    # Mostra totale
    total_sector = sector_df['Peso (%)'].sum()
    if total_sector < 95:
        st.warning(f"⚠️ Allocazione settoriale totale: {total_sector:.1f}% - Potrebbero mancare dati")
    else:
        st.success(f"✅ Allocazione settoriale totale: {total_sector:.1f}%")


def render_factor_allocation(aggregated_data, factors_vocab):
    """
    Renderizza la visualizzazione dell'allocazione fattoriale.
    """
    if not aggregated_data['factor_allocations']:
        st.info("Nessuna allocazione fattoriale configurata. Compila i dettagli degli strumenti azionari.")
        return
    
    st.markdown("### 📊 Esposizione Fattoriale Aggregata (Solo Equity)")
    
    factor_df = pd.DataFrame([
        {'Fattore': factor, 'Peso (%)': weight}
        for factor, weight in aggregated_data['factor_allocations'].items()
    ]).sort_values('Peso (%)', ascending=False)
    
    # Verifica se ci sono fattori diversi da "Non-factorial"
    has_factors = any(f != 'Non-factorial' for f in factor_df['Fattore'].values)
    
    if not has_factors:
        st.info("Tutti gli strumenti azionari sono classificati come 'Non-factorial'.")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Grafico a barre
        fig_factor = px.bar(
            factor_df,
            x='Fattore',
            y='Peso (%)',
            title='Tilt Fattoriali del Portafoglio',
            color='Peso (%)',
            color_continuous_scale='Greens'
        )
        fig_factor.update_layout(
            xaxis_tickangle=-45,
            height=400
        )
        st.plotly_chart(fig_factor, use_container_width=True)
    
    with col2:
        st.markdown("**Dettaglio Completo**")
        st.dataframe(
            factor_df.style.format({'Peso (%)': '{:.2f}%'}),
            use_container_width=True,
            hide_index=True,
            height=400
        )
    
    # Mostra costi fattoriali se esistono
    factored_pct = (aggregated_data['factored_value'] / aggregated_data['total_value'] * 100) if aggregated_data['total_value'] > 0 else 0
    
    if aggregated_data['factored_value'] > 0:
        st.markdown("---")
        st.markdown("#### 💰 Costi Parte Fattoriale")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("TER Fattoriale", f"{aggregated_data['factored_avg_ter']:.2f}%")
        with col2:
            st.metric("TCO Fattoriale", f"{aggregated_data['factored_avg_tco']:.2f}%")
        with col3:
            st.metric("% Portafoglio", f"{factored_pct:.1f}%")
        
        st.caption(f"Valore parte fattoriale: €{aggregated_data['factored_value']:,.2f}")


def render_portfolio_composition(aggregated_data):
    """
    Renderizza un grafico riassuntivo della composizione del portafoglio.
    """
    st.markdown("### 📊 Composizione Portafoglio")
    
    # Crea dati per il grafico
    composition_data = []
    
    if aggregated_data['equity_value'] > 0:
        composition_data.append({
            'Categoria': 'Azionario',
            'Valore': aggregated_data['equity_value'],
            'Percentuale': (aggregated_data['equity_value'] / aggregated_data['total_value'] * 100)
        })
    
    if aggregated_data['non_equity_value'] > 0:
        composition_data.append({
            'Categoria': 'Non-Azionario',
            'Valore': aggregated_data['non_equity_value'],
            'Percentuale': (aggregated_data['non_equity_value'] / aggregated_data['total_value'] * 100)
        })
    
    if composition_data:
        comp_df = pd.DataFrame(composition_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                comp_df,
                values='Valore',
                names='Categoria',
                title='Asset Allocation Equity vs Non-Equity',
                hole=0.4,
                color_discrete_sequence=['#1f77b4', '#ff7f0e']
            )
            fig.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='<b>%{label}</b><br>Valore: €%{value:,.2f}<br>Percentuale: %{percent}<extra></extra>'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**Dettaglio Numerico**")
            for item in composition_data:
                st.markdown(f"**{item['Categoria']}**")
                st.write(f"- Valore: €{item['Valore']:,.2f}")
                st.write(f"- Percentuale: {item['Percentuale']:.2f}%")
                st.markdown("---")


def render_aggregated_analysis_tab(portfolio_id, assets):
    """
    Renderizza il tab completo per l'analisi aggregata del portafoglio.
    
    Args:
        portfolio_id: ID del portafoglio
        assets: lista degli asset del portafoglio
    """
    st.subheader("📈 Analisi Aggregata del Portafoglio")
    st.info("Visualizza le allocazioni e i costi aggregati di tutto il portafoglio")
    
    aggregated_data = get_portfolio_aggregated_data(portfolio_id)
    
    if not aggregated_data or aggregated_data['total_value'] <= 0:
        st.warning("Nessun dato disponibile. Configura i dettagli degli strumenti nel tab 'Dettagli Strumenti'.")
        return
    
    # Valore totale del portafoglio
    st.metric(
        "Valore Totale Portafoglio",
        f"€ {aggregated_data['total_value']:,.2f}",
        help="Valore totale calcolato sulla base dei prezzi medi di acquisto"
    )
    
    st.markdown("---")
    
    # Composizione generale
    render_portfolio_composition(aggregated_data)
    
    st.markdown("---")
    
    # Metriche dei costi
    render_cost_metrics(aggregated_data)
    
    st.markdown("---")
    
    # Allocazione geografica
    render_geographic_allocation(aggregated_data)
    
    st.markdown("---")
    
    # Allocazione settoriale
    render_sector_allocation(aggregated_data)
    
    st.markdown("---")
    
    # Allocazione fattoriale
    render_factor_allocation(aggregated_data, [])