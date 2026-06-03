import sys
import os
sys.path.insert(0, 'ccp crack')

from device_auth import get_machine_id, activate_license, load_local_license

# Get machine ID
machine_id = get_machine_id()
print(f"Machine ID: {machine_id}")

# Check if already activated
local = load_local_license()
if local:
    print(f"Already activated with license: {local.get('license_key', 'Unknown')}")
    print(f"Expiry: {local.get('expiry_date', 'Unknown')}")
else:
    print("No local license found")

# Try to activate with a key
# Using a basic license key from the database
test_key = "M0LK-Z1JR-YSCH-KJUG-4QBR-VS32-3M1X-NQBN"
print(f"\nTrying to activate with key: {test_key}")

success, result = activate_license(test_key, machine_id)
if success:
    print(f"SUCCESS! License activated.")
    print(f"Expiry: {result.get('expiry_date', 'Unknown')}")
    print(f"Features: {result.get('features', {})}")
else:
    print(f"FAILED: {result}")
