from scraper import QuoteScraper
from storage import DataStorage
from logger_config import setup_logger

logger = setup_logger()

def main():
    logger.info("=== ওয়েব স্ক্র্যাপিং প্রজেক্ট শুরু হচ্ছে ===")

    # ১. স্ক্র্যাপার অবজেক্ট তৈরি (সঠিক URL সহ)
    scraper = QuoteScraper(base_url="https://quotes.toscrape.com")
    
    # প্রথম ৩টি পেজ থেকে উক্তি সংগ্রহ করা (চাইলে max_pages বাড়াতে পারেন)
    quotes = scraper.scrape_all(max_pages=3)

    # ২. সংগৃহীত ডেটা CSV এবং SQLite ডেটাবেসে সেভ করা
    if quotes:
        storage = DataStorage(db_name="quotes.db", csv_name="quotes.csv")
        storage.save_to_csv(quotes)
        storage.save_to_sqlite(quotes)
    else:
        logger.warning("কোনো ডেটা সংগ্রহ করা সম্ভব হয়নি।")

    logger.info("=== প্রজেক্টের কাজ সম্পন্ন হয়েছে ===")

if __name__ == "__main__":
    main()

