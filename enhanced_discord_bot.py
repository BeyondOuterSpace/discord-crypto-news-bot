import requests
import time
import json

DISCORD_BOT_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
DISCORD_CHANNEL_ID = "1401627124812611674"

def send_discord_message(message):
    """Send a simple text message to Discord"""
    url = f"https://discord.com/api/v9/channels/{DISCORD_CHANNEL_ID}/messages"
    headers = {
        "Authorization": f"Bot {DISCORD_BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "content": message
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    print(f"Message sent to Discord: {message[:100]}...")
    time.sleep(2)  # Add a 2-second delay to avoid rate limits

def send_discord_embed(title, description, url, thumbnail_url=None, date_posted=None, category=None):
    """Send a rich embed message to Discord"""
    discord_url = f"https://discord.com/api/v9/channels/{DISCORD_CHANNEL_ID}/messages"
    headers = {
        "Authorization": f"Bot {DISCORD_BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Create embed object
    embed = {
        "title": title[:256],  # Discord title limit
        "description": description[:4096],  # Discord description limit
        "url": url,
        "color": 0x1f8b4c,  # Green color for Wall Street news
        "timestamp": f"{date_posted}T00:00:00.000Z" if date_posted else None,
        "footer": {
            "text": f"Category: {category}" if category else "Wall Street News"
        }
    }
    
    # Add thumbnail if available
    if thumbnail_url:
        embed["thumbnail"] = {"url": thumbnail_url}
    
    # Add fields for better organization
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
        print(f"Rich embed sent to Discord: {title[:50]}...")
        time.sleep(2)  # Add delay to avoid rate limits
    except requests.exceptions.RequestException as e:
        print(f"Failed to send embed to Discord: {e}")
        # Fallback to simple message
        fallback_message = f"🏦 **{title}**\n\n{description[:500]}...\n\n🔗 {url}"
        send_discord_message(fallback_message)

def send_wall_street_article(article_data):
    """Send a Wall Street article as a rich Discord embed"""
    send_discord_embed(
        title=f"🏦 {article_data['title']}",
        description=article_data['description'],
        url=article_data['url'],
        thumbnail_url=article_data.get('thumbnail_url'),
        date_posted=article_data.get('date_posted'),
        category=article_data.get('category')
    )

if __name__ == "__main__":
    # Test the enhanced Discord bot
    test_article = {
        "title": "Test Wall Street Article",
        "description": "This is a test description for a Wall Street article to verify the Discord bot functionality.",
        "url": "https://ground.news/test",
        "thumbnail_url": "https://example.com/test-image.jpg",
        "date_posted": "2025-08-03",
        "category": "Stock Markets"
    }
    send_wall_street_article(test_article)

