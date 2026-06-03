# enrollment_cracker/utils.py
"""
Utility functions for formatting phone numbers, card numbers,
and generating mobile API parameters.
"""
import hashlib
import time
import random
import base64


def format_phone(phone: str) -> str:
    """
    Format a phone number for the enrollment form.
    Strips any non-digit characters and ensures it's a clean 10-digit string.
    """
    digits = ''.join(c for c in phone if c.isdigit())
    return digits


def format_phone_mobile(phone: str) -> str:
    """
    Format a phone number for the mobile API.
    Mobile API expects format like '0699 070936' (space after 4th digit).
    """
    digits = ''.join(c for c in phone if c.isdigit())
    if len(digits) == 10:
        return f"{digits[:4]} {digits[4:]}"
    return digits


def format_card(card: str) -> str:
    """
    Format a card number for the enrollment form.
    Strips any non-digit characters (spaces, dashes) and returns clean digits.
    """
    digits = ''.join(c for c in card if c.isdigit())
    return digits


def generate_mb_model(fields: list = None) -> str:
    """
    Generate the mb_model parameter for the mobile API.
    Format: base64(random_bytes)=timestamp-field1&field2&field3
    """
    if fields is None:
        fields = ['ext_phone', 'ext_cardNumber', 'ext_cardExpiryDate']
    
    # Generate random base64 token (32 bytes to match log length approx)
    # random_bytes = bytes([random.randint(0, 255) for _ in range(32)])
    # token = base64.b64encode(random_bytes).decode('ascii')
    
    # Generate random base64 token (24 bytes - Original Logic)
    random_bytes = bytes([random.randint(0, 255) for _ in range(24)])
    token = base64.b64encode(random_bytes).decode('ascii')
    
    # TEST: Hardcoded token removed. Using random.
    
    # Current timestamp in milliseconds (Positive)
    timestamp = int(time.time() * 1000)
    
    # Build model string with standard separators (aiohttp will encode '&' to '%26')
    fields_str = '&'.join(fields)
    
    # Format: token-timestamp-fields
    return f"{token}-{timestamp}-{fields_str}"


# ===== ANSI COLORS =====
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    
    # Colors
    RED     = "\033[38;5;196m"
    GREEN   = "\033[38;5;82m"
    BLUE    = "\033[38;5;39m"
    CYAN    = "\033[38;5;51m"
    YELLOW  = "\033[38;5;220m"
    ORANGE  = "\033[38;5;208m"
    PURPLE  = "\033[38;5;141m"
    PINK    = "\033[38;5;205m"
    WHITE   = "\033[38;5;255m"
    GRAY    = "\033[38;5;245m"
    DARK    = "\033[38;5;240m"
    
    # Backgrounds
    BG_DARK   = "\033[48;5;236m"
    BG_BLUE   = "\033[48;5;24m"
    BG_GREEN  = "\033[48;5;22m"
    BG_RED    = "\033[48;5;52m"


def generate_stamp() -> str:
    """
    Generate a stamp parameter for the mobile API.
    The stamp appears to be a SHA-512 hash of session data.
    We generate a plausible one based on random data + timestamp.
    """
    seed = f"{time.time()}{random.random()}{random.randint(0, 999999)}"
    return hashlib.sha512(seed.encode()).hexdigest()
