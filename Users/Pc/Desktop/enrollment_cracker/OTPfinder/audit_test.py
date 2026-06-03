import asyncio
import sys
import time
from unittest.mock import MagicMock

# Mock input to avoid blocking
sys.modules['builtins'].input = MagicMock(side_effect=[
    "0793192373",  # Phone
    "6280703143363791", # Card
    "12/29"       # Expiry
])

# Import the cracker
from otp_cracker import OTPCracker

async def main():
    print("Starting Audit Test (curl_cffi edition)...")
    cracker = OTPCracker()
    # Set targets manually as strict fallback
    cracker.target_phone = "0793192373"
    cracker.target_card = "6280703143363791"
    cracker.target_expiry = "12/29"
    
    print(f"Target: {cracker.target_phone} | {cracker.target_card}")
    
    # Create the task
    task = asyncio.create_task(cracker.run_attack())
    
    # Wait 20 seconds to see if it triggers and starts checking
    await asyncio.sleep(20)
    
    print("\nStopping Trace...")
    cracker.stop_event.set()
    try:
        await task
    except asyncio.CancelledError:
        pass
    except Exception as e:
        print(f"Test Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
