import time
import requests
from bs4 import BeautifulSoup
from logger_config import setup_logger

logger = setup_logger()

class QuoteScraper:
    def __init__(self, base_url="https://quotes.toscrape.com"):
        self.base_url = base_url
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        }

    def fetch_page(self, url):
        """নির্দিষ্ট URL থেকে HTML কন্টেন্ট নিয়ে আসে"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"পেজ লোড করতে সমস্যা হয়েছে ({url}): {e}")
            return None

    def parse_quotes(self, html):
        """HTML থেকে উক্তি, লেখক এবং ট্যাগগুলো আলাদা করে"""
        soup = BeautifulSoup(html, "html.parser")
        quotes_data = []

        # ১. Parent বক্সগুলো খুঁজে বের করা (প্রতিটি উক্তির কার্ড)
        quote_boxes = soup.select("div.quote")

        for box in quote_boxes:
            # ২. Parent-এর ভেতর থেকে Child ডেটা বের করা
            text = box.select_one("span.text").text.strip()
            author = box.select_one("small.author").text.strip()
            
            # ৩. একাধিক ট্যাগ (<a>) লিস্ট আকারে নিয়ে কমা দিয়ে যুক্ত করা
            tag_elements = box.select("div.tags a.tag")
            tags = ", ".join([tag.text for tag in tag_elements])

            quotes_data.append({
                "quote": text,
                "author": author,
                "tags": tags
            })

        # পরবর্তী পেজের (Next বাটন) লিংক খোঁজা
        next_btn = soup.select_one("li.next a")
        next_url = self.base_url + next_btn.get("href") if next_btn else None

        return quotes_data, next_url

    def scrape_all(self, max_pages=3):
        """একাধিক পেজ ঘুরে সব ডেটা সংগ্রহ করে"""
        all_quotes = []
        current_url = self.base_url
        page_count = 1

        while current_url and page_count <= max_pages:
            logger.info(f"পেজ {page_count} স্ক্র্যাপ করা হচ্ছে: {current_url}")
            html = self.fetch_page(current_url)
            
            if not html:
                break

            quotes, next_url = self.parse_quotes(html)
            all_quotes.extend(quotes)
            
            current_url = next_url
            page_count += 1
            time.sleep(1)  # সার্ভারের ওপর চাপ কমাতে ১ সেকেন্ড বিরতি

        logger.info(f"মোট {len(all_quotes)}টি উক্তি সফলভাবে সংগ্রহ করা হয়েছে।")
        return all_quotes
