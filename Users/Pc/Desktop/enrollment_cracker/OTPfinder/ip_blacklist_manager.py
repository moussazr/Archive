# ip_blacklist_manager.py
"""
IP and Country Blacklist Manager
Tracks and bans IPs/countries that consistently get 403 from Baridimob API
"""
import os
import json
import time
from typing import Set, Dict
from collections import defaultdict
from config import (
    BLACKLISTED_IPS_FILE,
    BLACKLISTED_COUNTRIES_FILE,
    IP_BAN_THRESHOLD,
    COUNTRY_BAN_THRESHOLD
)

class IPBlacklistManager:
    def __init__(self):
        self.blacklisted_ips: Set[str] = set()
        self.blacklisted_countries: Set[str] = set()
        self.ip_fail_counts: Dict[str, int] = defaultdict(int)
        self.country_fail_counts: Dict[str, int] = defaultdict(int)
        self.ip_to_country: Dict[str, str] = {}
        
        self._load_blacklists()
    
    def _load_blacklists(self):
        """Load existing blacklists from files."""
        if os.path.exists(BLACKLISTED_IPS_FILE):
            try:
                with open(BLACKLISTED_IPS_FILE, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            self.blacklisted_ips.add(line)
            except:
                pass
        
        if os.path.exists(BLACKLISTED_COUNTRIES_FILE):
            try:
                with open(BLACKLISTED_COUNTRIES_FILE, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            self.blacklisted_countries.add(line)
            except:
                pass
    
    def _save_blacklists(self):
        """Save blacklists to files."""
        os.makedirs(os.path.dirname(BLACKLISTED_IPS_FILE), exist_ok=True)
        
        with open(BLACKLISTED_IPS_FILE, 'w') as f:
            f.write(f"# Blacklisted IPs (Updated: {time.strftime('%Y-%m-%d %H:%M:%S')})\n")
            f.write(f"# Total: {len(self.blacklisted_ips)}\n")
            for ip in sorted(self.blacklisted_ips):
                country = self.ip_to_country.get(ip, 'N/A')
                f.write(f"{ip} # {country}\n")
        
        with open(BLACKLISTED_COUNTRIES_FILE, 'w') as f:
            f.write(f"# Blacklisted Countries (Updated: {time.strftime('%Y-%m-%d %H:%M:%S')})\n")
            f.write(f"# Total: {len(self.blacklisted_countries)}\n")
            for country in sorted(self.blacklisted_countries):
                count = self.country_fail_counts.get(country, 0)
                f.write(f"{country} # Fails: {count}\n")
    
    def record_ip_failure(self, ip: str, country: str = None) -> bool:
        """
        Record a 403 failure for an IP.
        Returns True if IP should be banned.
        """
        if country:
            self.ip_to_country[ip] = country
        
        self.ip_fail_counts[ip] += 1
        
        if self.ip_fail_counts[ip] >= IP_BAN_THRESHOLD:
            if ip not in self.blacklisted_ips:
                self.blacklisted_ips.add(ip)
                print(f"  [!] BANNED IP: {ip} ({country or 'N/A'}) - {self.ip_fail_counts[ip]} consecutive 403s")
                self._save_blacklists()
                return True
        
        return False
    
    def record_country_failure(self, country: str) -> bool:
        """
        Record a 403 failure for a country.
        Returns True if country should be banned.
        """
        if not country or country == 'N/A':
            return False
        
        self.country_fail_counts[country] += 1
        
        if self.country_fail_counts[country] >= COUNTRY_BAN_THRESHOLD:
            if country not in self.blacklisted_countries:
                self.blacklisted_countries.add(country)
                print(f"  [!!] BANNED COUNTRY: {country} - {self.country_fail_counts[country]} IPs blocked by Baridimob")
                self._save_blacklists()
                return True
        
        return False
    
    def is_ip_blacklisted(self, ip: str) -> bool:
        """Check if an IP is blacklisted."""
        return ip in self.blacklisted_ips
    
    def is_country_blacklisted(self, country: str) -> bool:
        """Check if a country is blacklisted."""
        return country in self.blacklisted_countries
    
    def should_skip_proxy(self, ip: str, country: str = None) -> bool:
        """Check if a proxy should be skipped based on IP or country."""
        if self.is_ip_blacklisted(ip):
            return True
        
        if country and self.is_country_blacklisted(country):
            return True
        
        # Check cached country for this IP
        cached_country = self.ip_to_country.get(ip)
        if cached_country and self.is_country_blacklisted(cached_country):
            return True
        
        return False
    
    def get_stats(self) -> Dict:
        """Get current blacklist statistics."""
        return {
            'blacklisted_ips': len(self.blacklisted_ips),
            'blacklisted_countries': len(self.blacklisted_countries),
            'countries': list(self.blacklisted_countries)
        }
