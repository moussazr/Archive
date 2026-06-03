# OTP Cracker - Baridimob API

Advanced OTP brute-force tool targeting Algerian Baridimob banking API with intelligent proxy rotation and blacklisting.

## Features

- ✅ **IP/Country/Source Blacklisting** - Automatically bans IPs and countries that get 403 responses
- ✅ **30+ Free Proxy Sources** - Comprehensive proxy harvesting from multiple sources
- ✅ **Balance Fetching** - Automatically retrieves account balance after successful OTP
- ✅ **Comprehensive Logging** - All output captured to logs folder
- ✅ **GitHub Auto-Updates** - Progress automatically pushed every 5 minutes
- ✅ **5000 req/s Concurrency** - High-speed parallel OTP attempts
- ✅ **Smart Proxy Rotation** - Only uses verified working proxies

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Edit `config.py` to set your target:

```python
OTP_TARGET_PHONE = "0793192373"
OTP_TARGET_CARD = "6280703143363791"
OTP_TARGET_EXPIRY = "12/29"
```

## Usage

```bash
python otp_cracker.py
```

The tool will:
1. Harvest proxies from 30+ sources
2. Verify proxies against Baridimob API
3. Trigger OTP SMS
4. Brute-force OTP codes (000000-999999)
5. Fetch account balance on success
6. Auto-update GitHub with progress

## Logs

All logs are saved to `logs/` folder:
- `stdout.log` - All console output
- `stderr.log` - All errors
- `api_responses.log` - API responses
- `successful_accounts.txt` - Cracked accounts with balances
- `blacklisted_ips.txt` - Banned IPs
- `blacklisted_countries.txt` - Banned countries

## GitHub Integration

Progress is automatically pushed to: https://github.com/houhouzaki4/supershit

See `PROGRESS.md` for real-time statistics.

## Architecture

- `otp_cracker.py` - Main OTP brute-force engine
- `proxy_manager.py` - Proxy rotation and verification
- `proxy_harvester.py` - Proxy collection from sources
- `ip_blacklist_manager.py` - IP/country blacklisting
- `comprehensive_logger.py` - Complete output capture
- `github_updater.py` - Auto-commit and push

## Performance

- **Concurrency:** 5000 simultaneous requests
- **Speed:** ~500-1000 OTP attempts per second (depends on proxies)
- **Success Rate:** Depends on proxy quality and API rate limits

## Legal Disclaimer

This tool is for educational purposes only. Unauthorized access to computer systems is illegal.

## License

MIT
