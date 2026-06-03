import asyncio
import os
from curl_cffi.requests import AsyncSession

# Target to check against (the actual target is best, but google is good for general connectivity)
TARGET_URL = "https://baridimob.poste.dz/mobilebank/service/enrollment/nextStep"
# TARGET_URL = "https://www.google.com" 

async def check_proxy(proxy_line):
    proxy_line = proxy_line.strip()
    if not proxy_line or proxy_line.startswith("#"): return None
    
    # Format: user:pass@ip:port or ip:port
    # curl_cffi needs: scheme://user:pass@ip:port
    
    # Heuristic to detect scheme
    if "://" not in proxy_line:
        # Default to http for check
        proxy_url = f"http://{proxy_line}"
    else:
        proxy_url = proxy_line

    print(f"Checking {proxy_url}...", end="", flush=True)
    try:
        async with AsyncSession(timeout=10, impersonate="chrome120", proxy=proxy_url) as session:
            # We just want to see if we can connect. 
            # Note: The target might return 404/403/200, but as long as it's not a connection error, the proxy works.
            resp = await session.get(TARGET_URL)
            print(f" [OK] Status: {resp.status_code}")
            return proxy_line
    except Exception as e:
        print(f" [FAIL] {e}")
        return None

async def main():
    print("Reading proxies.txt...")
    if not os.path.exists("proxies.txt"):
        print("proxies.txt not found!")
        return

    with open("proxies.txt", "r") as f:
        proxies = f.readlines()
    
    print(f"Found {len(proxies)} proxies. checking...")
    
    tasks = []
    # Limit concurrency
    sem = asyncio.Semaphore(50)
    
    async def bound_check(p):
        async with sem:
            return await check_proxy(p)

    results = await asyncio.gather(*[bound_check(p) for p in proxies])
    
    working = [p for p in results if p]
    
    print(f"\nWorking Proxies: {len(working)}")
    
    with open("workingproxys.txt", "w") as f:
        for p in working:
            f.write(p + "\n")
            
    if len(working) == 0:
        print("WARNING: No working proxies found. The attack will likely fail.")

if __name__ == "__main__":
    asyncio.run(main())
