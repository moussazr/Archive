import httpx
import asyncio

URL = "https://baridimob.poste.dz/mobilebank/service/enrollment/nextStep"
HEADERS = {
    'Accept': 'application/json, application/*+json',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Spec-Revision': '29200428',
    'Platform': 'android',
    'Accept-Language': 'fr-FR,en-US;q=0.9',
    'Host': 'baridimob.poste.dz',
    'Connection': 'Keep-Alive',
    'X-Requested-With': 'dz.poste.baridimob',
    'User-Agent': "Dalvik/2.1.0 (Linux; U; Android 13; SM-S918B Build/TP1A.220624.014)",
}

async def main():
    print("--- Testing with httpx ---")
    try:
        # verify=False because curl_cffi was using impersonate which handles certs differently
        async with httpx.AsyncClient(headers=HEADERS, verify=False) as client:
            payload = { "language": "en", "locale": "en", "stamp": "123456" }
            
            resp = await client.post(URL, data=payload)
            print(f"Status: {resp.status_code}")
            print("Response Headers:")
            for k, v in resp.headers.items():
                print(f"  {k}: {v}")
            
            print(f"\nResponse Body Preview: {resp.text[:100]}")
            print("Success!")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
