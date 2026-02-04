# ui_instrument_details.py
"""
Modulo per la gestione dell'interfaccia dei dettagli strumenti.
Separa la logica di presentazione dal file principale app.py
"""

import streamlit as st
from instrument_manager import (
    get_instrument_types, get_geographic_areas, get_sectors, 
    get_factors, get_replication_types, get_instrument_details,
    save_instrument_details, get_geographic_allocations,
    save_geographic_allocations, get_sector_allocations,
    save_sector_allocations, get_factor_allocations,
    save_factor_allocations
)


def validate_allocations(allocations, allocation_type=""):
    """
    Valida che la somma delle allocazioni non superi 100%.
    
    Args:
        allocations: lista di tuple (id, weight)
        allocation_type: stringa descrittiva del tipo (es. "geografica")
    
    Returns:
        tuple: (is_valid, total_weight, error_message)
    """
    total_weight = sum(weight for _, weight in allocations)
    
    if total_weight > 100:
        return False, total_weight, f"La somma dell'allocazione {allocation_type} è {total_weight:.1f}% (massimo 100%)"
    
    return True, total_weight, None


def render_base_instrument_info(asset_id, existing_details, instrument_types, replication_types):
    """
    Renderizza i campi base delle informazioni dello strumento.
    
    Returns:
        dict: dizionario con i valori selezionati
    """
    st.subheader("📋 Informazioni Base")
    
    # Prepara i dati per i selectbox
    inst_type_dict = {name: (id, is_equity) for id, name, is_equity in instrument_types}
    inst_type_names = list(inst_type_dict.keys())
    
    rep_type_dict = {name: id for id, name in replication_types}
    rep_type_names = list(rep_type_dict.keys())
    
    # Determina i valori di default
    default_inst_type_idx = 0
    default_ter = 0.0
    default_tco = 0.0
    default_rep_type_idx = 0
    
    if existing_details:
        # existing_details: (detail_id, inst_type_id, inst_type_name, is_equity, ter, tco, rep_type_id, rep_type_name)
        try:
            default_inst_type_idx = inst_type_names.index(existing_details[2])
        except (ValueError, IndexError):
            pass
        
        default_ter = float(existing_details[4]) if existing_details[4] else 0.0
        default_tco = float(existing_details[5]) if existing_details[5] else 0.0
        
        if existing_details[7]:
            try:
                default_rep_type_idx = rep_type_names.index(existing_details[7])
            except (ValueError, IndexError):
                pass
    
    # Tipo di strumento
    selected_inst_type = st.selectbox(
        "Tipo di Strumento*",
        options=inst_type_names,
        index=default_inst_type_idx,
        key=f"inst_type_{asset_id}",
        help="Seleziona la categoria dello strumento finanziario"
    )
    
    selected_inst_type_id, is_equity = inst_type_dict[selected_inst_type]
    
    # TER e TCO
    col1, col2 = st.columns(2)
    with col1:
        ter = st.number_input(
            "TER (Total Expense Ratio) %*",
            min_value=0.0,
            max_value=10.0,
            value=default_ter,
            step=0.01,
            format="%.2f",
            key=f"ter_{asset_id}",
            help="Spese annue di gestione dello strumento"
        )
    with col2:
        tco = st.number_input(
            "TCO (Total Cost of Ownership) %*",
            min_value=0.0,
            max_value=10.0,
            value=default_tco,
            step=0.01,
            format="%.2f",
            key=f"tco_{asset_id}",
            help="Costo totale stimato inclusi spread e commissioni"
        )
    
    # Tipo di replica
    selected_rep_type = st.selectbox(
        "Tipo di Replica",
        options=rep_type_names,
        index=default_rep_type_idx,
        key=f"rep_type_{asset_id}",
        help="Metodo di replica dell'indice (se applicabile)"
    )
    
    selected_rep_type_id = rep_type_dict[selected_rep_type]
    
    return {
        'instrument_type_id': selected_inst_type_id,
        'is_equity': is_equity,
        'ter': ter,
        'tco': tco,
        'replication_type_id': selected_rep_type_id
    }


