import os
import argparse

# --- Security Configuration ---
# 1. TOKEN: Your Telegram Bot Token
# 2. ADMIN_ID: Your personal Telegram ID (integer). 
#    The bot will BLOCK everyone else.

# Load from Environment or Defaults (Secure method)
# Load Credentials
BOT_TOKEN = "8526355054:AAE7JmzA9o8-x0cSrfAY7HSv2J-1GuRBO5o"
ADMIN_ID = 7718954347

# Database file for logging (SQLite is robust and simple)
DB_NAME = "bot_logs.db"
