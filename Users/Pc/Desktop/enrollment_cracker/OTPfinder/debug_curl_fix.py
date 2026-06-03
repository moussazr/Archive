import asyncio
from curl_cffi.requests import AsyncSession
from curl_cffi import CurlOpt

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
}

async def test_request(impersonate=None):
    print(f"\n--- Testing with impersonate={impersonate} and HTTP_CONTENT_DECODING=0 ---")
    try:
        # We pass curl_options to the request method, or possibly to Session?
        # Let's try passing it to the request method first.
        
        async with AsyncSession(impersonate=impersonate, headers=HEADERS, timeout=10) as session:
            payload = { "language": "en", "locale": "en", "stamp": "123456" }
            
            # Disable Content Decoding to ignore the invalid "UTF-8" encoding from server
            extra_options = {CurlOpt.HTTP_CONTENT_DECODING: 0}
            
            # Note: verify usage of extra_curl_options vs curl_options in different versions
            # curl_cffi 0.7+ uses curl_options
            
            try:
                # Try new style
                resp = await session.post(URL, data=payload, curl_options=extra_options)
            except TypeError:
                # Try old style if curl_options kwarg not found (unlikely for 0.14.0)
                print("Fallback: trying strict mode or different arg?")
                raise

            print(f"Status: {resp.status_code}")
            print(f"Content-Encoding header: {resp.headers.get('content-encoding')}")
            print(f"Body Preview: {resp.text[:50]}")
            print("Success!")
            
    except Exception as e:
        print(f"Error: {e}")

async def main():
    await test_request(impersonate="chrome120")

if __name__ == "__main__":
    asyncio.run(main())
