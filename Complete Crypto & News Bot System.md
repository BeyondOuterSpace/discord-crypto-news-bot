# Complete Crypto & News Bot System

This system combines two powerful bots:
1. **Wall Street News Scraper** - Scrapes Ground News for Wall Street-related articles
2. **Crypto Max Pain Analyzer** - Analyzes cryptocurrency max pain data and provides predictions

## 🚀 Features

### Wall Street News Scraper
- Scrapes https://ground.news/interest/wall-street every 15 minutes
- Covers topics: Stock Markets, US Economy, S&P 500, Meta, Tariffs, Cryptocurrency, AI, Donald Trump
- Posts rich Discord embeds with:
  - Article title and description
  - Publication date
  - Thumbnail images
  - Category classification
  - Direct "Read More" links
- Duplicate prevention to avoid spam
- Posts to Discord channel: `1401627124812611674`

### Crypto Max Pain Analyzer
- Scrapes https://www.coinglass.com/liquidation-maxpain every 24 hours
- Analyzes BTC, ETH, SOL max pain data across 3 timeframes (3 day, 1 week, 1 month)
- Uses Free LLM API for price direction predictions
- Posts analysis to separate Discord channels:
  - BTC: `1401594374424494253`
  - ETH: `1401594422193422478`
  - SOL: `1401594637558349845`

## 📁 File Structure

```
├── main_bot_runner.py              # Main script to run both bots
├── wall_street_scraper.py          # Wall Street news scraper
├── enhanced_discord_bot.py         # Enhanced Discord bot for news
├── crypto_max_pain_analyzer.py     # Crypto max pain analyzer
├── coinglass_scraper.py            # Coinglass data scraper
├── README_complete_system.md       # This documentation
└── requirements.txt                # Python dependencies
```

## 🛠️ Installation

### 1. Install Python Dependencies

```bash
pip install playwright discord.py schedule requests beautifulsoup4 asyncio
playwright install
```

### 2. Install System Dependencies (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install -y libgstreamer-plugins-bad1.0-0
```

### 3. Configure Discord Bot

1. Create a Discord application at https://discord.com/developers/applications
2. Create a bot and get the token
3. Invite the bot to your server with "Send Messages" permission
4. Update the `DISCORD_TOKEN` in the scripts

### 4. Configure Free LLM API (Optional)

1. Get an API key from https://github.com/SourceryAI/Free-Chatbot-API
2. Update the `Authorization` header in `FreeChatbotAPI` class

## 🚀 Usage

### Run Both Bots Together

```bash
python3 main_bot_runner.py
```

### Run Individual Bots

**Wall Street News Scraper:**
```bash
python3 wall_street_scraper.py
```

**Crypto Max Pain Analyzer:**
```bash
python3 crypto_max_pain_analyzer.py
```

## 📊 Bot Behavior

### Wall Street News Scraper
- **Frequency**: Every 15 minutes
- **Source**: https://ground.news/interest/wall-street
- **Output**: Rich Discord embeds with article details
- **Filtering**: Removes navigation links and low-quality content

### Crypto Max Pain Analyzer
- **Frequency**: Every 24 hours
- **Source**: https://www.coinglass.com/liquidation-maxpain
- **Analysis**: Uses max pain theory to predict price movements
- **Output**: Detailed analysis with confidence levels and reasoning

## 🔧 Customization

### Adding New Cryptocurrencies

Edit the `cryptos` list in `CoinglassScraper`:
```python
cryptos = ["BTC", "ETH", "SOL", "ADA", "DOT"]  # Add more symbols
```

### Changing Update Frequencies

**Wall Street Scraper:**
```python
await asyncio.sleep(900)  # 900 seconds = 15 minutes
```

**Crypto Analyzer:**
```python
schedule.every(24).hours.do(...)  # Change to desired frequency
```

### Adding New News Topics

Update the filtering logic in `wall_street_scraper.py`:
```python
wall_street_keywords = [
    "stock markets", "us economy", "s&p 500", "meta", "tariffs",
    "cryptocurrency", "artificial intelligence", "donald trump",
    "your_new_topic"  # Add here
]
```

## 🛡️ Error Handling

- **Network Issues**: Automatic retry with exponential backoff
- **Scraping Failures**: Graceful degradation with error logging
- **Discord API Limits**: Built-in rate limiting and delays
- **Thread Management**: Automatic restart of failed threads

## 📝 Logging

Both bots provide detailed console output:
- ✅ Success indicators
- ❌ Error messages
- 📊 Data extraction status
- 📤 Discord posting confirmations

## 🔒 Security Notes

- Keep Discord bot tokens secure
- Don't commit tokens to version control
- Use environment variables for production
- Monitor bot permissions regularly

## 🚨 Troubleshooting

### Common Issues

1. **Playwright Browser Issues**
   ```bash
   playwright install --force
   ```

2. **Discord Permission Errors**
   - Check bot has "Send Messages" permission
   - Verify channel IDs are correct

3. **Scraping Failures**
   - Website structure may have changed
   - Check selectors in scraper code
   - Verify network connectivity

### Debug Mode

Add debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance

- **Memory Usage**: ~100-200MB per bot
- **CPU Usage**: Low, mostly I/O bound
- **Network**: Moderate, depends on scraping frequency
- **Storage**: Minimal, only stores scraped URLs for deduplication

## 🔄 Updates

To update the system:
1. Pull latest code changes
2. Update dependencies: `pip install -r requirements.txt --upgrade`
3. Restart the bots: `python3 main_bot_runner.py`

## 📞 Support

For issues or questions:
1. Check the console output for error messages
2. Verify all dependencies are installed
3. Ensure Discord bot permissions are correct
4. Check network connectivity to target websites

## 🎯 Future Enhancements

- [ ] Web dashboard for monitoring
- [ ] Database storage for historical data
- [ ] More sophisticated LLM integration
- [ ] Additional cryptocurrency exchanges
- [ ] Sentiment analysis for news articles
- [ ] Price alerts and notifications
- [ ] Multi-language support

---

**Note**: This system is for educational and informational purposes. Always verify information from multiple sources before making financial decisions.

