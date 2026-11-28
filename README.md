# Meteo Pipeline

Mini pipeline in Python: scarica le previsioni a 7 giorni da [Open-Meteo](https://open-meteo.com/),
le pulisce con Pandas, le salva in SQLite e calcola con SQL le temperature medie per città.

## Avvio

    pip install -r requirements.txt
    python meteo.py

## Cosa fa

1. Estrazione: richiesta all'API
2. Trasformazione: rinomina le colonne e rimuove i valori mancanti
3. Caricamento: tabella `previsioni` nel file `meteo.db`
4. Analisi: media di massime e minime con `GROUP BY`

## Limiti

I dati sono previsioni e a ogni avvio sostituiscono quelli precedenti.