def render_geographic_allocation(asset_id, detail_id, geographic_areas):
    """
    Renderizza la sezione per l'allocazione geografica.
    
    Returns:
        list: lista di tuple (area_id, weight)
    """
    st.markdown("**🌍 Allocazione Geografica**")
    st.caption("Inserisci i pesi percentuali per area geografica (somma non deve superare 100%)")
    
    # Recupera allocazioni esistenti
    existing_geo = []
    existing_geo_dict = {}
    
    if detail_id:
        existing_geo = get_geographic_allocations(detail_id)
        existing_geo_dict = {geo_id: weight for geo_id, _, weight in existing_geo}
    
    geo_allocations = []
    
    # Crea 3 colonne per una migliore organizzazione
    num_areas = len(geographic_areas)
    areas_per_col = (num_areas + 2) // 3  # Arrotonda per eccesso
    
    cols = st.columns(3)
    
    for idx, (geo_id, geo_name) in enumerate(geographic_areas):
        col_idx = idx // areas_per_col
        if col_idx >= 3:  # Sicurezza
            col_idx = 2
        
        with cols[col_idx]:
            default_weight = existing_geo_dict.get(geo_id, 0.0)
            weight = st.number_input(
                f"{geo_name} (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(default_weight),
                step=0.5,
                key=f"geo_{asset_id}_{geo_id}",
                help=f"Peso percentuale per {geo_name}"
            )
            if weight > 0:
                geo_allocations.append((geo_id, weight))
    
    # Mostra il totale
    total_geo_weight = sum(w for _, w in geo_allocations)
    
    if total_geo_weight > 0:
        if total_geo_weight > 100:
            st.error(f"⚠️ Totale: {total_geo_weight:.1f}% - Supera il 100%!")
        elif total_geo_weight < 95:
            st.warning(f"ℹ️ Totale: {total_geo_weight:.1f}% - Considera di completare al 100%")
        else:
            st.success(f"✅ Totale: {total_geo_weight:.1f}%")
    
    return geo_allocations


def render_sector_allocation(asset_id, detail_id, sectors):
    """
    Renderizza la sezione per l'allocazione settoriale.
    
    Returns:
        list: lista di tuple (sector_id, weight)
    """
    st.markdown("**🏭 Allocazione Settoriale**")
    st.caption("Inserisci i pesi percentuali per settore (somma non deve superare 100%)")
    
    # Recupera allocazioni esistenti
    existing_sectors = []
    existing_sector_dict = {}
    
    if detail_id:
        existing_sectors = get_sector_allocations(detail_id)
        existing_sector_dict = {sector_id: weight for sector_id, _, weight in existing_sectors}
    
    sector_allocations = []
    
    # Crea 3 colonne per una migliore organizzazione
    num_sectors = len(sectors)
    sectors_per_col = (num_sectors + 2) // 3
    
    cols = st.columns(3)
    
    for idx, (sector_id, sector_name) in enumerate(sectors):
        col_idx = idx // sectors_per_col
        if col_idx >= 3:
            col_idx = 2
        
        with cols[col_idx]:
            default_weight = existing_sector_dict.get(sector_id, 0.0)
            weight = st.number_input(
                f"{sector_name} (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(default_weight),
                step=0.5,
                key=f"sector_{asset_id}_{sector_id}",
                help=f"Peso percentuale per {sector_name}"
            )
            if weight > 0:
                sector_allocations.append((sector_id, weight))
    
    # Mostra il totale
    total_sector_weight = sum(w for _, w in sector_allocations)
    
    if total_sector_weight > 0:
        if total_sector_weight > 100:
            st.error(f"⚠️ Totale: {total_sector_weight:.1f}% - Supera il 100%!")
        elif total_sector_weight < 95:
            st.warning(f"ℹ️ Totale: {total_sector_weight:.1f}% - Considera di completare al 100%")
        else:
            st.success(f"✅ Totale: {total_sector_weight:.1f}%")
    
    return sector_allocations


def render_factor_allocation(asset_id, detail_id, factors):
    """
    Renderizza la sezione per l'allocazione fattoriale.
    
    Returns:
        list: lista di factor_id selezionati
    """
    st.markdown("**📊 Allocazione Fattoriale**")
    st.caption("Seleziona i fattori applicabili allo strumento (puoi selezionarne più di uno)")
    
    # Recupera fattori esistenti
    existing_factors = []
    existing_factor_ids = []
    
    if detail_id:
        existing_factors = get_factor_allocations(detail_id)
        existing_factor_ids = [factor_id for factor_id, _ in existing_factors]
    
    selected_factors = []
    
    # Crea 2 colonne per i fattori
    col1, col2 = st.columns(2)
    
    for idx, (factor_id, factor_name) in enumerate(factors):
        target_col = col1 if idx % 2 == 0 else col2
        
        with target_col:
            is_selected = st.checkbox(
                factor_name,
                value=(factor_id in existing_factor_ids),
                key=f"factor_{asset_id}_{factor_id}",
                help=f"Seleziona se lo strumento ha esposizione al fattore {factor_name}"
            )
            if is_selected:
                selected_factors.append(factor_id)
    
    # Mostra info sui fattori selezionati
    if selected_factors:
        factor_names = [name for id, name in factors if id in selected_factors]
        st.info(f"✅ Fattori selezionati: {', '.join(factor_names)}")
    
    return selected_factors


