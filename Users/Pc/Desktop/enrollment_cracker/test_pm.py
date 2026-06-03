import asyncio
from enrollment_cracker.proxy_manager import ProxyManager
from enrollment_cracker.utils import C

async def test_proxy_manager():
    pm = ProxyManager()
    print(f"--- ProxyManager Fetch Test ---")
    # Force single source for speed
    from enrollment_cracker import config
    config.HTTP_PROXY_SOURCES = ["https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all"]
    config.SOCKS4_PROXY_SOURCES = []
    config.SOCKS5_PROXY_SOURCES = []
    
    total = await pm.fetch_all_proxies(include_saved=False)
    print(f"Fetched: {total}")
    
    if total > 0:
        print(f"\n--- Proxy Check Test (Sample 5) ---")
        ready = asyncio.Event()
        # Run check in background
        check_task = asyncio.create_task(pm.check_proxies(sample_size=5, threshold=1, threshold_event=ready))
        
        try:
            await asyncio.wait_for(ready.wait(), timeout=30)
            print(f"Working proxy found!")
        except asyncio.TimeoutError:
            print(f"Timeout waiting for working proxy.")
        
        await check_task

if __name__ == "__main__":
    asyncio.run(test_proxy_manager())
