# Portfolio Tracker - Documentazione Refactoring

## 📋 Panoramica

Questa è la versione refactorizzata e modulare del Portfolio Tracker, progettata per essere più manutenibile, testabile e scalabile.

## 🏗️ Struttura del Progetto

```
portfolio-tracker/
├── app_refactored.py          # Applicazione principale Streamlit (refactorizzata)
├── database.py                 # Gestione database e schema SQL
├── portfolio_manager.py        # Operazioni CRUD sui portafogli e asset
├── data_fetcher.py            # Recupero prezzi e dati di mercato
├── instrument_manager.py       # Gestione dettagli strumenti e vocabolari
├── ui_instrument_details.py   # UI per configurazione dettagli strumenti
├── ui_portfolio_analysis.py   # UI per analisi aggregata portafoglio
├── utils.py                   # Funzioni di utilità e validazione
└── portfolio.db               # Database SQLite (generato automaticamente)
```

## 🔄 Modifiche Principali

### 1. Separazione delle Responsabilità

**Prima:** Tutto il codice UI era in un unico file `app.py` di oltre 600 righe.

**Dopo:** Il codice è stato diviso in moduli specializzati:
- `ui_instrument_details.py` - Gestisce tutta la UI per i dettagli strumenti
- `ui_portfolio_analysis.py` - Gestisce tutta la UI per l'analisi aggregata
- `utils.py` - Fornisce funzioni di utilità riutilizzabili

### 2. Miglioramenti alla UI Dettagli Strumenti

#### Nuove Funzionalità:
- ✅ **Validazione in tempo reale** delle allocazioni percentuali
- ✅ **Indicatori visivi** per somme incomplete o eccessive
- ✅ **Layout migliorato** con colonne multiple per migliore organizzazione
- ✅ **Feedback immediato** su allocazioni geografiche e settoriali
- ✅ **Gestione errori robusta** con messaggi chiari

#### Validazioni Implementate:
```python
# Verifica che la somma delle allocazioni non superi 100%
- Geografia: ✓ max 100%
- Settori: ✓ max 100%
- Feedback visivo se somma < 95% (warning) o > 100% (error)
```

### 3. Miglioramenti all'Analisi Aggregata

#### Nuove Visualizzazioni:
- 📊 **Grafico composizione portafoglio** (Equity vs Non-Equity)
- 🌍 **Grafici migliorati** per allocazione geografica (con raggruppamento "Altri")
- 🏭 **Grafico a ciambella** per allocazione settoriale
- 📈 **Metriche costi fattoriali** separate

#### Ottimizzazioni:
- Gestione automatica di categorie con pochi asset (raggruppate in "Altri")
- Formattazione coerente in tutte le visualizzazioni
- Tooltip informativi sui grafici

## 🚀 Come Usare

### Avvio dell'Applicazione

```bash
# Usa la versione refactorizzata
streamlit run app_refactored.py

# Oppure rinomina il file
mv app_refactored.py app.py
streamlit run app.py
```

### Workflow Consigliato

1. **Crea un Portafoglio**
   - Usa la sidebar per creare un nuovo portafoglio

2. **Aggiungi Asset**
   - Tab "Nuovo Acquisto"
   - Inserisci ISIN, quantità e prezzo

3. **Configura Dettagli Strumenti**
   - Tab "Dettagli Strumenti"
   - Per ogni asset, compila:
     * Tipo di strumento
     * TER e TCO
     * Tipo di replica
     * (Solo equity) Allocazioni geografiche, settoriali, fattoriali

4. **Visualizza Analisi**
   - Tab "Analisi Aggregata"
   - Vedi allocazioni e costi aggregati del portafoglio completo

## 📊 Schema Database

Il database SQLite include le seguenti tabelle:

### Tabelle Principali
- `portfolios` - I portafogli dell'utente
- `assets` - Gli asset in ogni portafoglio
- `transactions` - Storico di acquisti/vendite
- `instrument_details` - Dettagli configurati per ogni strumento

### Tabelle Vocabolario
- `instrument_types` - Tipi di strumento (ETF, Stock, ecc.)
- `geographic_areas` - Aree geografiche
- `sectors` - Settori economici
- `factors` - Fattori di investimento (Value, Momentum, ecc.)
- `replication_types` - Tipi di replica (Fisica, Swap, Ibrido)

