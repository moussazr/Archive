import hashlib
import base64
import random
import time
from functools import wraps
from telegram import Update
from telegram.ext import ContextTypes
from config import ADMIN_ID

def admin_only(func):
    """Decorator to restrict access to ADMIN_ID only."""
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user = update.effective_user
        if user.id != ADMIN_ID:
            # Security: Log attempting user
            print(f"[SECURITY ALERT] Unauthorized access attempt by ID: {user.id} ({user.first_name})")
            # Silently ignore the command to avoid detection/spam
            return
        
        return await func(update, context, *args, **kwargs)
    return wrapper

def generate_mb_model(fields=None):
    if fields is None:
        fields = ['ext_phone', 'ext_cardNumber', 'ext_cardExpiryDate']
    random_bytes = bytes([random.randint(0, 255) for _ in range(24)])
    token = base64.b64encode(random_bytes).decode('ascii')
    timestamp = int(time.time() * 1000)
    return f"{token}-{timestamp}-{'&'.join(fields)}"

def generate_stamp():
    seed = f"{time.time()}{random.random()}{random.randint(0, 999999)}"
    return hashlib.sha512(seed.encode()).hexdigest()

def format_phone_mobile(phone):
    digits = ''.join(c for c in phone if c.isdigit())
    if len(digits) == 10:
        return f"{digits[:4]} {digits[4:]}"
    return digits
