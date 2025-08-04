#!/usr/bin/env python3
"""
Main Bot Runner - Combines Wall Street News Scraper and Crypto Max Pain Analyzer
"""

import asyncio
import threading
import time
from datetime import datetime
import sys
import os

# Import the Wall Street scraper
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import both bot classes
from wall_street_scraper import WallStreetScraper
from crypto_max_pain_analyzer import CryptoMaxPainAnalyzer

class MainBotRunner:
    def __init__(self, discord_token: str):
        self.discord_token = discord_token
        self.wall_street_scraper = None
        self.crypto_analyzer = None
        
    def start_wall_street_scraper(self):
        """Start the Wall Street news scraper in a separate thread"""
        print("🚀 Starting Wall Street News Scraper...")
        try:
            self.wall_street_scraper = WallStreetScraper(self.discord_token)
            # Run the scraper continuously
            asyncio.run(self.wall_street_scraper.run_continuous())
        except Exception as e:
            print(f"❌ Error in Wall Street scraper: {e}")
            
    def start_crypto_analyzer(self):
        """Start the crypto max pain analyzer in a separate thread"""
        print("🚀 Starting Crypto Max Pain Analyzer...")
        try:
            self.crypto_analyzer = CryptoMaxPainAnalyzer(self.discord_token)
            # Run the analyzer with daily schedule
            self.crypto_analyzer.schedule_daily_analysis()
        except Exception as e:
            print(f"❌ Error in Crypto analyzer: {e}")
            
    def run_both_bots(self):
        """Run both bots simultaneously using threading"""
        print("🤖 Main Bot Runner Starting...")
        print("📰 Wall Street News Scraper - Every 15 minutes")
        print("📊 Crypto Max Pain Analyzer - Every 24 hours")
        print("=" * 60)
        
        # Create threads for both bots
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
        
        # Start both threads
        wall_street_thread.start()
        crypto_thread.start()
        
        print("✅ Both bots started successfully!")
        print("🔄 Running continuously... Press Ctrl+C to stop")
        
        try:
            # Keep the main thread alive
            while True:
                time.sleep(60)  # Check every minute
                
                # Check if threads are still alive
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
    # Discord bot token
    DISCORD_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
    
    # Initialize and run both bots
    runner = MainBotRunner(DISCORD_TOKEN)
    runner.run_both_bots()

