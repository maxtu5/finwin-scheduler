import time
from datetime import datetime, timedelta

import yfinance as yf
import pandas as pd
import logging
from config import BATCH_SIZE_QUOTES

from stock_ingestor.services.ingest_service import IngestService

class QuoteService:
    def fetch_quotes_and_ingest(self, symbols):
        # Group symbols by their update_date
        grouped_symbols = {}
        for name, data in symbols.items():
            update_date = data['update_date']
            if update_date not in grouped_symbols:
                grouped_symbols[update_date] = []
            grouped_symbols[update_date].append(name)

        logging.info(f"Total groups to process: {len(grouped_symbols)}")  # Log total groups
        ingest_service = IngestService()

        # Process each group of symbols
        for update_date, symbol_names in grouped_symbols.items():
            logging.info(f"Processing group for update_date: {update_date}, with {len(symbol_names)} symbols.")
            start_date = (datetime.strptime(update_date, "%Y-%m-%d") + timedelta(days=1)).date()  # Start from the day after update_date
            end_date = datetime.now().date()  # Up to today

            # Calculate number of batches
            num_batches = len(symbol_names) // BATCH_SIZE_QUOTES + (1 if len(symbol_names) % BATCH_SIZE_QUOTES > 0 else 0)
            logging.info(f"Number of batches to process for this group: {num_batches}")

            # Batch fetching of quotes
            for i in range(0, len(symbol_names), BATCH_SIZE_QUOTES):
                batch = symbol_names[i:i + BATCH_SIZE_QUOTES]
                logging.debug(f"Fetching quotes for batch: {batch} starting from {start_date} to {end_date}")

                # Download quotes using the calculated start and end dates
                data = yf.download(batch, start=start_date, end=end_date, group_by='ticker', auto_adjust=True)
                all_quotes = []  # List to hold quotes for the current batch

                for symbol in batch:
                    if symbol in data.columns.levels[0]:
                        df = data[symbol]
                        for date, row in df.iterrows():
                            # Check for NaN values in the row
                            if any(pd.isna(row)):
                                logging.warning(f"Missing data for symbol {symbol} on {date}. Skipping...")
                                continue
                            quote = {
                                "symbolName": symbol,
                                "id": symbols[symbol]['id'],  # Accessing id from the new symbol_map
                                "date": date.strftime("%Y-%m-%d"),
                                "open": row['Open'],
                                "high": row['High'],
                                "low": row['Low'],
                                "close": row['Close'],
                                "volume": row['Volume']
                            }
                            # Collect the quote for the current batch
                            all_quotes.append(quote)

                # Post the current batch of quotes if there are any
                if all_quotes:
                    ingest_service.post_quotes(all_quotes, symbols)
                    time.sleep(5)  # Wait for 5 seconds after posting each batch
