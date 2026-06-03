import json

# Load the licenses file
with open('ccp crack/_secure_licenses/licenses.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Update all expiry dates from 2025 to 2026
for key, value in data.items():
    if value and 'expiry_date' in value and value['expiry_date']:
        old_date = value['expiry_date']
        if '2025-' in old_date:
            new_date = old_date.replace('2025-', '2026-')
            value['expiry_date'] = new_date
            print(f"Updated {key}: {old_date} -> {new_date}")

# Save the updated file
with open('ccp crack/_secure_licenses/licenses.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("\nAll license expiry dates updated to 2026!")
