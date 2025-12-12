from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)
import os
import json

from app.auto_scraper import dynamic_scraper  # Your scraper function
from app.recommender import recommend_for_user
from app.telegram_sender import send_jobs_to_user

BOT_TOKEN = "8008951149:AAGSz7uNuY0bPBDPA4U5k4BexZDNOYK9UlY"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.effective_chat.username or update.effective_user.first_name
    chat_id = update.effective_chat.id
    user_file = f"app/users/{username}.json"
    os.makedirs("app/users", exist_ok=True)

    if not os.path.exists(user_file):
        user_data = {
            "username": username,
            "chat_id": chat_id,
            "mode": None,
            "plan": "free",
            "preferences": [],
            "wallet": 0,
            "affiliate": {"code": username, "joined_users": [], "pro_referrals": 0},
        }
        with open(user_file, "w") as f:
            json.dump(user_data, f, indent=2)
        await update.message.reply_text(
            f"✅ Welcome {username}! Your Chat ID is saved. Let's get started."
        )
        keyboard = [["Skilled", "Non-Skilled", "Both"]]
        await update.message.reply_text(
            "💼 How would you like to earn money?",
            reply_markup=ReplyKeyboardMarkup(
                keyboard, one_time_keyboard=True, resize_keyboard=True
            ),
        )
    else:
        await update.message.reply_text("👋 Welcome back! You're already registered.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.effective_chat.username or update.effective_user.first_name
    user_file = f"app/users/{username}.json"
    text = update.message.text.strip()

    if not os.path.exists(user_file):
        await update.message.reply_text("❌ You need to start first using /start")
        return

    with open(user_file, "r") as f:
        user_data = json.load(f)

    # Mode selection
    if text in ["Skilled", "Non-Skilled", "Both"]:
        user_data["mode"] = text
        with open(user_file, "w") as f:
            json.dump(user_data, f, indent=2)
        if text == "Skilled":
            await update.message.reply_text(
                "🧠 You've selected *Skilled Mode*\n"
                "🔎 You’ll receive job gigs from trusted websites\n"
                "📥 Sent daily based on your preferences\n\n"
                "✍️ Enter 3–5 skills/keywords, separated by commas (e.g. python, remote, intern):",
                parse_mode="Markdown",
            )
        elif text == "Non-Skilled":
            await update.message.reply_text(
                "🧰 You've selected *Non-Skilled Mode*\n"
                "🚀 You’ll get micro-earning tasks (app reviews, referrals, feedback)\n"
                "💸 Earn ₹50–₹300 daily\n\n"
                "👇 Now choose a plan: Free / Pro / Premium",
                parse_mode="Markdown",
            )
        elif text == "Both":
            await update.message.reply_text(
                "🔀 You've selected *Both Modes*\n"
                "You'll get both skilled job gigs & daily micro tasks.\n\n"
                "✍️ Now enter your job preferences (e.g. python, remote):",
                parse_mode="Markdown",
            )
        return

    # Preference capture
    if user_data.get("mode") in ["Skilled", "Both"] and not user_data.get("preferences"):
        prefs = [p.strip().lower() for p in text.split(",") if p.strip()]
        user_data["preferences"] = prefs
        with open(user_file, "w") as f:
            json.dump(user_data, f, indent=2)
        await update.message.reply_text(
            f"✅ Preferences saved: {', '.join(prefs)}\n👉 Now select a plan: Free / Pro / Premium"
        )
        return

    # Plan selection
    if text.lower() in ["free", "pro", "premium"]:
        user_data["plan"] = text.lower()
        with open(user_file, "w") as f:
            json.dump(user_data, f, indent=2)
        plan = text.lower()
        plan_details = {
            "free": "💡 1 gig/week. Basic support.",
            "pro": "🔥 3 skill-matched gigs/day. ₹149/week.",
            "premium": "👑 Unlimited gigs. VIP support. ₹249/week.",
        }
        await update.message.reply_text(
            f"✅ You’ve selected *{plan.title()} Plan*!\n{plan_details[plan]}",
            parse_mode="Markdown",
        )
        if plan in ["pro", "premium"]:
            await update.message.reply_text(
                "💳 *Payment Required to Activate Your Plan*\n\n"
                "📍 UPI ID: *yashrenuse21@okaxis*\n"
                f"💰 Amount: ₹149 (Pro) or ₹249 (Premium)\n\n"
                "📸 Upload a screenshot here after payment.",
                parse_mode="Markdown",
            )
        await update.message.reply_text(
            f"📦 *Plan Summary*\n👤 Mode: {user_data['mode']}\n💳 Plan: {plan.title()}\n"
            f"📌 Preferences: {', '.join(user_data.get('preferences', [])) or 'N/A'}\n\n"
            "📅 You'll get gigs every morning at 10:00 AM.\n"
            "⏳ But here's a welcome gig just to get you started 👇",
            parse_mode="Markdown",
        )
        chat_id = user_data["chat_id"]
        try:
            if user_data["mode"] in ["Skilled", "Both"]:
                await update.message.reply_text(
                    "🔍 Finding fresh jobs for your skills...", parse_mode="Markdown"
                )
                dynamic_scraper(user_data.get("preferences", ["python"]))
                with open("app/jobs/scraped_jobs.json") as f:
                    jobs = json.load(f)
                if jobs:
                    msg = "📦 *Today's Gigs*\n\n"
                    for job in jobs:
                        msg += f"🔹 <a href='{job['link']}'>{job['title']}</a>\n"
                    await update.message.reply_text(
                        msg, parse_mode="HTML", disable_web_page_preview=False
                    )
                else:
                    await update.message.reply_text(
                        "❌ No jobs found right now. Please try again soon or change your skills."
                    )
                await update.message.reply_text(
                    "✅ Here are your gigs! More will come daily at 10AM 🎉"
                )
            elif user_data["mode"] == "Non-Skilled":
                if plan == "free":
                    ref_link = f"https://t.me/bigbrother_gigs_bot?start={username}"
                    await update.message.reply_text(
                        f"📢 *Promote & Earn!*\n\n🌐 Your invite link: `{ref_link}`\n"
                        "💸 Earn ₹50 for every 2 people who join using your link\n"
                        "🎁 Pro upgrade referrals earn you ₹100 for every 2!\n\n"
                        "⚡ Upgrade to Pro to unlock real paying micro tasks.",
                        parse_mode="Markdown",
                    )
                else:
                    await update.message.reply_text("🎉 Welcome, PRO user! Here's your first task:")
                    await update.message.reply_text(
                        "📌 Task: Refer 2 friends who upgrade Pro = Earn ₹100\n📝 More micro tasks coming daily at 10AM."
                    )
        except Exception as e:
            await update.message.reply_text(f"❌ Error during scraping or sending: {str(e)}")
        return

    await update.message.reply_text("ℹ️ Please use /start and follow the steps in order.")


async def update_preferences(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.effective_chat.username or update.effective_user.first_name
    user_file = f"app/users/{username}.json"
    if not os.path.exists(user_file):
        await update.message.reply_text("❌ You’re not registered. Use /start.")
        return
    with open(user_file, "r") as f:
        user_data = json.load(f)
    user_data["preferences"] = []
    with open(user_file, "w") as f:
        json.dump(user_data, f, indent=2)
    await update.message.reply_text(
        "🧼 Preferences cleared.\n✍️ Now enter new preferences (e.g., python, data, intern):"
    )


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *About Big Brother*\n\n"
        "Big Brother is India’s 1st AI-powered Telegram earning bot.\n"
        "Skilled or not, if you're willing — you're earning! 💰\n\n"
        "✅ Freelance Gigs for Skilled Users\n"
        "🧱 Referral + Micro-tasks for Non-Skilled\n"
        "💥 Powered by scraping thousands of sites daily",
        parse_mode="Markdown",
    )


app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("update", update_preferences))
app.add_handler(CommandHandler("about", about))
app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
app.run_polling()
