import requests

URL = "https://baridimob.poste.dz/mobilebank/service/enrollment/nextStep"
HEADERS = {
    'Accept': 'application/json, application/*+json',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Spec-Revision': '29200428',
    'Platform': 'android',
    'Accept-Language': 'fr-FR,en-US;q=0.9',
    'Host': 'baridimob.poste.dz',
    'Connection': 'Keep-Alive',
    'X-Requested-With': 'dz.poste.baridimob',
    'User-Agent': "Dalvik/2.1.0 (Linux; U; Android 13; SM-S918B Build/TP1A.220624.014)",
}

def main():
    print("--- Testing with standard requests library ---")
    try:
        payload = {
            "language": "en", "locale": "en", 
            "stamp": "123456" 
        }
        # verify=False because curl_cffi was using impersonate which handles certs differently, 
        # and config.py has SSL_CTX.check_hostname = False, so we mimic that.
        resp = requests.post(URL, data=payload, headers=HEADERS, verify=False, timeout=10)
        
        print(f"Status: {resp.status_code}")
        print("Response Headers:")
        for k, v in resp.headers.items():
            print(f"  {k}: {v}")
            
        print(f"\nResponse Body Preview: {resp.text[:100]}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Suppress InsecureRequestWarning
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    main()
