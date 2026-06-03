import logging
import asyncio
from telegram.ext import ApplicationBuilder, CommandHandler
from config import BOT_TOKEN
from handlers import start_command, status_command, stop_command, enroll_command, check_command

# Secure Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler("secure_bot.log"),  # File logging only (stealth)
        # logging.StreamHandler() # Uncomment for debugging
    ]
)

def main():
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ Error: Please configure BOT_TOKEN in clean_bot/config.py")
        return

    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # Register Secure Handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_handler(CommandHandler("enroll", enroll_command))
    application.add_handler(CommandHandler("check", check_command))

    print(f"✅ Secure Bot Started. Logs at secure_bot.log")
    application.run_polling()

if __name__ == '__main__':
    main()
