import asyncio
import re
import time
import sys
import os
import json
from curl_cffi.requests import AsyncSession

# TARGET
TARGET_URL = "https://baridimob.poste.dz/"
TIMEOUT = 10
CONCURRENCY = 50
OUTPUT_FILE = "workingproxys.txt"

# Tracking
SOURCE_STATS_FILE = "source_stats.json"
COUNTRY_STATS_FILE = "country_stats.json"

# Thresholds
SOURCE_FAIL_LIMIT = 10
COUNTRY_FAIL_LIMIT = 10

# SOURCES (Mixed: DZ specific + Global HTTPS)
SOURCES = [
    "https://proxylist.geonode.com/api/proxy-list?limit=500&page=1&sort_by=lastChecked&sort_type=desc&country=DZ&protocols=http%2Chttps",
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=DZ&ssl=all",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/country/DZ.txt",
    "https://raw.githubusercontent.com/zloi-user/hideip.me/main/http.txt", 
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt", 
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/saisuiu/Lionkings-Http-Proxys-Proxies/main/free.txt",
    "https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/UptimerBot/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/caliphdev/Proxy-List/master/http.txt",
]

# User Agent
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

class SmartHarvester:
    def __init__(self):
        self.source_batch_fails = {} # {url: consecutive_failed_batches}
        self.country_stats = {} # {country_code: block_count}
        self.banned_sources = set()
        self.banned_countries = set()
        self.proxy_cache = {} # {proxy: source_url}
        self.load_stats()

    def load_stats(self):
        if os.path.exists(SOURCE_STATS_FILE):
            try:
                with open(SOURCE_STATS_FILE, 'r') as f:
                    self.source_batch_fails = json.load(f)
                    for src, count in self.source_batch_fails.items():
                        if count >= SOURCE_FAIL_LIMIT: self.banned_sources.add(src)
            except: pass

        if os.path.exists(COUNTRY_STATS_FILE):
            try:
                with open(COUNTRY_STATS_FILE, 'r') as f:
                    self.country_stats = json.load(f)
                    for c, count in self.country_stats.items():
                        if count >= COUNTRY_FAIL_LIMIT: self.banned_countries.add(c)
            except: pass

    def save_stats(self):
        with open(SOURCE_STATS_FILE, 'w') as f: json.dump(self.source_batch_fails, f)
        with open(COUNTRY_STATS_FILE, 'w') as f: json.dump(self.country_stats, f)

    def process_batch_results(self, source_results):
        """
        source_results: {source_url: {'total': int, 'working': int}}
        """
        for source, data in source_results.items():
            if data['total'] == 0: continue
            
            if data['working'] == 0:
                # Batch Failed (0 working proxies)
                if source not in self.source_batch_fails: self.source_batch_fails[source] = 0
                self.source_batch_fails[source] += 1
                print(f"  [!] Source Batch Failed: {source} (Consecutive: {self.source_batch_fails[source]})", flush=True)
                
                if self.source_batch_fails[source] >= SOURCE_FAIL_LIMIT:
                    if source not in self.banned_sources:
                        print(f"  [!!] BAN SOURCE: {source} (10 Consecutive Failed Batches)", flush=True)
                        self.banned_sources.add(source)
            else:
                # Batch Success (At least 1 working)
                if source in self.source_batch_fails and self.source_batch_fails[source] > 0:
                    print(f"  [√] Source Recovered: {source} (Found {data['working']} working)", flush=True)
                    self.source_batch_fails[source] = 0
                    
        self.save_stats()

    def record_country_block(self, country):
        if not country or country == "N/A": return
        if country not in self.country_stats: self.country_stats[country] = 0
        self.country_stats[country] += 1
        
        if self.country_stats[country] >= COUNTRY_FAIL_LIMIT:
            if country not in self.banned_countries:
                print(f"  [!!] BAN COUNTRY: {country} (Baridimob rejected too many)", flush=True)
                self.banned_countries.add(country)
        self.save_stats()

    async def get_country(self, session, ip):
        try:
            r = await session.get(f"http://ip-api.com/json/{ip}", timeout=5)
            if r.status_code == 200:
                return r.json().get('countryCode')
        except: pass
        return "N/A"

    async def fetch_proxies(self, session, url):
        """Fetch proxies from a URL."""
        if url in self.banned_sources: return []
        try:
            resp = await session.get(url, timeout=15)
            if resp.status_code == 200:
                found = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b", resp.text)
                for p in found: self.proxy_cache[p] = url
                return found
        except: pass
        return []

    async def check_proxy(self, proxy):
        """Check if proxy works. Returns (proxy, source_url, is_working)."""
        source = self.proxy_cache.get(proxy)
        proxy_url = f"http://{proxy}"
        
        try:
            async with AsyncSession(timeout=TIMEOUT, impersonate="chrome120", proxy=proxy_url) as session:
                resp = await session.get(TARGET_URL)
                
                if resp.status_code == 200:
                    print(f"  [+] Working: {proxy}", flush=True)
                    return (proxy, source, True)
                    
                elif resp.status_code == 403:
                    # Check Country logic on 403
                    ip = proxy.split(':')[0]
                    async with AsyncSession() as direct_sess:
                        country = await self.get_country(direct_sess, ip)
                    
                    if country not in self.banned_countries:
                        self.record_country_block(country)
                        
        except Exception:
            pass
            
        return (proxy, source, False)

