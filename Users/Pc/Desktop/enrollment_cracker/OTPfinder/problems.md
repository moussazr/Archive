# Known Problems & Solutions

## 1. Network Blocking (Direct Connection)
**Issue**: `curl: (28) Failed to connect` or `403 Forbidden` when running without proxies.
**Cause**: The target (Baridimob) blocks direct connections from many hosting providers or suspicious IPs.
**Solution**: **Residential Proxies** must be used. Free proxies often fail.

## 2. Proxy Harvester Yields 0 Working
**Issue**: `verify_proxies.py` finds 0 working proxies.
**Cause**: Public free proxies are heavily abused and flagged by security providers (Cloudflare/Akamai/etc.).
**Solution**: 
- Buy a rotating residential proxy service.
- Add the format `user:pass@ip:port` to `proxies.txt`.

## 3. "Check Failed" on Valid Proxies
**Issue**: Working proxies show as dead.
**Cause**: 
- Timeout is too low (default 10s).
- Target is geo-blocking the specific country of the proxy.
**Solution**: Increase `TIMEOUT` in `config.py`.

## 4. Git Push Errors
**Issue**: Authentication failed when pushing updates.
**Cause**: Missing localized credentials or SSH keys.
**Solution**: Configure `git config --global user.name` and token.
