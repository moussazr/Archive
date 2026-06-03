# What's New

## Latest Updates (2026-02-13)

### 🚀 Major Improvements
- **TLS Fingerprint Evasion**: migrated entire network layer to `curl_cffi`. This resolves "403 Forbidden" errors caused by Python's default TLS handshake.
- **Authenticated Proxies**: Added support for premium residential proxies with `user:pass` authentication.
- **Multi-Session Fetching**: The bot now uses **10 concurrent sessions** to fetch the initial `mb_model`, significantly reducing startup time.

### 🛡️ Smart Defense
- **Strict Source Banning**: The harvester now waits for **10 full failed batches** before banning a source, preventing accidental bans of good sources.
- **Country Blacklisting**: (In Progress) Logic to detect if a specific country is totally blocked by Baridimob and blacklist it.

### 🐛 Bug Fixes
- Fixed `ProxyManager` stripping username/password from proxy URLs.
- Fixed specific crashes in `harvest_proxies` on Windows.
- Corrected imports for `curl_cffi` integration.
