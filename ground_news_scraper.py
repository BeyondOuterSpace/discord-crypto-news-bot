import asyncio
from playwright.async_api import async_playwright
from discord_bot import send_discord_message
import os

# File to store previously scraped article URLs to avoid duplicates
SCRAPED_URLS_FILE = "scraped_urls.txt"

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

    if "us politics" in title_lower or "us politics" in url_lower or "trump" in title_lower or "biden" in title_lower:
        return "US Politics"
    elif "israel-gaza" in title_lower or "israel-gaza" in url_lower or "middle east" in title_lower:
        return "Middle East Conflict"
    elif "stock market" in title_lower or "economy" in title_lower or "finance" in title_lower:
        return "Economy/Finance"
    elif "social media" in title_lower or "tech" in title_lower or "technology" in title_lower:
        return "Technology/Social Media"
    elif "sports" in title_lower or "nba" in title_lower or "nfl" in title_lower or "formula 1" in title_lower or "cricket" in title_lower or "wnba" in title_lower:
        return "Sports"
    elif "crime" in title_lower or "police" in title_lower or "legal" in title_lower:
        return "Crime/Legal"
    elif "natural disaster" in title_lower or "earthquake" in title_lower or "climate" in title_lower:
        return "Environment/Disaster"
    else:
        return "General News"

async def scrape_and_post_ground_news():
    scraped_urls = load_scraped_urls()
    new_scraped_urls = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto("https://ground.news/")

        try:
            # Increased timeout to 30 seconds for page elements to load
            await page.wait_for_selector("a[href*=\"/article/\"]", timeout=30000)
        except Exception as e:
            print(f"Timeout waiting for article selector: {e}")
            await browser.close()
            return

        article_elements = await page.query_selector_all("a[href*=\"/article/\"]")

        articles_to_post = []
        for element in article_elements:
            title = await element.inner_text()
            url = await element.get_attribute("href")
            if url and not url.startswith("http"):
                url = f"https://ground.news{url}"

            if url not in scraped_urls:
                category = categorize_article(title.strip(), url)
                articles_to_post.append({
                    "title": title.strip(),
                    "url": url,
                    "section": category
                })
                new_scraped_urls.add(url)

        await browser.close()
        
        if articles_to_post:
            for article in articles_to_post:
                message = f"New Article:\nTitle: {article['title']}\nURL: {article['url']}\nCategory: {article['section']}"
                try:
                    send_discord_message(message)
                except Exception as e:
                    print(f"Failed to send message to Discord: {e}")
        else:
            print("No new articles found.")

    scraped_urls.update(new_scraped_urls)
    save_scraped_urls(scraped_urls)

async def main():
    # Run the scraper every 5 minutes (300 seconds)
    while True:
        print("Scraping for new articles...")
        await scrape_and_post_ground_news()
        await asyncio.sleep(300) # Wait for 5 minutes

if __name__ == "__main__":
    asyncio.run(main())


