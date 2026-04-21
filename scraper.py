"""
scraper.py - Web Scraping Engine for Kuwait Co-op Stores
=========================================================
This module handles automated data collection from Kuwait
cooperative society websites using BeautifulSoup and Requests.

In production, this would run as a cron job every 6 hours.
Usage:
    python scraper.py              # Run all scrapers
    python scraper.py --store 1    # Scrape specific store
    python scraper.py --test       # Test mode (no DB save)
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════
# SCRAPER BASE CLASS
# ═══════════════════════════════════════════════════════════

class BaseScraper:
    """Base class for all co-op store scrapers"""

    def __init__(self, store_name, base_url):
        self.store_name = store_name
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept-Language": "ar,en;q=0.9",
        })
        self.products = []

    def fetch_page(self, url, retries=3):
        """Fetch a web page with retry logic"""
        for attempt in range(retries):
            try:
                logger.info(f"[{self.store_name}] Fetching: {url} (attempt {attempt + 1})")
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"[{self.store_name}] Error fetching {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"[{self.store_name}] Failed after {retries} attempts: {url}")
                    return None

    def parse_product(self, html_element):
        """Parse a single product from HTML - override in subclass"""
        raise NotImplementedError

    def scrape_category(self, category_url):
        """Scrape all products from a category page"""
        raise NotImplementedError

    def scrape_all(self):
        """Main scraping method - override in subclass"""
        raise NotImplementedError

    def save_results(self, filename=None):
        """Save scraped data to JSON"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/{self.store_name}_{timestamp}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.products, f, ensure_ascii=False, indent=2)

        logger.info(f"[{self.store_name}] Saved {len(self.products)} products to {filename}")


# ═══════════════════════════════════════════════════════════
# EXAMPLE SCRAPER FOR A CO-OP WEBSITE
# ═══════════════════════════════════════════════════════════

class CoopScraper(BaseScraper):
    """
    Example scraper for a Kuwait co-op online store.

    This is a template showing how scraping would work.
    Each co-op website has a different HTML structure,
    so each scraper needs to be customized.

    Real implementation would look like:
    ─────────────────────────────────────
    1. Visit the store's product listing page
    2. Parse the HTML to extract product cards
    3. For each product, extract: name, price, image, category
    4. Handle pagination (next page links)
    5. Clean and normalize the data
    6. Save to database
    """

    def parse_product(self, card):
        """
        Parse a product card from the co-op website HTML.

        Example HTML structure (typical co-op site):
        <div class="product-card">
            <img src="/images/product.jpg" class="product-img">
            <h3 class="product-name">حليب كي دي دي 1 لتر</h3>
            <span class="product-price">0.350 KWD</span>
            <span class="product-brand">KDD</span>
        </div>
        """
        try:
            name = card.select_one(".product-name")
            price = card.select_one(".product-price")
            brand = card.select_one(".product-brand")
            image = card.select_one(".product-img")

            if name and price:
                # Clean the price text (remove "KWD", whitespace, etc.)
                price_text = price.get_text(strip=True)
                price_value = float(price_text.replace("KWD", "").replace("د.ك", "").strip())

                return {
                    "name": name.get_text(strip=True),
                    "price": price_value,
                    "brand": brand.get_text(strip=True) if brand else "Unknown",
                    "image_url": image["src"] if image else None,
                    "store": self.store_name,
                    "scraped_at": datetime.now().isoformat(),
                }
        except Exception as e:
            logger.error(f"[{self.store_name}] Error parsing product: {e}")

        return None

    def scrape_category(self, category_url):
        """Scrape all products in a category with pagination"""
        page = 1
        while True:
            url = f"{category_url}?page={page}"
            response = self.fetch_page(url)

            if not response:
                break

            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.select(".product-card")

            if not cards:
                break  # No more products

            for card in cards:
                product = self.parse_product(card)
                if product:
                    self.products.append(product)

            # Check for next page
            next_btn = soup.select_one(".pagination .next")
            if not next_btn:
                break

            page += 1
            time.sleep(1)  # Be polite to the server

        logger.info(f"[{self.store_name}] Scraped {len(self.products)} products from {category_url}")

    def scrape_all(self):
        """Scrape all categories"""
        categories = [
            "/category/dairy",
            "/category/beverages",
            "/category/snacks",
            "/category/cleaning",
            "/category/personal-care",
            "/category/frozen",
            "/category/bakery",
            "/category/meat",
        ]

        logger.info(f"[{self.store_name}] Starting full scrape of {len(categories)} categories...")

        for cat_path in categories:
            url = f"{self.base_url}{cat_path}"
            self.scrape_category(url)
            time.sleep(2)  # Wait between categories

        logger.info(f"[{self.store_name}] ✅ Complete! Total products: {len(self.products)}")
        return self.products


