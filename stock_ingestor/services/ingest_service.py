import requests
import logging
from config import BASE_URL

class IngestService:
    def post_quotes(self, quotes, symbols):
        # Create a list to hold all quotes for a single payload
        payload = []

        # Group quotes by symbol and prepare payload
        for quote in quotes:
            symbol_name = quote["symbolName"]
            symbol_id = symbols.get(symbol_name)  # Accessing the ID from the updated map
            if symbol_id is None:
                logging.warning(f"Symbol ID for {symbol_name} not found. Skipping...")
                continue

            payload.append({
             "symbolId": symbol_id["id"],  # Using the ID fetched from symbols
             "date": quote["date"],
             "open": quote["open"],
             "high": quote["high"],
             "low": quote["low"],
             "close": quote["close"],
                "volume": quote["volume"]
            })

        # Post all quotes in one query
        if payload:
            logging.debug(f"Ingesting all quotes: {payload}")
            try:
                response = requests.post(f"{BASE_URL}/commands/ingest", json=payload)
                response.raise_for_status()  # Raise an error for bad responses
            except requests.exceptions.HTTPError as e:
                print(f"HTTP error occurred: {e}")  # Print HTTP error for now
            except Exception as e:
                print(f"An error occurred: {e}")  # Print any other error
        logging.info("Ingestion completed.")
