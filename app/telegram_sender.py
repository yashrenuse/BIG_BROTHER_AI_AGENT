import pandas as pd
from telegram import Bot
import os
import json

BOT_TOKEN = "8008951149:AAGSz7uNuY0bPBDPA4U5k4BexZDNOYK9UlY"

def send_jobs_to_user(username, chat_id):
    file_path = f"app/recommendations/{username}_recommendations.csv"
    if not os.path.exists(file_path):
        print(f"❌ No recommendations for {username}")
        return

    df = pd.read_csv(file_path)
    msg = "📦 *Today's Gigs*\n\n"

    for _, row in df.iterrows():
        msg += f"🔹 [{row['title']}]({row['link']})\n\n"

    bot = Bot(token=BOT_TOKEN)
    bot.send_message(chat_id=chat_id, text=msg, parse_mode="Markdown")
    print(f"✅ Sent gigs to {username}")