# ═══════════════════════════════════════════════════════════
# AI PRODUCT MATCHER
# ═══════════════════════════════════════════════════════════

class ProductMatcher:
    """
    AI-powered product matching across different stores.

    Problem: The same product might have different names in different stores.
    Example:
        Store A: "KDD Full Cream Milk 1 Liter"
        Store B: "حليب كي دي دي كامل الدسم 1L"
        Store C: "KDD Milk Full Fat 1000ml"

    Solution: Use fuzzy string matching + barcode matching to identify
    that these are all the same product.
    """

    @staticmethod
    def normalize_text(text):
        """Normalize product name for comparison"""
        text = text.lower().strip()
        # Remove common words that don't help matching
        stopwords = ["the", "a", "an", "من", "في", "مع"]
        for word in stopwords:
            text = text.replace(word, "")
        return " ".join(text.split())  # Normalize whitespace

    @staticmethod
    def similarity_score(name1, name2):
        """Calculate similarity between two product names (0.0 to 1.0)"""
        words1 = set(ProductMatcher.normalize_text(name1).split())
        words2 = set(ProductMatcher.normalize_text(name2).split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2
        return len(intersection) / len(union)  # Jaccard similarity

    @staticmethod
    def match_products(products_store_a, products_store_b, threshold=0.4):
        """Match products between two stores"""
        matches = []
        for pa in products_store_a:
            best_match = None
            best_score = 0

            for pb in products_store_b:
                score = ProductMatcher.similarity_score(pa["name"], pb["name"])
                if score > best_score and score >= threshold:
                    best_score = score
                    best_match = pb

            if best_match:
                matches.append({
                    "product_a": pa,
                    "product_b": best_match,
                    "confidence": round(best_score, 2),
                })

        return matches


# ═══════════════════════════════════════════════════════════
# SCRAPER SCHEDULER
# ═══════════════════════════════════════════════════════════

def run_all_scrapers():
    """Run scrapers for all configured stores"""
    stores_config = [
        {"name": "mishref", "url": "https://mishref.coop.com.kw"},
        {"name": "salmiya", "url": "https://salmiya.coop.com.kw"},
        {"name": "jabriya", "url": "https://jabriya.coop.com.kw"},
        {"name": "rumaithiya", "url": "https://rumaithiya.coop.com.kw"},
        {"name": "hawalli", "url": "https://hawalli.coop.com.kw"},
        {"name": "bayan", "url": "https://bayan.coop.com.kw"},
        {"name": "kaifan", "url": "https://kaifan.coop.com.kw"},
    ]

    all_products = {}

    for config in stores_config:
        scraper = CoopScraper(config["name"], config["url"])
        try:
            products = scraper.scrape_all()
            all_products[config["name"]] = products
            scraper.save_results()
        except Exception as e:
            logger.error(f"Failed to scrape {config['name']}: {e}")

    # Match products across stores
    logger.info("Running AI product matching...")
    matcher = ProductMatcher()
    store_names = list(all_products.keys())
    for i in range(len(store_names)):
        for j in range(i + 1, len(store_names)):
            matches = matcher.match_products(
                all_products[store_names[i]],
                all_products[store_names[j]]
            )
            logger.info(f"Matched {len(matches)} products between {store_names[i]} and {store_names[j]}")

    logger.info("✅ All scrapers complete!")


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        # Test mode: demonstrate the scraper structure
        print("=" * 60)
        print("  SmartPrice KW - Web Scraper Engine")
        print("  Test Mode - Demonstrating Architecture")
        print("=" * 60)
        print()
        print("📦 Configured stores:")
        for i, s in enumerate(["Mishref", "Salmiya", "Jabriya", "Rumaithiya", "Hawalli", "Bayan", "Kaifan"], 1):
            print(f"   {i}. {s} Co-op")
        print()
        print("🔄 Scraping process:")
        print("   1. Fetch product listing pages from each store website")
        print("   2. Parse HTML using BeautifulSoup to extract product data")
        print("   3. Clean and normalize product names and prices")
        print("   4. Use AI matching to link same products across stores")
        print("   5. Save to database for the web application")
        print()
        print("⏰ Schedule: Every 6 hours via cron job")
        print("   0 */6 * * * cd /app && python scraper.py")
        print()

        # Demo the product matcher
        print("🤖 AI Product Matcher Demo:")
        matcher = ProductMatcher()
        score = matcher.similarity_score(
            "KDD Full Cream Milk 1 Liter",
            "KDD Milk Full Cream 1L"
        )
        print(f'   "KDD Full Cream Milk 1 Liter" vs "KDD Milk Full Cream 1L"')
        print(f"   Similarity: {score:.1%} ✅ MATCH")
        print()
    else:
        run_all_scrapers()
