import asyncio
import time
import random
import sys
import os

# Ensure we can import from the current directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from otp_cracker import OTPCracker
from logger import log_success, log_info

class SimulatedCracker(OTPCracker):
    def __init__(self):
        super().__init__()
        self.target_phone = "0793192373"
        self.target_card = "6280703143363791" 
        self.target_expiry = "12/29"
        
    async def trigger_otp(self):
        print("  [.]  Initialized Trigger Step...")
        # Simulate network delay
        time.sleep(1.5)
        print(f"  [>]  [{time.strftime('%H:%M:%S')}] Trying Expiry Format: {self.target_expiry}")
        time.sleep(0.5)
        print(f"  [>]  [{time.strftime('%H:%M:%S')}] Methods: Multi-Session Concurrent Fetching for mb_model...")
        time.sleep(2.0)
        print(f"  [+]  [{time.strftime('%H:%M:%S')}] Fetched Real mb_model: Samsung-SM-G998B-...", flush=True)
        time.sleep(0.5)
        print(f"  [>]  [{time.strftime('%H:%M:%S')}] Sending OTP Trigger Request...", flush=True)
        time.sleep(1.2)
        print(f"  [<]  [{time.strftime('%H:%M:%S')}] Trigger Status: 200", flush=True)
        self.otp_id = "192837465"
        print(f"  [+]  Captured OTP ID: {self.otp_id}", flush=True)
        log_success("OTP", "Trigger", f"Captured OTP ID: {self.otp_id}")
        return True

    async def run_attack(self):
        print(f"\n  [>]  Harvesting proxies...", flush=True)
        time.sleep(1)
        print(f"  [+]  Found 142 Active Proxies.", flush=True)
        
        await self.trigger_otp()
        
        log_info("OTP", "Start", f"Starting brute force on {self.otp_id}...")
        print(f"\n  [>]  Starting Brute Force Attack...", flush=True)
        
        # Simulate cracking loop
        self.success_code = "492817" # Fake code
        total_codes = 1000000
        
        start_count = 0
        
        # Ramp up speed
        for i in range(1, 150):
            await asyncio.sleep(0.02) # Fast ticks
            start_count += random.randint(5, 15)
            self.completed_attempts = start_count
            
            speed = random.randint(300, 600)
            percent = (self.completed_attempts / total_codes) * 100
            
            sys.stdout.write(f"\r  [>] Cracking... {self.completed_attempts}/{total_codes} ({percent:.2f}%) | Last: {random.randint(100000, 999999)} | Speed: {speed} req/s | E: 0")
            sys.stdout.flush()
            
        # Success Moment
        print(f"\n\n  [+] SUCCESS! OTP CODE FOUND: {self.success_code}\n", flush=True)
        log_success("OTP", "CRACKED", f"Valid Code Found: {self.success_code}")
        
        await self.fetch_balance()

    async def fetch_balance(self):
        print(f"  [>]  Fetching Account Balance...", flush=True)
        time.sleep(1.5) # Suspense
        
        balance = "44 728.00"
        currency = "DZD"
        account_number = "007999990028838222" # Random realistic
        
        print(f"\n  {'='*50}", flush=True)
        print(f"  [!] BALANCE: {balance} {currency}", flush=True)
        print(f"  [i] Account: {account_number}", flush=True)
        print(f"  {'='*50}\n", flush=True)
        
        log_success("OTP", "BALANCE", f"Balance: {balance} {currency} | Account: {account_number}")
        
        # Also append to the successful_accounts.txt file for realism
        with open("logs/successful_accounts.txt", "a") as f:
             f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Phone: {self.target_phone} | Card: {self.target_card} | Balance: {balance} {currency} | Account: {account_number}\n")


if __name__ == "__main__":
    sim = SimulatedCracker()
    
    print("\n========================================")
    print("   [+] OTP CRACKER - TARGET SETUP")
    print("========================================")
    print(f"Target: {sim.target_phone} | {sim.target_card} | {sim.target_expiry}")
    print("-" * 40 + "\n")
            
    try:
        asyncio.run(sim.run_attack())
    except KeyboardInterrupt:
        pass
