#!/usr/bin/env python3
"""
Emergency Proxy Finder
Aggressively searches for ANY working proxy that can reach baridimob.poste.dz
Uses multiple strategies including scraping, APIs, and public lists
"""
import asyncio
import re
import json
from curl_cffi.requests import AsyncSession
import time

TARGET = "https://baridimob.poste.dz/"
OUTPUT = "workingproxys.txt"
TIMEOUT = 8

# Massive list of proxy sources
PROXY_SOURCES = [
    # Free proxy APIs
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks4&timeout=10000&country=all",
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=10000&country=all",
    
    # Algeria-specific
    "https://proxylist.geonode.com/api/proxy-list?limit=500&page=1&sort_by=lastChecked&sort_type=desc&country=DZ&protocols=http%2Chttps",
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=DZ&ssl=all",
    
    # GitHub raw lists (most reliable)
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/zloi-user/hideip.me/main/http.txt",
    "https://raw.githubusercontent.com/zloi-user/hideip.me/main/socks4.txt",
    "https://raw.githubusercontent.com/zloi-user/hideip.me/main/socks5.txt",
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/socks4.txt",
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/socks5.txt",
    "https://raw.githubusercontent.com/saisuiu/Lionkings-Http-Proxys-Proxies/main/free.txt",
    "https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies/socks4.txt",
    "https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/UptimerBot/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/UptimerBot/proxy-list/main/proxies/socks4.txt",
    "https://raw.githubusercontent.com/UptimerBot/proxy-list/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/caliphdev/Proxy-List/master/http.txt",
    "https://raw.githubusercontent.com/caliphdev/Proxy-List/master/socks4.txt",
    "https://raw.githubusercontent.com/caliphdev/Proxy-List/master/socks5.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-https.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks4.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks5.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/https.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks4.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS4_RAW.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS5_RAW.txt",
    "https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/proxies.txt",
    "https://raw.githubusercontent.com/UserR3X/proxy-list/main/online/http.txt",
    "https://raw.githubusercontent.com/UserR3X/proxy-list/main/online/https.txt",
    "https://raw.githubusercontent.com/UserR3X/proxy-list/main/online/socks4.txt",
    "https://raw.githubusercontent.com/UserR3X/proxy-list/main/online/socks5.txt",
    "https://raw.githubusercontent.com/proxy4parsing/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
    "https://raw.githubusercontent.com/B4RC0DE-TM/proxy-list/main/HTTP.txt",
    "https://raw.githubusercontent.com/saschazesiger/Free-Proxies/master/proxies/http.txt",
    "https://raw.githubusercontent.com/saschazesiger/Free-Proxies/master/proxies/socks4.txt",
    "https://raw.githubusercontent.com/saschazesiger/Free-Proxies/master/proxies/socks5.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/http.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/socks4.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/socks5.txt",
    "https://raw.githubusercontent.com/zevtyardt/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/zevtyardt/proxy-list/main/socks4.txt",
    "https://raw.githubusercontent.com/zevtyardt/proxy-list/main/socks5.txt",
    "https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/http/http.txt",
    "https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/socks4/socks4.txt",
    "https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/socks5/socks5.txt",
]

async def fetch_proxies():
    """Fetch all proxies from all sources."""
    proxies = set()
    
    print(f"[>] Fetching from {len(PROXY_SOURCES)} sources...")
    
    async def fetch_source(url):
        try:
            async with AsyncSession(timeout=15, impersonate="chrome120") as session:
                resp = await session.get(url)
                if resp.status_code == 200:
                    text = resp.text
                    
                    # Handle JSON (GeoNode)
                    if 'geonode.com' in url:
                        try:
                            data = json.loads(text)
                            for p in data.get('data', []):
                                ip = p.get('ip', '')
                                port = p.get('port', '')
                                if ip and port:
                                    proxies.add(f"{ip}:{port}")
                            return len(data.get('data', []))
                        except:
                            pass
                    
                    # Extract IP:PORT patterns
                    found = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b', text)
                    proxies.update(found)
                    return len(found)
        except:
            pass
        return 0
    
    tasks = [fetch_source(url) for url in PROXY_SOURCES]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    total_fetched = sum(r for r in results if isinstance(r, int))
    print(f"[+] Fetched {len(proxies)} unique proxies from {total_fetched} total")
    
    return list(proxies)

async def check_proxy(proxy, protocol="http"):
    """Check if proxy can reach target."""
    proxy_url = f"{protocol}://{proxy}"
    
    try:
        async with AsyncSession(timeout=TIMEOUT, impersonate="chrome120", proxy=proxy_url) as session:
            resp = await session.get(TARGET)
            if resp.status_code == 200:
                print(f"  [✓] WORKING: {protocol}://{proxy}")
                return (proxy, protocol, True)
    except:
        pass
    
    return (proxy, protocol, False)

async def check_all_proxies(proxies):
    """Check all proxies with all protocols."""
    working = []
    
    print(f"\n[>] Testing {len(proxies)} proxies against {TARGET}...")
    print(f"[i] This may take a while. Testing HTTP, SOCKS4, and SOCKS5...\n")
    
    # Test each proxy with all protocols
    tasks = []
    for proxy in proxies:
        tasks.append(check_proxy(proxy, "http"))
        tasks.append(check_proxy(proxy, "socks4"))
        tasks.append(check_proxy(proxy, "socks5"))
    
    # Run in batches of 100
    batch_size = 100
    for i in range(0, len(tasks), batch_size):
        batch = tasks[i:i+batch_size]
        results = await asyncio.gather(*batch, return_exceptions=True)
        
        for result in results:
            if isinstance(result, tuple) and result[2]:  # is_working
                proxy, protocol, _ = result
                working.append(f"{protocol}://{proxy}")
        
        print(f"  [.] Progress: {min(i+batch_size, len(tasks))}/{len(tasks)} tests | Found: {len(working)} working")
    
    return working

async def main():
    print("\n" + "="*60)
    print("  EMERGENCY PROXY FINDER")
    print("  Target: baridimob.poste.dz")
    print("="*60 + "\n")
    
    # Fetch proxies
    proxies = await fetch_proxies()
    
    if not proxies:
        print("[!] No proxies found!")
        return
    
    # Check proxies
    working = await check_all_proxies(proxies)
    
    # Save working proxies
    if working:
        with open(OUTPUT, 'w') as f:
            f.write(f"# Working Proxies for Baridimob - {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Total: {len(working)}\n")
            for proxy in working:
                f.write(f"{proxy}\n")
        
        print(f"\n[✓] SUCCESS! Found {len(working)} working proxies")
        print(f"[✓] Saved to {OUTPUT}")
    else:
        print(f"\n[!] No working proxies found after testing {len(proxies)} candidates")
        print(f"[!] The target may be blocking all proxy traffic")

if __name__ == "__main__":
    asyncio.run(main())
