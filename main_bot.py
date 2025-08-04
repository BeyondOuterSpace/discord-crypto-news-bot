import asyncio
import json
import requests
import time
from datetime import datetime
import schedule
from dataclasses import dataclass
from typing import Dict, Any
from playwright.async_api import async_playwright
import re
import os
import sys

# --- Discord Bot Functionality (from enhanced_discord_bot.py) ---
DISCORD_BOT_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
WALL_STREET_CHANNEL_ID = "1401627124812611674"

class DiscordBot:
    def __init__(self, token: str):
        self.token = token
        self.crypto_channels = {
            "BTC": 1401594374424494253,
            "ETH": 1401594422193422478,
            "SOL": 1401594637558349845
        }

    def _send_simple_message(self, channel_id, message):
        url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
        headers = {
            "Authorization": f"Bot {self.token}",
            "Content-Type": "application/json"
        }
        payload = {
            "content": message
        }
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        print(f"Message sent to Discord channel {channel_id}: {message[:100]}...")
        time.sleep(2)  # Add a 2-second delay to avoid rate limits

    def send_wall_street_embed(self, title, description, url, thumbnail_url=None, date_posted=None, category=None):
        discord_url = f"https://discord.com/api/v9/channels/{WALL_STREET_CHANNEL_ID}/messages"
        headers = {
            "Authorization": f"Bot {self.token}",
            "Content-Type": "application/json"
        }
        
        embed = {
            "title": title[:256],
            "description": description[:4096],
            "url": url,
            "color": 0x1f8b4c,
            "timestamp": f"{date_posted}T00:00:00.000Z" if date_posted else None,
            "footer": {
                "text": f"Category: {category}" if category else "Wall Street News"
            }
        }
        
        if thumbnail_url:
            embed["thumbnail"] = {"url": thumbnail_url}
        
        fields = []
        if category:
            fields.append({
                "name": "📊 Category",
                "value": category,
                "inline": True
            })
        
        if date_posted:
            fields.append({
                "name": "📅 Date",
                "value": date_posted,
                "inline": True
            })
        
        if fields:
            embed["fields"] = fields
        
        payload = {
            "embeds": [embed]
        }
        
        try:
            response = requests.post(discord_url, headers=headers, json=payload)
            response.raise_for_status()
            print(f"Rich embed sent to Discord channel {WALL_STREET_CHANNEL_ID}: {title[:50]}...")
            time.sleep(2)
        except requests.exceptions.RequestException as e:
            print(f"Failed to send embed to Discord channel {WALL_STREET_CHANNEL_ID}: {e}")
            fallback_message = f"🏦 **{title}**\n\n{description[:500]}...\n\n🔗 {url}"
            self._send_simple_message(WALL_STREET_CHANNEL_ID, fallback_message)

    async def send_crypto_analysis(self, analysis: 'CryptoAnalysis'):
        try:
            channel_id = self.crypto_channels.get(analysis.symbol)
            if not channel_id:
                print(f"No channel configured for {analysis.symbol}")
                return

            up_emoji = "📈"
            down_emoji = "📉"
            direction_emoji = up_emoji if analysis.predicted_direction == "up" else down_emoji

            embed_data = {
                "title": f"🔮 {analysis.symbol} Max Pain Analysis",
                "color": 0x00ff00 if analysis.predicted_direction == "up" else 0xff0000,
                "fields": [
                    {"name": "Current Price", "value": f"${analysis.current_price:,.2f}", "inline": True},
                    {"name": "Predicted Direction", "value": f"{direction_emoji} {analysis.predicted_direction.upper()}", "inline": True},
                    {"name": "Target Price", "value": f"${analysis.predicted_price:,.2f}", "inline": True},
                    {"name": "Confidence", "value": analysis.confidence, "inline": True},
                    {"name": "Analysis", "value": analysis.reasoning, "inline": False}
                ],
                "timestamp": datetime.utcnow().isoformat(),
                "footer": {"text": "Max Pain Analysis • Updated every 24 hours"}
            }

            print(f"📤 Sending {analysis.symbol} analysis to channel {channel_id}")
            print(f"Direction: {analysis.predicted_direction} | Target: ${analysis.predicted_price:,.2f}")
            print(f"Reasoning: {analysis.reasoning}")
            print("-" * 50)

        except Exception as e:
            print(f"Error sending Discord message: {e}")


# --- Wall Street Scraper Functionality (from wall_street_scraper.py) ---
SCRAPED_URLS_FILE = "wall_street_scraped_urls.txt"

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

