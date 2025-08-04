import asyncio
from playwright.async_api import async_playwright
import json
import re

class CoinglassScraper:
    def __init__(self):
        self.base_url = "https://www.coinglass.com/liquidation-maxpain"
        self.data = {}

    async def _extract_max_pain_data(self, page, crypto_symbol):
        # Find the row containing the crypto symbol
        # Looking for a div with class containing 'table-row' and then a span with the symbol name
        row_selector = f"div[class*=\'table-row\"]:has(span.symbol-name:text(\"{crypto_symbol}\"))"
        
        try:
            row_element = await page.wait_for_selector(row_selector, timeout=20000) # Increased timeout
        except Exception as e:
            print(f"Could not find row for {crypto_symbol} with selector {row_selector}: {e}")
            return None

        try:
            # Extracting data using more specific CSS selectors within the row_element
            # Based on visual inspection, the data seems to be in specific div children within the row
            # We will try to get all div elements and then pick by index, which is more stable than specific classes if they are dynamically generated
            
            # The structure seems to be: 
            # div.table-row
            #   div (rank)
            #   div (symbol)
            #   div (price)
            #   div (short max pain data)
            #   div (short distance)
            #   div (long max pain data)
            #   div (long distance)

            # Let's try to get the innerText of the row and parse it, as the structure is complex
            row_text = await row_element.inner_text()
            
            # Regex to find prices and amounts. Prices start with $, amounts end with M or K.
            prices = re.findall(r"\$([0-9,]+\.?[0-9]*)", row_text)
            amounts = re.findall(r"([0-9,]+\.?[0-9]*[MK])", row_text)

            price = prices[0] if len(prices) > 0 else "N/A"
            short_max_pain_price = prices[1] if len(prices) > 1 else "N/A"
            short_max_pain_amount = amounts[0] if len(amounts) > 0 else "N/A"
            long_max_pain_price = prices[2] if len(prices) > 2 else "N/A"
            long_max_pain_amount = amounts[1] if len(amounts) > 1 else "N/A"

            return {
                "price": price,
                "short_max_pain": {
                    "price": short_max_pain_price,
                    "amount": short_max_pain_amount
                },
                "long_max_pain": {
                    "price": long_max_pain_price,
                    "amount": long_max_pain_amount
                }
            }
        except Exception as e:
            print(f"Error extracting data for {crypto_symbol}: {e}")
            return None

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
            cryptos = ["BTC", "ETH", "SOL"]

            for timeframe_name, selector in timeframes.items():
                print(f"Scraping for {timeframe_name}...")
                try:
                    await page.click(selector, timeout=15000) # Increased timeout for click
                    await page.wait_for_load_state("networkidle")
                    await asyncio.sleep(3)  # Wait for data to update after click
                except Exception as e:
                    print(f"Could not click {timeframe_name} button or wait for load: {e}")
                    continue

                self.data[timeframe_name] = {}
                for crypto in cryptos:
                    print(f"  Extracting {crypto} data...")
                    crypto_data = await self._extract_max_pain_data(page, crypto)
                    if crypto_data:
                        self.data[timeframe_name][crypto] = crypto_data

            await browser.close()
            return self.data

if __name__ == "__main__":
    scraper = CoinglassScraper()
    data = asyncio.run(scraper.scrape_data())
    print(json.dumps(data, indent=4))

