import os
import telebot
import requests
from flask import Flask

# 1. Initialize Flask Web Server (Required for Render's free web tier)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!", 200

# 2. Initialize Telegram Bot
BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

# Welcome Message when someone starts the bot
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "👋 Welcome to the Logo Generator Bot!\n\n"
        "Just reply with a description of the logo you want, "
        "and I will create it for you! For example:\n"
        "'A minimalist clean logo for a coffee shop named Brew'"
    )
    bot.reply_to(message, welcome_text)

# Handle user text and generate the logo
@bot.message_handler(func=lambda message: True)
def generate_logo(message):
    user_prompt = message.text
    chat_id = message.chat.id
    
    # Notify the user that the bot is working
    status_msg = bot.send_message(chat_id, "🎨 Designing your logo... Please wait a few seconds!")
    
    try:
        # Enhance the prompt slightly to make it look like a high-quality logo
        enhanced_prompt = f"Professional clean vector logo, {user_prompt}, white background, minimalist, modern, graphic design"
        
        # We use Pollinations AI for free instant image generation
        image_url = f"https://image.pollinations.ai/p/{requests.utils.quote(enhanced_prompt)}?width=1024&height=1024&seed=42"
        
        # Send the generated image directly to the Telegram user
        bot.send_photo(chat_id, photo=image_url, caption=f"✨ Here is your logo for: '{user_prompt}'")
        
        # Delete the "Designing..." status message to keep the chat clean
        bot.delete_message(chat_id, status_msg.message_id)
        
    except Exception as e:
        bot.edit_message_text(f"❌ Oops, something went wrong while creating your logo. Please try again.", chat_id, status_msg.message_id)
        print(f"Error: {e}")

# Run bot polling in a non-blocking background step or directly for Render
if __name__ == "__main__":
    # Start Telegram polling in a separate background logic if needed, 
    # but for simple Render deployment, we can invoke polling like this:
    import threading
    threading.Thread(target=bot.infinity_polling, daemon=True).start()
    
    # Render binds to the PORT environment variable automatically
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
