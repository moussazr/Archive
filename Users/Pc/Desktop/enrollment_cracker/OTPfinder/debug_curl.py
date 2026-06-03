import asyncio
from curl_cffi.requests import AsyncSession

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
    # Explicitly set identity
    'Accept-Encoding': 'identity', 
}

async def test_request(impersonate=None):
    print(f"\n--- Testing with impersonate={impersonate} ---")
    try:
        # Note: If impersonate is used, headers['Accept-Encoding'] is often overridden by the impersonation profile
        # unless we are careful. But let's see.
        async with AsyncSession(impersonate=impersonate, headers=HEADERS, timeout=10) as session:
            payload = {
                "language": "en", "locale": "en", 
                "stamp": "123456" 
            }
            resp = await session.post(URL, data=payload)
            print(f"Status: {resp.status_code}")
            print(f"Content-Encoding from Server: {resp.headers.get('content-encoding')}")
            print("Success!")
    except Exception as e:
        print(f"Error: {e}")

async def main():
    # Test 1: Chrome 120 (Original Failure)
    # await test_request(impersonate="chrome120")
    
    # Test 2: Chrome 110 (Older, maybe no zstd?)
    await test_request(impersonate="chrome110")

    # Test 3: No Impersonation
    await test_request(impersonate=None)

if __name__ == "__main__":
    asyncio.run(main())
