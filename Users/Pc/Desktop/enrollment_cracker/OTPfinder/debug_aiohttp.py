import aiohttp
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
    print("--- Testing with aiohttp ---")
    try:
        # Disable SSL verification to match original script's behavior
        connector = aiohttp.TCPConnector(ssl=False)
        async with aiohttp.ClientSession(connector=connector, headers=HEADERS) as session:
            payload = { "language": "en", "locale": "en", "stamp": "123456" }
            
            async with session.post(URL, data=payload) as resp:
                print(f"Status: {resp.status}")
                print("Response Headers:")
                for k, v in resp.headers.items():
                    print(f"  {k}: {v}")
                
                text = await resp.text()
                print(f"\nResponse Body Preview: {text[:100]}")
                print("Success!")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