def render_instrument_details_form(asset, vocabs):
    """
    Renderizza il form completo per i dettagli di uno strumento.
    
    Args:
        asset: tuple con i dati dell'asset
        vocabs: dict con i vocabolari caricati
    
    Returns:
        bool: True se i dati sono stati salvati con successo
    """
    asset_id, isin, ticker, name, qty, avg_price, exchange, currency = asset
    
    with st.expander(f"**{name}** ({ticker}) - ISIN: {isin}", expanded=False):
        # Header con info asset
        st.markdown(f'<div class="instrument-header">', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Quantità:** {qty:.4f}")
        with col2:
            st.write(f"**Prezzo medio:** €{avg_price:.2f}")
        with col3:
            st.write(f"**Valore:** €{qty * avg_price:,.2f}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Recupera i dettagli esistenti
        existing_details = get_instrument_details(asset_id)
        detail_id = existing_details[0] if existing_details else None
        
        with st.form(f"details_form_{asset_id}"):
            # Informazioni base
            base_info = render_base_instrument_info(
                asset_id, 
                existing_details, 
                vocabs['instrument_types'], 
                vocabs['replication_types']
            )
            
            # Allocazioni (solo per equity)
            geo_allocations = []
            sector_allocations = []
            selected_factors = []
            
            if base_info['is_equity']:
                st.markdown("---")
                st.subheader("📊 Allocazioni (solo per strumenti azionari)")
                
                # Geografica
                geo_allocations = render_geographic_allocation(
                    asset_id, detail_id, vocabs['geographic_areas']
                )
                
                st.markdown("---")
                
                # Settoriale
                sector_allocations = render_sector_allocation(
                    asset_id, detail_id, vocabs['sectors']
                )
                
                st.markdown("---")
                
                # Fattoriale
                selected_factors = render_factor_allocation(
                    asset_id, detail_id, vocabs['factors']
                )
            
            # Pulsante salva
            st.markdown("---")
            submit = st.form_submit_button(
                "💾 Salva Dettagli Strumento", 
                type="primary",
                use_container_width=True
            )
            
            if submit:
                return _save_instrument_data(
                    asset_id, name, base_info, 
                    geo_allocations, sector_allocations, selected_factors
                )
    
    return False


def _save_instrument_data(asset_id, asset_name, base_info, geo_allocations, 
                          sector_allocations, selected_factors):
    """
    Salva i dati dello strumento nel database.
    
    Returns:
        bool: True se salvato con successo
    """
    try:
        # Valida le allocazioni
        if base_info['is_equity']:
            geo_valid, geo_total, geo_error = validate_allocations(
                geo_allocations, "geografica"
            )
            sector_valid, sector_total, sector_error = validate_allocations(
                sector_allocations, "settoriale"
            )
            
            if not geo_valid:
                st.error(f"❌ {geo_error}")
                return False
            
            if not sector_valid:
                st.error(f"❌ {sector_error}")
                return False
        
        # Salva dettagli base
        detail_id = save_instrument_details(
            asset_id,
            base_info['instrument_type_id'],
            base_info['ter'],
            base_info['tco'],
            base_info['replication_type_id']
        )
        
        # Salva allocazioni se è equity
        if base_info['is_equity']:
            save_geographic_allocations(detail_id, geo_allocations)
            save_sector_allocations(detail_id, sector_allocations)
            save_factor_allocations(detail_id, selected_factors)
        
        st.success(f"✅ Dettagli salvati con successo per {asset_name}!")
        return True
        
    except Exception as e:
        st.error(f"❌ Errore durante il salvataggio: {str(e)}")
        return False


def render_instrument_details_tab(portfolio_id, assets):
    """
    Renderizza il tab completo per la gestione dei dettagli strumenti.
    
    Args:
        portfolio_id: ID del portafoglio
        assets: lista degli asset del portafoglio
    """
    st.subheader("🎯 Gestione Dettagli Strumenti")
    st.info("Configura i dettagli di ogni strumento per un'analisi approfondita del portafoglio")
    
    if not assets:
        st.info("Nessun asset nel portafoglio. Aggiungi il primo acquisto per configurare i dettagli.")
        return
    
    # Carica tutti i vocabolari una sola volta
    vocabs = {
        'instrument_types': get_instrument_types(),
        'geographic_areas': get_geographic_areas(),
        'sectors': get_sectors(),
        'factors': get_factors(),
        'replication_types': get_replication_types()
    }
    
    # Mostra statistiche
    configured_count = sum(1 for asset in assets if get_instrument_details(asset[0]) is not None)
    total_count = len(assets)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Strumenti Totali", total_count)
    with col2:
        st.metric("Configurati", configured_count)
    with col3:
        st.metric("Da Configurare", total_count - configured_count)
    
    if configured_count < total_count:
        st.warning(f"⚠️ Hai ancora {total_count - configured_count} strumenti da configurare")
    else:
        st.success("✅ Tutti gli strumenti sono configurati!")
    
    st.markdown("---")
    
    # Renderizza un form per ogni asset
    any_saved = False
    for asset in assets:
        saved = render_instrument_details_form(asset, vocabs)
        if saved:
            any_saved = True
    
    # Se qualcosa è stato salvato, ricarica la pagina
    if any_saved:
        st.rerun()