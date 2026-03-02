import requests
import logging
from datetime import datetime, date, timedelta  # Import to handle date comparisons
from config import BASE_URL

class SymbolService:
    def fetch_symbols(self):
        response = requests.get(f"{BASE_URL}/symbols")
        response.raise_for_status()
        symbols = response.json()

        # Get today's date in the format "YYYY-MM-DD"
        today = datetime.now().date()- timedelta(days=1)

        # Filter symbols, excluding those with update_date equal to today
        today = date.today()


        filtered_symbols = [
            symbol for symbol in symbols
            if symbol["status"] == "UPDATE"
               and datetime.strptime(symbol["updateDate"], "%Y-%m-%d").date() < today
               and datetime.strptime(symbol["updateDate"], "%Y-%m-%d").date() > today - timedelta(days=8)
        ]
        # logging.debug(f"Filtered symbols: {filtered_symbols}")  # Commented out debug logging

        # Build symbol map with additional fields
        symbol_map = {
            symbol['name']: {
                'id': symbol['id'],
                'update_date': symbol['updateDate']  # Added update_date field
            }
            for symbol in filtered_symbols
        }
        logging.info(f"Symbol map created with {len(symbol_map)} entries.")
        return symbol_map