async def check_direct():
    """Check if we can connect directly without proxy."""
    print(f"  [?]  Checking Direct Connection to Server...", flush=True)
    try:
        async with AsyncSession(timeout=5, impersonate="chrome120") as session:
            resp = await session.get(TARGET_URL)
            if resp.status_code == 200:
                print(f"  [+]  Direct Connection WORKS! No proxies needed.", flush=True)
                return True
            elif resp.status_code == 403:
                print(f"  [!]  Direct Connection BLOCKED (403). Harvesting proxies...", flush=True)
    except Exception as e:
        print(f"  [!]  Direct Connection FAILED ({str(e)}). Harvesting proxies...", flush=True)
    return False

async def run_harvest():
    harvester = SmartHarvester()
    
    if await check_direct():
        with open(OUTPUT_FILE, "w") as f: f.write("# Direct Connection Available\n")
        return

    print(f"\n  [>]  Searching for Algerian Proxies...", flush=True)
    print(f"  [i]  Banned Sources: {len(harvester.banned_sources)} | Banned Countries: {len(harvester.banned_countries)}")
    
    proxies = set()
    
    try:
        async with AsyncSession(timeout=15, impersonate="chrome120") as session:
            tasks = [harvester.fetch_proxies(session, url) for url in SOURCES]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for res in results:
                if isinstance(res, list): proxies.update(res)
    except Exception as e:
        print(f"Source fetch error: {e}")
            
    print(f"  [>]  Found {len(proxies)} candidates. Checking connectivity...", flush=True)
    
    semaphore = asyncio.Semaphore(CONCURRENCY)
    working_proxies = set()
    
    # Track results for batch processing
    # {source_url: {'total': 0, 'working': 0}}
    source_results = {url: {'total': 0, 'working': 0} for url in SOURCES}

    with open(OUTPUT_FILE, "w") as f:
        f.write("# Working Proxies for Baridimob\n")
    
    async def bounded_check(p):
        async with semaphore:
            proxy, source, is_working = await harvester.check_proxy(p)
            
            # Update Source Stats
            if source:
                if source not in source_results: source_results[source] = {'total': 0, 'working': 0}
                source_results[source]['total'] += 1
                if is_working: source_results[source]['working'] += 1

            if is_working:
                print(f"  [√]  Saving {proxy}...", flush=True)
                with open(OUTPUT_FILE, "a") as f: f.write(proxy + "\n")
                working_proxies.add(proxy)
    
    await asyncio.gather(*[bounded_check(p) for p in proxies])

    # Smart Logic: Process Batches
    harvester.process_batch_results(source_results)

    if working_proxies:
        print(f"  [√]  Saved {len(working_proxies)} working proxies to {OUTPUT_FILE}.\n", flush=True)
    else:
        print(f"  [!]  No new proxies found.", flush=True)

def harvest_proxies():
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(run_harvest())

if __name__ == "__main__":
    harvest_proxies()
