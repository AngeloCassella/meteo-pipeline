"""Mini pipeline: API meteo -> Pandas -> SQLite -> riepilogo SQL."""
import sqlite3

import pandas as pd
import requests

URL = "https://api.open-meteo.com/v1/forecast"
CITTA = {
    "Napoli": (40.85, 14.27),
    "Roma": (41.90, 12.50),
    "Benevento": (41.13, 14.78),
}


def estrai(lat, lon):
    """Scarica le temperature massime e minime dei prossimi 7 giorni."""
    parametri = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "Europe/Rome",
    }
    risposta = requests.get(URL, params=parametri, timeout=10)
    risposta.raise_for_status()
    return risposta.json()["daily"]


def trasforma(citta, dati):
    """Crea una tabella pulita: nomi chiari e nessun valore mancante."""
    tabella = pd.DataFrame(dati).rename(columns={
        "time": "data",
        "temperature_2m_max": "temp_max",
        "temperature_2m_min": "temp_min",
    })
    tabella = tabella.dropna()
    tabella.insert(0, "citta", citta)
    return tabella


def carica_e_riassumi(tabella, connessione):
    """Salva i dati (sostituendo i precedenti) e calcola le medie per città."""
    tabella.to_sql("previsioni", connessione, if_exists="replace", index=False)
    query = """
        SELECT citta,
               ROUND(AVG(temp_max), 1) AS media_max,
               ROUND(AVG(temp_min), 1) AS media_min
        FROM previsioni
        GROUP BY citta
        ORDER BY media_max DESC
    """
    return pd.read_sql(query, connessione)


def main():
    tabelle = [trasforma(nome, estrai(*coord)) for nome, coord in CITTA.items()]
    connessione = sqlite3.connect("meteo.db")
    try:
        print(carica_e_riassumi(pd.concat(tabelle), connessione).to_string(index=False))
    finally:
        connessione.close()


if __name__ == "__main__":
    main()