class WallStreetScraper:
    def __init__(self, discord_bot: DiscordBot):
        self.discord_bot = discord_bot
        self.scraped_urls = self._load_scraped_urls()

    def _load_scraped_urls(self):
        if os.path.exists(SCRAPED_URLS_FILE):
            with open(SCRAPED_URLS_FILE, "r") as f:
                return set(f.read().splitlines())
        return set()

    def _save_scraped_urls(self):
        with open(SCRAPED_URLS_FILE, "w") as f:
            for url in self.scraped_urls:
                f.write(url + "\n")

    def _categorize_article(self, title, url):
        title_lower = title.lower()
        url_lower = url.lower()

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

    def _is_valid_article(self, title, url):
        if not title or not url:
            return False
        
        invalid_phrases = [
            "see the story", "read more", "click here", "follow",
            "subscribe", "login", "sign up"
        ]
        
        title_lower = title.lower().strip()
        
        if len(title_lower) < 10:
            return False
        
        for phrase in invalid_phrases:
            if phrase in title_lower:
                return False
        
        if "/article/" not in url:
            return False
        
        return True

    async def scrape_wall_street_news(self):
        new_scraped_urls = set()

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            try:
                await page.goto("https://ground.news/interest/wall-street", timeout=60000)
                await page.wait_for_selector("a[href*=\'/article/\']", timeout=15000)
                
            except Exception as e:
                print(f"Error loading Wall Street page: {e}")
                await browser.close()
                return

            article_links = await page.query_selector_all("a[href*=\'/article/\']")
            articles_to_post = []
            
            print(f"Found {len(article_links)} potential Wall Street article links")
            
            for i, link in enumerate(article_links):
                try:
                    url = await link.get_attribute("href")
                    if url and not url.startswith("http"):
                        url = f"https://ground.news{url}"
                    
                    if url and url not in self.scraped_urls:
                        title = await link.inner_text()
                        title = title.strip() if title else ""
                        
                        if not self._is_valid_article(title, url):
                            continue
                        
                        parent = link
                        for _ in range(3):
                            try:
                                parent_candidate = await parent.query_selector("xpath=..")
                                if parent_candidate:
                                    parent = parent_candidate
                                else:
                                    break
                            except:
                                break
                        
                        description = "Latest Wall Street news update"
                        if parent:
                            desc_selectors = ["p", ".summary", ".description", "[class*=\'desc\']", "[class*=\'excerpt\']"]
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
                        
                        date_posted = datetime.now().strftime("%Y-%m-%d")
                        if parent:
                            date_selectors = [".date", ".time", "[class*=\'date\']", "[class*=\'time\']", "time"]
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
                            "category": self._categorize_article(title, url)
                        }
                        
                        articles_to_post.append(article_data)
                        new_scraped_urls.add(url)
                        
                except Exception as e:
                    print(f"Error processing Wall Street article {i}: {e}")
                    continue

            await browser.close()
            
            if articles_to_post:
                print(f"Found {len(articles_to_post)} new valid Wall Street articles")
                for article in articles_to_post:
                    try:
                        print(f"Sending Wall Street article: {article["title"][:50]}...")
                        self.discord_bot.send_wall_street_embed(
                            title=f"🏦 {article["title"]}",
                            description=article["description"],
                            url=article["url"],
                            thumbnail_url=article.get("thumbnail_url"),
                            date_posted=article.get("date_posted"),
                            category=article.get("category")
                        )
                    except Exception as e:
                        print(f"Failed to send Wall Street article to Discord: {e}")
            else:
                print("No new Wall Street articles found.")

        self.scraped_urls.update(new_scraped_urls)
        self._save_scraped_urls()

    async def run_continuous(self):
        while True:
            print("Scraping Wall Street news...")
            await self.scrape_wall_street_news()
            print("Waiting 15 minutes before next Wall Street scrape...")
            await asyncio.sleep(900)  # Wait for 15 minutes


# --- Crypto Max Pain Analyzer Functionality (from crypto_max_pain_analyzer.py and coinglass_scraper.py) ---

@dataclass
class CryptoAnalysis:
    symbol: str
    current_price: float
    predicted_direction: str
    predicted_price: float
    confidence: str
    reasoning: str

