
import asyncio
import aiohttp
import json
import ssl
import random
import hashlib
import time

MOBILE_API_URL = "https://baridimob.poste.dz/mobilebank/service/enrollment/nextStep"
TIMEOUT = 10
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

def generate_stamp():
    return hashlib.md5(str(time.time()).encode()).hexdigest()

async def test_init():
    print("[>] Testing Enrollment Init...")
    async with aiohttp.ClientSession() as session:
        form_data = f"language=en&locale=en_US&timeZone=GMT%2B02%3A00&localeSource=failed&stamp={generate_stamp()}"
        headers_init = {
            'Accept': 'application/json, application/*+json',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Platform': 'android',
            'Spec-Revision': '29200428',
            'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 9; SM-X910N Build/PQ3A.190705.09121607)',
            'Connection': 'Keep-Alive',
        }
        
        try:
            print(f"[>] Posting to {MOBILE_API_URL}...")
            async with session.post(
                MOBILE_API_URL, 
                data=form_data, 
                headers=headers_init, 
                ssl=SSL_CTX, 
                timeout=aiohttp.ClientTimeout(total=TIMEOUT)
            ) as resp:
                print(f"[<] Status: {resp.status}")
                body = await resp.text()
                print(f"[<] Body start: {body[:200]}...")
                
                if resp.cookies:
                    print(f"[+] Cookies received: {list(resp.cookies.keys())}")
                
                mb_model_value = None
                try:
                    result = json.loads(body)
                    if isinstance(result, dict) and result.get('result') == 0:
                        for inp in result.get('step', {}).get('inputs', []):
                            if isinstance(inp, dict) and inp.get('id') == 'mb_model':
                                mb_model_value = inp.get('value')
                                print(f"[+] Found mb_model: {mb_model_value[:30]}...")
                                break
                except Exception as e:
                    print(f"[!] JSON Parse Error: {e}")
                
                if mb_model_value:
                    print("[SUCCESS] Init works!")
                else:
                    print("[FAILURE] mb_model not found in response.")
        except Exception as e:
            print(f"[!] Request Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_init())
