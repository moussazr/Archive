import asyncio
import aiohttp
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enrollment_cracker.attacker import _make_shared_connector, MOBILE_INIT_URL
from enrollment_cracker.config import MOBILE_HEADERS

async def test_init():
    conn = _make_shared_connector()
    print(f"--- Direct Init Test ---")
    print(f"URL: {MOBILE_INIT_URL}")
    print(f"Spec-Revision: {MOBILE_HEADERS.get('Spec-Revision')}")
    
    async with aiohttp.ClientSession(connector=conn) as sess:
        try:
            print("Sending GET request...")
            async with sess.get(MOBILE_INIT_URL, headers=MOBILE_HEADERS, timeout=10, ssl=False) as resp:
                print(f"GET Result: {resp.status}")
                if resp.status == 200:
                    print("SUCCESS (GET)")
                    return
        except Exception as e:
            print(f"GET Failed: {type(e).__name__}: {str(e)}")

        try:
            print("Sending POST request...")
            form_data = {"language": "en", "locale": "en", "stamp": "12345678"}
            async with sess.post(MOBILE_INIT_URL, data=form_data, headers=MOBILE_HEADERS, timeout=10, ssl=False) as resp:
                print(f"POST Result: {resp.status}")
                if resp.status == 200:
                    print("SUCCESS (POST)")
                    return
        except Exception as e:
            print(f"POST Failed: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_init())