class CoinglassScraper:
    def __init__(self):
        self.base_url = "https://www.coinglass.com/liquidation-maxpain"
        self.data = {}

    async def _extract_data_from_table(self, page):
        return await page.evaluate("""
            () => {
                const cryptoData = {};
                const rows = document.querySelectorAll(".table-row");

                rows.forEach(row => {
                    const symbolElement = row.querySelector(".symbol-name");
                    if (symbolElement) {
                        const symbol = symbolElement.innerText.trim();
                        if (["BTC", "ETH", "SOL"].includes(symbol)) {
                            const cells = row.querySelectorAll("div");
                            let price = "N/A";
                            let shortMaxPainPrice = "N/A";
                            let shortMaxPainAmount = "N/A";
                            let longMaxPainPrice = "N/A";
                            let longMaxPainAmount = "N/A";

                            if (cells.length >= 7) {
                                price = cells[2] ? cells[2].innerText.trim() : "N/A";
                                
                                shortMaxPainPrice = cells[3] ? cells[3].querySelector("div:nth-child(1)").innerText.trim() : "N/A";
                                shortMaxPainAmount = cells[3] ? cells[3].querySelector("div:nth-child(2)").innerText.trim() : "N/A";

                                longMaxPainPrice = cells[5] ? cells[5].querySelector("div:nth-child(1)").innerText.trim() : "N/A";
                                longMaxPainAmount = cells[5] ? cells[5].querySelector("div:nth-child(2)").innerText.trim() : "N/A";
                            }

                            cryptoData[symbol] = {
                                "price": price,
                                "short_max_pain": {
                                    "price": shortMaxPainPrice,
                                    "amount": shortMaxPainAmount
                                },
                                "long_max_pain": {
                                    "price": longMaxPainPrice,
                                    "amount": longMaxPainAmount
                                }
                            };
                        }
                    }
                });
                return cryptoData;
            }
        """)

    async def scrape_data(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.goto(self.base_url, wait_until="domcontentloaded")
            await asyncio.sleep(5)

            timeframes = {
                "3_day": "button:has-text(\"3 day\")",
                "1_week": "button:has-text(\"1 week\")",
                "1_month": "button:has-text(\"1 month\")"
            }
            
            for timeframe_name, selector in timeframes.items():
                print(f"Scraping for {timeframe_name}...")
                try:
                    await page.click(selector, timeout=15000)
                    await page.wait_for_load_state("networkidle")
                    await asyncio.sleep(3)
                except Exception as e:
                    print(f"Could not click {timeframe_name} button or wait for load: {e}")
                    continue

                self.data[timeframe_name] = await self._extract_data_from_table(page)
                if not self.data[timeframe_name]:
                    print(f"No data extracted for {timeframe_name}")

            await browser.close()
            return self.data

class FreeChatbotAPI:
    def __init__(self):
        self.api_url = "https://api.deepinfra.com/v1/openai/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer YOUR_API_KEY_HERE"  # Replace with actual API key
        }

    def analyze_max_pain_data(self, crypto_data: Dict[str, Any]) -> CryptoAnalysis:
        prompt = f"""
        Analyze the following cryptocurrency max pain data and predict price direction:

        Cryptocurrency Data:
        {json.dumps(crypto_data, indent=2)}

        Based on this max pain data across 3 day, 1 week, and 1 month timeframes, analyze:
        1. Which direction (up/down) is the price most likely to move?
        2. What target price is most probable?
        3. What's your confidence level (High/Medium/Low)?
        4. Provide reasoning based on the max pain theory.

        Max Pain Theory: The price tends to move toward the level that causes maximum financial pain (losses) to option holders.

        Respond in JSON format:
        {{
            "predicted_direction": "up" or "down",
            "predicted_price": numerical_value,
            "confidence": "High", "Medium", or "Low",
            "reasoning": "detailed explanation"
        }}
        """

        try:
            current_price = float(crypto_data["3_day"]["price"].replace(",", ""))
            short_max_pain_price = float(crypto_data["3_day"]["short_max_pain"]["price"].replace(",", ""))

            mock_response = {
                "predicted_direction": "up" if short_max_pain_price > current_price else "down",
                "predicted_price": short_max_pain_price,
                "confidence": "Medium",
                "reasoning": f"Based on max pain analysis, the short max pain price of {crypto_data['3_day']['short_max_pain']['price']} suggests price movement toward this level to maximize losses for option holders."
            }
            
            return CryptoAnalysis(
                symbol=crypto_data["symbol"],
                current_price=current_price,
                predicted_direction=mock_response["predicted_direction"],
                predicted_price=mock_response["predicted_price"],
                confidence=mock_response["confidence"],
                reasoning=mock_response["reasoning"]
            )
        except Exception as e:
            print(f"Error analyzing data: {e}")
            return None

