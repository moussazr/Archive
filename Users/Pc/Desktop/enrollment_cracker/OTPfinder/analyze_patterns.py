import json

def egcd(a, b):
    if a == 0:
        return (b, 0, 1)
    else:
        g, y, x = egcd(b % a, a)
        return (g, x - (b // a) * y, y)

def modInverse(a, m):
    g, x, y = egcd(a, m)
    if g != 1:
        return None
    else:
        return x % m

def analyze():
    try:
        with open("c:/Users/Pc/Desktop/enrollment_cracker/OTPfinder/logs/otp_samples.json", "r") as f:
            samples = json.load(f)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    valid_samples = [s for s in samples if s["code"]]
    if len(valid_samples) < 2:
        print("Need at least 2 samples.")
        return

    print(f"Analysing {len(valid_samples)} valid samples for linear model: code = (otp_id * K + B) % 1,000,000\n")

    M = 1000000
    
    # Try all pairs to find K
    for i in range(len(valid_samples)):
        for j in range(i + 1, len(valid_samples)):
            s1 = valid_samples[i]
            s2 = valid_samples[j]
            
            id1, code1 = int(s1["otp_id"]), int(s1["code"])
            id2, code2 = int(s2["otp_id"]), int(s2["code"])
            
            delta_id = (id2 - id1) % M
            delta_code = (code2 - code1) % M
            
            # Solve delta_id * K = delta_code (mod M)
            g, x, y = egcd(delta_id, M)
            if delta_code % g == 0:
                # One solution for K mod (M/g) is x * (delta_code / g)
                K_base = (x * (delta_code // g)) % (M // g)
                
                # Check all g solutions for K mod M
                for k_idx in range(g):
                    K = (K_base + k_idx * (M // g)) % M
                    B = (code1 - (id1 * K)) % M
                    
                    # Verify this K, B on all other samples
                    matches = 0
                    for s in valid_samples:
                        v_id = int(s["otp_id"])
                        v_code = int(s["code"])
                        if (v_id * K + B) % M == v_code:
                            matches += 1
                    
                    if matches >= 3:
                        print(f"[SUCCESS] Found model! K={K}, B={B} | Matches: {matches}/{len(valid_samples)}")
                        # Predict a potential next code based on a hypothetical next ID
                        next_id = id2 + 1000 # Example
                        pred_code = (next_id * K + B) % M
                        print(f"Prediction for next ID ({next_id}): {pred_code:06d}")
                        return

    print("No simple linear model found.")

analyze()
