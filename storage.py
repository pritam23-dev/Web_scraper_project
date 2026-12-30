import csv
import sqlite3
from logger_config import setup_logger

logger = setup_logger()

class DataStorage:
    def __init__(self, db_name="quotes.db", csv_name="quotes.csv"):
        self.db_name = db_name
        self.csv_name = csv_name

    def save_to_csv(self, quotes):
        """ডেটাগুলোকে CSV ফাইলে সেভ করে"""
        if not quotes:
            logger.warning("CSV-তে সেভ করার মতো কোনো ডেটা পাওয়া যায়নি।")
            return

        try:
            with open(self.csv_name, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=["quote", "author", "tags"])
                writer.writeheader()
                writer.writerows(quotes)
            logger.info(f"সফলভাবে {len(quotes)}টি ডেটা '{self.csv_name}' ফাইলে সেভ হয়েছে।")
        except Exception as e:
            logger.error(f"CSV ফাইলে সেভ করতে সমস্যা হয়েছে: {e}")

    def save_to_sqlite(self, quotes):
        """ডেটাগুলোকে SQLite ডেটাবেসে সেভ করে"""
        if not quotes:
            logger.warning("ডেটাবেসে সেভ করার মতো কোনো ডেটা পাওয়া যায়নি।")
            return

        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                # টেবিল তৈরি (quote কলামটি UNIQUE রাখা হয়েছে যাতে একই উক্তি বারবার সেভ না হয়)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS quotes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        quote TEXT UNIQUE,
                        author TEXT,
                        tags TEXT
                    )
                """)

                inserted_count = 0
                for item in quotes:
                    cursor.execute("""
                        INSERT OR IGNORE INTO quotes (quote, author, tags)
                        VALUES (?, ?, ?)
                    """, (item["quote"], item["author"], item["tags"]))
                    
                    if cursor.rowcount > 0:
                        inserted_count += 1

                conn.commit()
            logger.info(f"SQLite ডেটাবেসে ({self.db_name}) নতুন {inserted_count}টি ডেটা যুক্ত হয়েছে।")
        except sqlite3.Error as e:
            logger.error(f"SQLite ডেটাবেস এরর: {e}")
