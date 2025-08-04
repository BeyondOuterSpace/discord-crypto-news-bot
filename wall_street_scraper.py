import asyncio
from playwright.async_api import async_playwright
from enhanced_discord_bot import send_wall_street_article
import os
import json
from datetime import datetime
import re

# File to store previously scraped article URLs to avoid duplicates
SCRAPED_URLS_FILE = "wall_street_scraped_urls.txt"

# Wall Street related topics to focus on
WALL_STREET_TOPICS = [
    "Stock Markets",
    "US Economy", 
    "S&P 500",
    "Meta",
    "Tariffs",
    "Cryptocurrency",
    "Artificial Intelligence",
    "Donald Trump"
]

def load_scraped_urls():
    if os.path.exists(SCRAPED_URLS_FILE):
        with open(SCRAPED_URLS_FILE, "r") as f:
            return set(f.read().splitlines())
    return set()

def save_scraped_urls(urls):
    with open(SCRAPED_URLS_FILE, "w") as f:
        for url in urls:
            f.write(url + "\n")

def categorize_article(title, url):
    title_lower = title.lower()
    url_lower = url.lower()

    # More specific categorization for Wall Street topics
    if "stock" in title_lower or "s&p" in title_lower or "dow" in title_lower or "nasdaq" in title_lower:
        return "📈 Stock Markets"
    elif "economy" in title_lower or "economic" in title_lower or "gdp" in title_lower:
        return "💰 US Economy"
    elif "meta" in title_lower or "facebook" in title_lower:
        return "🏢 Meta"
    elif "tariff" in title_lower or "trade war" in title_lower or "import" in title_lower:
        return "🚢 Tariffs"
    elif "crypto" in title_lower or "bitcoin" in title_lower or "ethereum" in title_lower or "blockchain" in title_lower:
        return "₿ Cryptocurrency"
    elif "ai" in title_lower or "artificial intelligence" in title_lower or "machine learning" in title_lower:
        return "🤖 Artificial Intelligence"
    elif "trump" in title_lower or "donald" in title_lower:
        return "🏛️ Donald Trump"
    else:
        return "🏦 Wall Street General"

def is_valid_article(title, url):
    """Filter out non-article links and low-quality content"""
    if not title or not url:
        return False
    
    # Filter out common non-article links
    invalid_phrases = [
        "see the story",
        "read more",
        "click here",
        "follow",
        "subscribe",
        "login",
        "sign up"
    ]
    
    title_lower = title.lower().strip()
    
    # Check if title is too short or contains invalid phrases
    if len(title_lower) < 10:
        return False
    
    for phrase in invalid_phrases:
        if phrase in title_lower:
            return False
    
    # Check if URL looks like an actual article
    if "/article/" not in url:
        return False
    
    return True

async def scrape_wall_street_news():
    scraped_urls = load_scraped_urls()
    new_scraped_urls = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        try:
            await page.goto("https://ground.news/interest/wall-street", timeout=60000)
            
            # Wait for any article links to appear
            await page.wait_for_selector("a[href*='/article/']", timeout=15000)
            
        except Exception as e:
            print(f"Error loading page: {e}")
            await browser.close()
            return

        # Find all article links
        article_links = await page.query_selector_all("a[href*='/article/']")
        
        articles_to_post = []
        
        print(f"Found {len(article_links)} potential article links")
        
        for i, link in enumerate(article_links):
            try:
                # Extract URL
                url = await link.get_attribute("href")
                if url and not url.startswith("http"):
                    url = f"https://ground.news{url}"
                
                if url and url not in scraped_urls:
                    # Extract title from the link text
                    title = await link.inner_text()
                    title = title.strip() if title else ""
                    
                    # Validate article before processing
                    if not is_valid_article(title, url):
                        continue
                    
                    # Get parent element to look for more details
                    parent = link
                    for _ in range(3):  # Go up 3 levels to find article container
                        try:
                            parent_candidate = await parent.query_selector("xpath=..")
                            if parent_candidate:
                                parent = parent_candidate
                            else:
                                break
                        except:
                            break
                    
                    # Try to find description
                    description = "Latest Wall Street news update"
                    if parent:
                        desc_selectors = ["p", ".summary", ".description", "[class*='desc']", "[class*='excerpt']"]
                        for selector in desc_selectors:
                            try:
                                desc_element = await parent.query_selector(selector)
                                if desc_element:
                                    desc_text = await desc_element.inner_text()
                                    if desc_text and len(desc_text.strip()) > 30:
                                        description = desc_text.strip()[:400]
                                        break
                            except:
                                continue
                    
                    # Try to find image
                    thumbnail_url = ""
                    if parent:
                        try:
                            img_element = await parent.query_selector("img")
                            if img_element:
                                thumbnail_url = await img_element.get_attribute("src")
                                if thumbnail_url:
                                    if not thumbnail_url.startswith("http"):
                                        if thumbnail_url.startswith("//"):
                                            thumbnail_url = f"https:{thumbnail_url}"
                                        elif thumbnail_url.startswith("/"):
                                            thumbnail_url = f"https://ground.news{thumbnail_url}"
                        except:
                            pass
                    
                    # Extract date from various possible locations
                    date_posted = datetime.now().strftime("%Y-%m-%d")
                    if parent:
                        date_selectors = [".date", ".time", "[class*='date']", "[class*='time']", "time"]
                        for selector in date_selectors:
                            try:
                                date_element = await parent.query_selector(selector)
                                if date_element:
                                    date_text = await date_element.inner_text()
                                    if date_text and len(date_text.strip()) > 0:
                                        date_posted = date_text.strip()
                                        break
                            except:
                                continue
                    
                    article_data = {
                        "title": title,
                        "url": url,
                        "description": description,
                        "thumbnail_url": thumbnail_url,
                        "date_posted": date_posted,
                        "category": categorize_article(title, url)
                    }
                    
                    articles_to_post.append(article_data)
                    new_scraped_urls.add(url)
                    
            except Exception as e:
                print(f"Error processing article {i}: {e}")
                continue

        await browser.close()
        
        if articles_to_post:
            print(f"Found {len(articles_to_post)} new valid Wall Street articles")
            for article in articles_to_post:
                try:
                    print(f"Sending article: {article['title'][:50]}...")
                    send_wall_street_article(article)
                except Exception as e:
                    print(f"Failed to send article to Discord: {e}")
        else:
            print("No new Wall Street articles found.")

    scraped_urls.update(new_scraped_urls)
    save_scraped_urls(scraped_urls)

async def main():
    # Run the scraper every 15 minutes (900 seconds) for Wall Street news
    while True:
        print("Scraping Wall Street news...")
        await scrape_wall_street_news()
        print("Waiting 15 minutes before next scrape...")
        await asyncio.sleep(900)  # Wait for 15 minutes

if __name__ == "__main__":
    asyncio.run(main())

