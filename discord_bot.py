import requests
import time

DISCORD_BOT_TOKEN = "MTQwMTYyNTk0Nzg0ODgzOTE4OA.Gr0xbm.qNw85YjHGL4XJpXjrUhlR7bfVqUFcfDz_Gr9y0"
DISCORD_CHANNEL_ID = "1401627124812611674"

def send_discord_message(message):
    url = f"https://discord.com/api/v9/channels/{DISCORD_CHANNEL_ID}/messages"
    headers = {
        "Authorization": f"Bot {DISCORD_BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "content": message
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()  # Raise an exception for bad status codes
    print(f"Message sent to Discord: {message}")
    time.sleep(1) # Add a 1-second delay to avoid rate limits

if __name__ == "__main__":
    # This is a placeholder for testing. In the final script, this will be called by the scraper.
    send_discord_message("Hello from the Ground News Scraper bot!")