### Tabelle di Allocazione
- `instrument_geographic_allocation` - Allocazioni geografiche per strumento
- `instrument_sector_allocation` - Allocazioni settoriali per strumento
- `instrument_factor_allocation` - Allocazioni fattoriali per strumento

## 🔧 Funzioni Principali

### ui_instrument_details.py

```python
# Renderizza il form per un singolo strumento
render_instrument_details_form(asset, vocabs)

# Renderizza il tab completo
render_instrument_details_tab(portfolio_id, assets)

# Validazione allocazioni
validate_allocations(allocations, allocation_type)
```

### ui_portfolio_analysis.py

```python
# Renderizza l'analisi completa
render_aggregated_analysis_tab(portfolio_id, assets)

# Componenti individuali
render_cost_metrics(aggregated_data)
render_geographic_allocation(aggregated_data)
render_sector_allocation(aggregated_data)
render_factor_allocation(aggregated_data)
```

### utils.py

```python
# Validazioni
validate_percentage_sum(values, max_sum=100.0)
validate_isin(isin)

# Formattazione
format_currency(value, symbol="€")
format_percentage(value, decimals=2)

# Calcoli
calculate_weighted_average(values, weights)
safe_division(numerator, denominator, default=0.0)
```

## 🎨 Personalizzazioni CSS

Gli stili personalizzati sono definiti in `app_refactored.py`:

```css
.main-header        # Titolo principale
.metric-card        # Card per metriche
.warning-box        # Box di avviso
.instrument-header  # Header per ogni strumento
```

## 🐛 Gestione Errori

Tutte le operazioni critiche sono wrapped in try-catch:

```python
try:
    detail_id = save_instrument_details(...)
    save_geographic_allocations(...)
    st.success("✅ Salvato con successo!")
except Exception as e:
    st.error(f"❌ Errore: {str(e)}")
```

## 📈 Metriche e KPI

### Dashboard Principale
- Totale Investito
- Valore Corrente
- Guadagno/Perdita (€ e %)
- Variazione Giornaliera

### Analisi Dettagliata
- Volatilità Giornaliera Stimata
- Beta del Portafoglio
- Sharpe Ratio

### Analisi Aggregata
- TER/TCO medio totale
- TER/TCO equity vs non-equity
- TER/TCO parte fattoriale
- Allocazioni geografiche/settoriali/fattoriali

## 🔐 Validazioni Implementate

### Input Utente
- ✓ ISIN formato valido (12 caratteri alfanumerici)
- ✓ Quantità > 0
- ✓ Prezzo > 0
- ✓ Allocazioni percentuali ≤ 100%

### Dati Calcolati
- ✓ Prezzi medi ponderati corretti
- ✓ Somme di allocazioni controllate
- ✓ Divisioni sicure (gestione divisione per zero)

## 🚦 Status e TODO

### ✅ Completato
- [x] Refactoring completo della UI
- [x] Modularizzazione del codice
- [x] Validazioni allocazioni
- [x] Grafici migliorati
- [x] Gestione errori robusta
- [x] Documentazione completa

### 🔄 In Progress
- [ ] Test unitari
- [ ] Integrazione con altri provider dati
- [ ] Export dati in Excel/PDF

### 💡 Future Enhancements
- [ ] Grafici storici performance
- [ ] Confronto con benchmark
- [ ] Notifiche e alert
- [ ] Supporto multi-valuta avanzato
- [ ] API REST per integrazioni esterne

## 🤝 Contribuire

Per contribuire al progetto:

1. Mantieni la separazione dei moduli
2. Aggiungi docstring a tutte le funzioni
3. Usa type hints dove possibile
4. Testa le modifiche prima di committare
5. Aggiorna questa documentazione se necessario

## 📝 Note Tecniche

### Dipendenze Python
```
streamlit
pandas
plotly
sqlite3 (built-in)
```

### Compatibilità
- Python 3.7+
- Streamlit 1.20+
- Testato su Windows, macOS, Linux

### Performance
- Database SQLite ottimizzato con indici
- Query aggregate efficienti
- Caching di Streamlit dove opportuno

## 📞 Supporto

Per problemi o domande:
1. Controlla questa documentazione
2. Verifica il database con `sqlite3 portfolio.db`
3. Controlla i log di Streamlit per errori

---

**Versione:** 2.1  
**Ultimo aggiornamento:** Febbraio 2026  
**Autore:** Portfolio Tracker Team