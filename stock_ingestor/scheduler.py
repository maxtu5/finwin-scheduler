import schedule
import time
import logging
from services.symbol_service import SymbolService
from services.quote_service import QuoteService
from utils.dates import should_run_today

# Configure logging
logging.basicConfig(level=logging.INFO)

def job():
    if not should_run_today():
        logging.info("Skipping execution: Today is a weekend or holiday.")
        return

    logging.info("Fetching symbols...")
    symbol_service = SymbolService()
    symbols = symbol_service.fetch_symbols()

    logging.info("Querying quotes and ingesting...")
    quote_service = QuoteService()
    quote_service.fetch_quotes_and_ingest(symbols)

schedule.every().day.at("16:20").do(job)  # Updated to run the job at a different time
if __name__ == "__main__":
    logging.info("Starting scheduler...")
    while True:
        schedule.run_pending()
        time.sleep(60)
