# Wall Street News Discord Bot

An enhanced Python script that scrapes Wall Street-related articles from Ground News and posts them to Discord with rich embeds including title, date, description, thumbnail, and read more link.

## Features

- **Targeted Scraping**: Focuses specifically on Wall Street news from https://ground.news/interest/wall-street
- **Rich Discord Embeds**: Posts articles with formatted embeds including thumbnails and detailed information
- **Smart Categorization**: Automatically categorizes articles into specific Wall Street topics
- **Quality Filtering**: Filters out non-article links and low-quality content
- **Duplicate Prevention**: Tracks previously posted articles to avoid spam
- **Real-time Monitoring**: Runs continuously, checking for new articles every 15 minutes

## Wall Street Topics Covered

The bot specifically monitors and categorizes articles related to:

- 📈 **Stock Markets** - S&P 500, Dow Jones, NASDAQ, market movements
- 💰 **US Economy** - Economic indicators, GDP, financial reports
- 🏢 **Meta** - Facebook/Meta company news and updates
- 🚢 **Tariffs** - Trade policies, import/export news
- ₿ **Cryptocurrency** - Bitcoin, Ethereum, blockchain news
- 🤖 **Artificial Intelligence** - AI developments affecting markets
- 🏛️ **Donald Trump** - Political news affecting Wall Street
- 🏦 **Wall Street General** - Other financial and business news

## Requirements

- Python 3.7+
- Playwright
- requests

## Installation

1. **Download the script files:**
   - `wall_street_scraper.py` - Main scraper script
   - `enhanced_discord_bot.py` - Enhanced Discord bot with rich embeds

2. **Install required Python packages:**
   ```bash
   pip install playwright requests
   playwright install
   ```

3. **Install system dependencies for Playwright (Ubuntu/Debian):**
   ```bash
   sudo apt-get update
   sudo apt-get install -y libgtk-4-1 libatomic1 libevent-2.1-7 libgstreamer-plugins-base1.0-0 libwebpdemux2 libavif13 libenchant-2-2 libsecret-1-0 libmanette-0.2-0
   ```

## Discord Bot Setup

### 1. Create Discord Application and Bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name (e.g., "Wall Street News Bot")
3. Go to "Bot" in the left sidebar
4. Click "Add Bot"
5. Copy the bot token (keep this secure!)

### 2. Set Bot Permissions

1. Go to "OAuth2" → "URL Generator"
2. Select "bot" scope
3. Select these bot permissions:
   - Send Messages
   - Embed Links
   - Attach Files
   - Read Message History

### 3. Invite Bot to Your Server

1. Use the generated URL from step 2 to invite the bot to your Discord server
2. Make sure the bot has permission to post in your desired channel

### 4. Get Channel ID

1. Enable Developer Mode in Discord (User Settings → Advanced → Developer Mode)
2. Right-click on your desired channel and select "Copy ID"

### 5. Update Configuration

Edit `enhanced_discord_bot.py` and replace:
- `DISCORD_BOT_TOKEN` with your bot token
- `DISCORD_CHANNEL_ID` with your channel ID

## Usage

### Running the Scraper

```bash
python3 wall_street_scraper.py
```

The script will:
1. Connect to Ground News Wall Street section
2. Scrape new articles with detailed information
3. Filter and categorize articles
4. Post rich embeds to Discord with:
   - 📰 Article title
   - 📅 Publication date
   - 📝 Article description/summary
   - 🖼️ Thumbnail image (when available)
   - 🏷️ Category classification
   - 🔗 Direct link to full article
5. Wait 15 minutes and repeat

### Discord Message Format

Each article is posted as a rich embed containing:

```
🏦 Wall Street News Update

📰 Title: [Article Title]
📅 Date: [Publication Date]
📝 Description: [Article Summary]
🏷️ Category: [Categorized Topic]
🔗 Read More: [Direct Link]
🖼️ [Thumbnail Image if available]
```

## Files Created

- `wall_street_scraped_urls.txt` - Stores URLs of previously scraped articles

## Customization

### Changing Check Interval

Edit the `asyncio.sleep(900)` line in `main()` to change the check interval:
- 900 = 15 minutes (default)
- 600 = 10 minutes
- 1800 = 30 minutes

### Adding New Categories

Modify the `categorize_article()` function in `wall_street_scraper.py`:

```python
elif "new_keyword" in title_lower:
    return "🆕 New Category"
```

### Customizing Discord Embeds

Edit the `send_discord_embed()` function in `enhanced_discord_bot.py` to modify:
- Embed colors
- Field layouts
- Footer text
- Thumbnail positioning

### Filtering Articles

Modify the `is_valid_article()` function to add custom filtering rules:

```python
# Add custom filters
if "unwanted_keyword" in title_lower:
    return False
```

## Advanced Features

### Rich Embed Support

The enhanced Discord bot supports:
- **Colored embeds** - Green theme for financial news
- **Thumbnails** - Article images when available
- **Organized fields** - Category and date in separate fields
- **Clickable links** - Direct links to full articles
- **Fallback messaging** - Simple text if embeds fail

### Smart Content Filtering

The scraper includes intelligent filtering to:
- Remove navigation links ("See the Story", "Read More")
- Filter out short or meaningless titles
- Validate article URLs
- Remove duplicate content

### Error Handling

Robust error handling includes:
- Network timeout management
- Discord rate limit handling
- Graceful failure recovery
- Detailed error logging

## Troubleshooting

### Common Issues

**No articles found:**
- Check if Ground News website structure has changed
- Verify internet connection
- Check console output for specific errors

**Discord rate limits:**
- The bot includes 2-second delays between messages
- For heavy usage, consider increasing delays
- Monitor Discord API rate limits

**Playwright issues:**
- Ensure all system dependencies are installed
- Try increasing timeout values
- Check browser compatibility

**Missing thumbnails:**
- Some articles may not have images
- The bot gracefully handles missing thumbnails
- Images are automatically formatted for Discord

### Performance Optimization

**For high-volume usage:**
- Increase check intervals to reduce server load
- Implement article priority filtering
- Consider using Discord webhooks for better performance

**For better accuracy:**
- Regularly update category keywords
- Monitor and adjust filtering rules
- Test with different Ground News sections

## Security Notes

- Keep your Discord bot token secure and never share it publicly
- The bot only reads public Ground News content
- No personal data is collected or stored
- All scraped URLs are stored locally for duplicate prevention

## Support

For issues or questions:
1. Check the console output for error messages
2. Verify Discord bot permissions
3. Ensure Ground News website accessibility
4. Review filtering rules for content quality

## License

This script is provided as-is for educational and personal use. Please respect Ground News' terms of service and Discord's API guidelines when using this bot.

