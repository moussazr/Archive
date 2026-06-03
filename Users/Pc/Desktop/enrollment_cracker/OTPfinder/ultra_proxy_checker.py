#!/usr/bin/env python3
"""
Ultra-Optimized Proxy Checker
Designed for AMD EPYC 7763 64-Core / 16GB RAM VPS
Maximum performance with intelligent batching and detailed logging
"""
import asyncio
import re
import json
import time
from curl_cffi.requests import AsyncSession
from collections import defaultdict
import sys

# Import mega sources
from mega_proxy_sources import ALL_PROXY_SOURCES

TARGET = "https://baridimob.poste.dz/"
OUTPUT = "workingproxys.txt"
DETAILS_LOG = "logs/proxy_check_details.json"
TIMEOUT = 6  # Reduced for speed

# VPS Specs: 64 cores, 16GB RAM
# Optimal concurrency: 2000 (allows ~8MB per connection)
FETCH_CONCURRENCY = 50   # For fetching sources
CHECK_CONCURRENCY = 2000  # For checking proxies

class ProxyChecker:
    def __init__(self):
        self.proxies = set()
        self.working_proxies = []
        self.source_results = defaultdict(lambda: {'fetched': 0, 'working': 0, 'failed': 0})
        self.protocol_stats = defaultdict(int)
        self.country_stats = defaultdict(int)
        self.checked_count = 0
        self.start_time = time.time()
        
    async def fetch_source(self, url):
        """Fetch proxies from a single source."""
        try:
            async with AsyncSession(timeout=15, impersonate="chrome120") as session:
                resp = await session.get(url)
                if resp.status_code == 200:
                    text = resp.text
                    
                    # Handle JSON (GeoNode)
                    if 'geonode.com' in url or 'application/json' in resp.headers.get('content-type', ''):
                        try:
                            data = json.loads(text)
                            proxies_found = []
                            for p in data.get('data', []):
                                ip = p.get('ip', '')
                                port = p.get('port', '')
                                if ip and port:
                                    proxy = f"{ip}:{port}"
                                    proxies_found.append(proxy)
                                    self.proxies.add(proxy)
                            
                            self.source_results[url]['fetched'] = len(proxies_found)
                            print(f"  [✓] {url[:60]}... → {len(proxies_found)} proxies")
                            return len(proxies_found)
                        except:
                            pass
                    
                    # Extract IP:PORT patterns
                    found = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b', text)
                    unique_found = set(found)
                    self.proxies.update(unique_found)
                    
                    self.source_results[url]['fetched'] = len(unique_found)
                    print(f"  [✓] {url[:60]}... → {len(unique_found)} proxies")
                    return len(unique_found)
        except Exception as e:
            print(f"  [!] {url[:60]}... → FAILED ({str(e)[:30]})")
        
        return 0
    
    async def fetch_all_sources(self):
        """Fetch from all sources with controlled concurrency."""
        print(f"\n[>] Fetching from {len(ALL_PROXY_SOURCES)} sources...")
        print(f"[i] Using {FETCH_CONCURRENCY} concurrent connections\n")
        
        sem = asyncio.Semaphore(FETCH_CONCURRENCY)
        
        async def bounded_fetch(url):
            async with sem:
                return await self.fetch_source(url)
        
        tasks = [bounded_fetch(url) for url in ALL_PROXY_SOURCES]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        total_fetched = sum(r for r in results if isinstance(r, int))
        print(f"\n[+] Fetched {len(self.proxies)} unique proxies from {total_fetched} total")
        
        return list(self.proxies)
    
    async def check_proxy(self, proxy, protocol="http"):
        """Check if proxy can reach target."""
        proxy_url = f"{protocol}://{proxy}"
        
        try:
            async with AsyncSession(timeout=TIMEOUT, impersonate="chrome120", proxy=proxy_url) as session:
                resp = await session.get(TARGET)
                
                if resp.status_code == 200:
                    # SUCCESS!
                    self.working_proxies.append({
                        'proxy': proxy,
                        'protocol': protocol,
                        'response_time': time.time() - self.start_time,
                        'status': 200
                    })
                    
                    self.protocol_stats[protocol] += 1
                    
                    # Extract source
                    source = None
                    for url, stats in self.source_results.items():
                        if stats['fetched'] > 0:
                            source = url
                            break
                    
                    if source:
                        self.source_results[source]['working'] += 1
                    
                    print(f"  [✓✓✓] WORKING: {protocol}://{proxy} (200 OK)")
                    return (proxy, protocol, True, 200)
                
                elif resp.status_code == 403:
                    print(f"  [403] BLOCKED: {protocol}://{proxy}")
                    return (proxy, protocol, False, 403)
                
                else:
                    return (proxy, protocol, False, resp.status_code)
                    
        except asyncio.TimeoutError:
            return (proxy, protocol, False, 'timeout')
        except Exception as e:
            return (proxy, protocol, False, str(e)[:20])
    
    async def check_all_proxies(self, proxies):
        """Check all proxies with all protocols using maximum concurrency."""
        print(f"\n[>] Testing {len(proxies)} proxies against {TARGET}")
        print(f"[i] Using {CHECK_CONCURRENCY} concurrent connections")
        print(f"[i] VPS: AMD EPYC 7763 64-Core, 16GB RAM")
        print(f"[i] Testing HTTP, SOCKS4, and SOCKS5...\n")
        
        # Create all tasks
        tasks = []
        for proxy in proxies:
            tasks.append(self.check_proxy(proxy, "http"))
            tasks.append(self.check_proxy(proxy, "socks4"))
            tasks.append(self.check_proxy(proxy, "socks5"))
        
        total_tasks = len(tasks)
        
        # Process in batches
        batch_size = CHECK_CONCURRENCY
        for i in range(0, total_tasks, batch_size):
            batch = tasks[i:i+batch_size]
            results = await asyncio.gather(*batch, return_exceptions=True)
            
            self.checked_count += len(batch)
            
            # Progress update
            percent = (self.checked_count / total_tasks) * 100
            elapsed = time.time() - self.start_time
            speed = self.checked_count / elapsed if elapsed > 0 else 0
            
            sys.stdout.write(f"\r  [.] Progress: {self.checked_count}/{total_tasks} ({percent:.1f}%) | "
                           f"Working: {len(self.working_proxies)} | "
                           f"Speed: {speed:.0f} checks/s")
            sys.stdout.flush()
        
        print()  # New line after progress
        
        return self.working_proxies
    
    def save_results(self):
        """Save working proxies and detailed stats."""
        # Save working proxies
        if self.working_proxies:
            with open(OUTPUT, 'w') as f:
                f.write(f"# Working Proxies for Baridimob - {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total: {len(self.working_proxies)}\n")
                f.write(f"# Checked: {self.checked_count} | Success Rate: {(len(self.working_proxies)/self.checked_count*100):.2f}%\n\n")
                
                for p in self.working_proxies:
                    f.write(f"{p['protocol']}://{p['proxy']}\n")
            
            print(f"\n[✓] Saved {len(self.working_proxies)} working proxies to {OUTPUT}")
        
        # Save detailed stats
        stats = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_sources': len(ALL_PROXY_SOURCES),
            'total_proxies_fetched': len(self.proxies),
            'total_checks': self.checked_count,
            'working_proxies': len(self.working_proxies),
            'success_rate': (len(self.working_proxies)/self.checked_count*100) if self.checked_count > 0 else 0,
            'elapsed_time': time.time() - self.start_time,
            'protocol_stats': dict(self.protocol_stats),
            'source_results': {k: dict(v) for k, v in self.source_results.items() if v['working'] > 0},
            'working_proxy_details': self.working_proxies
        }
        
        with open(DETAILS_LOG, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"[✓] Saved detailed stats to {DETAILS_LOG}")
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"  SUMMARY")
        print(f"{'='*60}")
        print(f"  Sources Checked: {len(ALL_PROXY_SOURCES)}")
        print(f"  Proxies Fetched: {len(self.proxies):,}")
        print(f"  Total Checks: {self.checked_count:,}")
        print(f"  Working Proxies: {len(self.working_proxies)}")
        print(f"  Success Rate: {(len(self.working_proxies)/self.checked_count*100):.2f}%")
        print(f"  Time Elapsed: {time.time() - self.start_time:.1f}s")
        print(f"  Check Speed: {self.checked_count/(time.time() - self.start_time):.0f} checks/s")
        
        if self.protocol_stats:
            print(f"\n  Protocol Breakdown:")
            for proto, count in self.protocol_stats.items():
                print(f"    - {proto.upper()}: {count}")
        
        print(f"{'='*60}\n")

async def main():
    print("\n" + "="*60)
    print("  ULTRA-OPTIMIZED PROXY CHECKER")
    print("  Target: baridimob.poste.dz")
    print("  VPS: AMD EPYC 7763 64-Core / 16GB RAM")
    print("="*60)
    
    checker = ProxyChecker()
    
    # Fetch proxies
    proxies = await checker.fetch_all_sources()
    
    if not proxies:
        print("[!] No proxies found!")
        return
    
    # Check proxies
    working = await checker.check_all_proxies(proxies)
    
    # Save results
    checker.save_results()
    
    if working:
        print(f"\n[✓✓✓] SUCCESS! Found {len(working)} working proxies!")
        print(f"[i] You can now run otp_cracker.py")
    else:
        print(f"\n[!] No working proxies found after testing {checker.checked_count:,} connections")
        print(f"[i] This suggests the target may be blocking ALL proxy traffic")
        print(f"[i] Or the target is temporarily down")

if __name__ == "__main__":
    asyncio.run(main())