class CryptoMaxPainAnalyzer:
    def __init__(self, discord_bot: DiscordBot):
        self.scraper = CoinglassScraper()
        self.llm_api = FreeChatbotAPI()
        self.discord_bot = discord_bot

    async def run_analysis(self):
        try:
            print("🚀 Starting Crypto Max Pain Analysis...")
            
            raw_data = await self.scraper.scrape_data()
            print(f"\n raw data: {str(raw_data["3_day"].get(crypto, {}))}")
            
            for crypto in ["BTC", "ETH", "SOL"]:
                print(f"\n📊 Analyzing {crypto}...")
                print(f"\n test 1")
                crypto_data = {
                    "symbol": crypto,
                    "3_day": raw_data["3_day"].get(crypto, {}),
                    "1_week": raw_data["1_week"].get(crypto, {}),
                    "1_month": ["1_month"].get(crypto, {})
                }
                print(f"\n test 2")
                if not crypto_data["3_day"] or not crypto_data["1_week"] or not crypto_data["1_month"]:
                    print(f"Skipping {crypto} due to missing data.")
                    continue

                print(f"\n test 3")
                analysis = self.llm_api.analyze_max_pain_data(crypto_data)
                
                if analysis:
                    await self.discord_bot.send_crypto_analysis(analysis)
                    await asyncio.sleep(2)
                else:
                    print(f"❌ Failed to analyze {crypto}")

            print("\n✅ Analysis complete!")
            
        except Exception as e:
            print(f"❌ Error in analysis pipeline: {str(e)}")

    def schedule_daily_analysis(self):
        schedule.every(24).hours.do(lambda: asyncio.run(self.run_analysis()))
        
        print("⏰ Scheduled daily analysis every 24 hours")
        print("🔄 Starting scheduler...")
        
        asyncio.run(self.run_analysis())
        
        while True:
            schedule.run_pending()
            time.sleep(60)


# --- Main Bot Runner (from main_bot_runner.py) ---
class MainBotRunner:
    def __init__(self, discord_token: str):
        self.discord_token = discord_token
        self.discord_bot = DiscordBot(self.discord_token)
        self.wall_street_scraper = WallStreetScraper(self.discord_bot)
        self.crypto_analyzer = CryptoMaxPainAnalyzer(self.discord_bot)
        
    def start_wall_street_scraper(self):
        print("🚀 Starting Wall Street News Scraper...")
        try:
            asyncio.run(self.wall_street_scraper.run_continuous())
        except Exception as e:
            print(f"❌ Error in Wall Street scraper: {e}")
            
    def start_crypto_analyzer(self):
        print("🚀 Starting Crypto Max Pain Analyzer...")
        try:
            self.crypto_analyzer.schedule_daily_analysis()
        except Exception as e:
            print(f"❌ Error in Crypto analyzer: {e}")
            
    def run_both_bots(self):
        print("🤖 Main Bot Runner Starting...")
        print("📰 Wall Street News Scraper - Every 15 minutes")
        print("📊 Crypto Max Pain Analyzer - Every 24 hours")
        print("=" * 60)
        
        wall_street_thread = threading.Thread(
            target=self.start_wall_street_scraper,
            name="WallStreetScraper",
            daemon=True
        )
        
        crypto_thread = threading.Thread(
            target=self.start_crypto_analyzer,
            name="CryptoAnalyzer", 
            daemon=True
        )
        
        wall_street_thread.start()
        crypto_thread.start()
        
        print("✅ Both bots started successfully!")
        print("🔄 Running continuously... Press Ctrl+C to stop")
        
        try:
            while True:
                time.sleep(60)
                
                if not wall_street_thread.is_alive():
                    print("⚠️ Wall Street scraper thread died, restarting...")
                    wall_street_thread = threading.Thread(
                        target=self.start_wall_street_scraper,
                        name="WallStreetScraper",
                        daemon=True
                    )
                    wall_street_thread.start()
                    
                if not crypto_thread.is_alive():
                    print("⚠️ Crypto analyzer thread died, restarting...")
                    crypto_thread = threading.Thread(
                        target=self.start_crypto_analyzer,
                        name="CryptoAnalyzer",
                        daemon=True
                    )
                    crypto_thread.start()
                    
        except KeyboardInterrupt:
            print("\n🛑 Stopping all bots...")
            print("👋 Goodbye!")
            sys.exit(0)

if __name__ == "__main__":
    import threading
    DISCORD_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
    
    runner = MainBotRunner(DISCORD_TOKEN)
    runner.run_both_bots()

