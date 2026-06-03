import requests
import json
import time

BASE_URL = "baridimob.postes3dz:443"

REAL_HEADERS = {
    "Accept": "application/json, application/*+json",
    "Spec-Revision": "29200428",
    "Platform": "android",
    "Accept-Language": "en-US",
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; SM-X910N Build/PQ3A.190705.09121607)",
    "Connection": "Keep-Alive",
    "Accept-Encoding": "gzip",
    "Content-Type": "application/x-www-form-urlencoded"
}

def step_1_check_capabilities():
    print("\n[1] Check Server Capabilities...")
    url = f"{BASE_URL}/mobilebank/service/serverCapabilities"
    try:
        resp = requests.get(url, headers=REAL_HEADERS)
        print(f"    Status: {resp.status_code}")
        return resp.status_code == 200
    except requests.exceptions.ConnectionError:
        print("[!] Server not running.")
        return False

def step_2_enroll_init(card_num, phone, expiry_date):
    print(f"\n[2] Initiating Enrollment (Check Card: {card_num})...")
    url = f"{BASE_URL}/mobilebank/service/enrollment/nextStep"
    
    # Payload matching api.log (abbreviated/cleaned)
    payload = {
        "language": "en",
        "locale": "en_US",
        "timeZone": "GMT+02:00",
        "param.ext_phone": phone,
        "param.ext_cardNumber": card_num,
        "param.mb_model": "MOCK_MODEL_DATA", # Mocking the encrypted blob
        "param.ext_cardExpiryDate": expiry_date, # Using data from file
        "localeSource": "failed",
        "stamp": "mock_stamp_12345"
    }
    
    resp = requests.post(url, headers=REAL_HEADERS, data=payload)
    if resp.status_code == 200:
        data = resp.json()
        if "otpId" in data.get("data", {}):
            print(f"[+] Card Valid! Enrollment Started.")
            print(f"    OTP ID: {data['data']['otpId']}")
            return data['data']['otpId']
    
    print(f"[-] Enrollment Failed: {resp.text}")
    return None

def step_3_verify_otp(otp_id):
    print("\n[3] Waiting for OTP input...")
    user_otp = input("Enter OTP Code > ").strip()
    
    url = f"{BASE_URL}/mobilebank/service/enrollment/nextStep"
    
    # Payload for Verification Step
    payload = {
        "language": "en",
        "locale": "en_US",
        "timeZone": "GMT+02:00",
        "param.int_otpId": otp_id,
        "param.int_otp": user_otp,
        "param.mb_deviceId": "mock_device_id",
        "param.mb_model": "MOCK_MODEL_DATA",
        "localeSource": "failed",
        "stamp": "mock_stamp_verify"
    }
    
    resp = requests.post(url, headers=REAL_HEADERS, data=payload)
    
    if resp.status_code == 200:
        print("\n[+] VALIDATION SUCCESS!")
        print(f"    Response: {resp.json()}")
        return True
    else:
        print(f"\n[-] Validation Failed: {resp.text}")
        return False

def main():
    print("=== HIGH-FIDELITY SIMULATION CLIENT ===")
    
    if not step_1_check_capabilities():
        return

    try:
        with open("cards_test.txt", "r") as f:
            cards = f.readlines()
    except FileNotFoundError:
        print("[!] cards_test.txt not found.")
        return

    for line in cards:
        line = line.strip()
        if not line: continue
        
        try:
            # Format: card:phone:month:year
            parts = line.split(":")
            if len(parts) != 4:
                print(f"[!] Invalid format in line: {line}")
                continue
                
            card_num = parts[0]
            phone = f"{parts[1][:4]} {parts[1][4:]}" # Adding space for compatibility with server expectations if needed
            expiry = f"{parts[2]}/{parts[3]}"
            
            print(f"\n--- Processing Card: {card_num} ---")
            otp_id = step_2_enroll_init(card_num, phone, expiry)
            
            if otp_id:
                step_3_verify_otp(otp_id)
        except Exception as e:
            print(f"[!] Error processing line {line}: {e}")

if __name__ == "__main__":
    main()
