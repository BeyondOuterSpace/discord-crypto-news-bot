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
import discord
from discord.ext import commands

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
        """Extracts data for BTC, ETH, SOL from the currently displayed table."""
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

                            // Assuming a consistent structure of divs within the row
                            // This might need adjustment based on actual DOM inspection
                            if (cells.length >= 7) { // At least 7 divs for rank, symbol, price, short, short_dist, long, long_dist
                                price = cells[2] ? cells[2].innerText.trim() : "N/A";
                                
                                // Short Max Pain (price and amount)
                                shortMaxPainPrice = cells[3] ? cells[3].querySelector("div:nth-child(1)").innerText.trim() : "N/A";
                                shortMaxPainAmount = cells[3] ? cells[3].querySelector("div:nth-child(2)").innerText.trim() : "N/A";

                                // Long Max Pain (price and amount)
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
            await asyncio.sleep(5) # Give more time for the page to fully render

            timeframes = {
                "3_day": "button:has-text(\"3 day\")",
                "1_week": "button:has-text(\"1 week\")",
                "1_month": "button:has-text(\"1 month\")"
            }
            
            for timeframe_name, selector in timeframes.items():
                print(f"Scraping for {timeframe_name}...")
                try:
                    await page.click(selector, timeout=15000) # Increased timeout for click
                    await page.wait_for_load_state("networkidle")
                    await asyncio.sleep(3)  # Wait for data to update after click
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
        """Analyze max pain data using LLM"""
        
        # Prepare the prompt for the LLM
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
            # Mock response for demonstration - replace with actual API call
            # Access current_price from the nested structure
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

class DiscordBot:
    def __init__(self, token: str):
        self.token = token
        self.channels = {
            "BTC": 1401594374424494253,
            "ETH": 1401594422193422478,
            "SOL": 1401594637558349845
        }

    async def send_analysis(self, analysis: CryptoAnalysis):
        """Send analysis to appropriate Discord channel"""
        try:
            # Mock Discord posting - replace with actual Discord API calls
            channel_id = self.channels.get(analysis.symbol)
            if not channel_id:
                print(f"No channel configured for {analysis.symbol}")
                return

            # Use variables for emojis to avoid f-string backslash issues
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

class CryptoMaxPainAnalyzer:
    def __init__(self, discord_token: str):
        self.scraper = CoinglassScraper()
        self.llm_api = FreeChatbotAPI()
        self.discord_bot = DiscordBot(discord_token)

    async def run_analysis(self):
        """Run complete analysis pipeline"""
        try:
            print("🚀 Starting Crypto Max Pain Analysis...")
            
            # Step 1: Scrape data from Coinglass
            raw_data = await self.scraper.scrape_data()
            
            # Step 2: Analyze each cryptocurrency
            for crypto in ["BTC", "ETH", "SOL"]:
                print(f"\n📊 Analyzing {crypto}...")
                
                # Prepare data for LLM
                crypto_data = {
                    "symbol": crypto,
                    "3_day": raw_data["3_day"].get(crypto, {}),
                    "1_week": raw_data["1_week"].get(crypto, {}),
                    "1_month": raw_data["1_month"].get(crypto, {})
                }
                
                # Check if essential data is missing
                if not crypto_data["3_day"] or not crypto_data["1_week"] or not crypto_data["1_month"]:
                    print(f"Skipping {crypto} due to missing data.")
                    continue

                # Step 3: Get LLM analysis
                analysis = self.llm_api.analyze_max_pain_data(crypto_data)
                
                if analysis:
                    # Step 4: Send to Discord
                    await self.discord_bot.send_analysis(analysis)
                    
                    # Small delay between posts
                    await asyncio.sleep(2)
                else:
                    print(f"❌ Failed to analyze {crypto}")

            print("\n✅ Analysis complete!")
            
        except Exception as e:
            print(f"❌ Error in analysis pipeline: {e}")

    def schedule_daily_analysis(self):
        """Schedule the analysis to run every 24 hours"""
        schedule.every(24).hours.do(lambda: asyncio.run(self.run_analysis()))
        
        print("⏰ Scheduled daily analysis every 24 hours")
        print("🔄 Starting scheduler...")
        
        # Run once immediately
        asyncio.run(self.run_analysis())
        
        # Then run on schedule
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

if __name__ == "__main__":
    # Discord bot token
    DISCORD_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
    
    # Initialize and run the analyzer
    analyzer = CryptoMaxPainAnalyzer(DISCORD_TOKEN)
    
    print("🎯 Crypto Max Pain Analyzer Starting...")
    print("📈 Analyzing BTC, ETH, SOL max pain data")
    print("🤖 Using Free LLM API for predictions")
    print("📱 Posting to Discord channels every 24 hours")
    print("=" * 60)
    
    # Run the scheduled analysis
    analyzer.schedule_daily_analysis()

