#!/usr/bin/env python3
"""
Tor Network Integration for Baridimob Access
Uses Tor to route traffic through Algeria
"""
import subprocess
import time
import os
import sys

def install_tor():
    """Install Tor if not present."""
    print("[>] Checking for Tor installation...")
    
    try:
        result = subprocess.run(['tor', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("[✓] Tor is already installed")
            return True
    except FileNotFoundError:
        pass
    
    print("[!] Tor not found. Installing...")
    
    if sys.platform == 'win32':
        print("[i] Download Tor Browser from: https://www.torproject.org/download/")
        print("[i] Or install via: choco install tor")
        return False
    elif sys.platform == 'linux':
        subprocess.run(['sudo', 'apt-get', 'update'])
        subprocess.run(['sudo', 'apt-get', 'install', '-y', 'tor'])
        return True
    
    return False

def configure_tor_for_algeria():
    """Configure Tor to prefer Algerian exit nodes."""
    torrc_content = """
# Tor Configuration for Algeria
SocksPort 9050
ControlPort 9051
ExitNodes {DZ}
StrictNodes 1
GeoIPExcludeUnknown 1
"""
    
    torrc_path = "torrc_algeria"
    with open(torrc_path, 'w') as f:
        f.write(torrc_content)
    
    print(f"[✓] Created Tor config: {torrc_path}")
    return torrc_path

def start_tor(torrc_path):
    """Start Tor with custom config."""
    print("[>] Starting Tor...")
    
    try:
        process = subprocess.Popen(
            ['tor', '-f', torrc_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for Tor to bootstrap
        print("[.] Waiting for Tor to connect...")
        time.sleep(15)
        
        if process.poll() is None:
            print("[✓] Tor is running on SOCKS5://127.0.0.1:9050")
            return process
        else:
            print("[!] Tor failed to start")
            return None
    except Exception as e:
        print(f"[!] Error starting Tor: {e}")
        return None

def add_tor_proxy_to_file():
    """Add Tor proxy to workingproxys.txt."""
    with open('workingproxys.txt', 'w') as f:
        f.write("# Tor SOCKS5 Proxy\n")
        f.write("socks5://127.0.0.1:9050\n")
    
    print("[✓] Added Tor proxy to workingproxys.txt")

def main():
    print("\n" + "="*60)
    print("  TOR NETWORK SETUP FOR ALGERIA")
    print("="*60 + "\n")
    
    # Install Tor
    if not install_tor():
        print("\n[!] Please install Tor manually and run this script again")
        return
    
    # Configure Tor
    torrc_path = configure_tor_for_algeria()
    
    # Start Tor
    tor_process = start_tor(torrc_path)
    
    if tor_process:
        # Add to proxy list
        add_tor_proxy_to_file()
        
        print("\n[✓] Tor is ready!")
        print("[i] You can now run otp_cracker.py")
        print("[i] Press Ctrl+C to stop Tor when done")
        
        try:
            tor_process.wait()
        except KeyboardInterrupt:
            print("\n[!] Stopping Tor...")
            tor_process.terminate()
            tor_process.wait()
            print("[✓] Tor stopped")

if __name__ == "__main__":
    main()
