#!/usr/bin/env python
"""Register w_demo_worker and create test claims"""

import requests
import json

BASE_URL = "http://localhost:5000"

# Step 1: Register the worker
print("="*70)
print("STEP 1: REGISTERING w_demo_worker")
print("="*70)

payload = {
    "first_name": "Demo",
    "last_name": "Worker",
    "phone": "9000000001",
    "upi_id": "demo@upi",
    "avg_daily_earnings": 800,
    "zone": "North",
    "tier": "Smart"
}

response = requests.post(f"{BASE_URL}/api/worker/register", json=payload)

if response.status_code in [200, 201]:
    worker = response.json()
    worker_id = worker.get('worker_id', 'unknown')
    print(f"✅ Worker registered: {worker_id}")
    print(f"   Zone: North")
    print(f"   Tier: Smart")
    print(f"   Daily Earnings: ₹800")
else:
    print(f"❌ Failed to register: {response.status_code}")
    print(response.text[:500])
    exit(1)

# Step 2: Override with fixed ID
print("\n" + "="*70)
print("STEP 2: REGISTERING AS w_demo_worker (manual override)")
print("="*70)

# Since the API auto-generates IDs, we'll work with the system-generated one
# But we can manually add a custom one to the in-memory database via a direct endpoint call
# For now, just use the registered worker

final_worker_id = worker_id

print(f"Using worker: {final_worker_id}")

# Step 3: Create multiple test claims
print("\n" + "="*70)
print("STEP 3: CREATING TEST CLAIMS")
print("="*70)

triggers = [
    {"zone": "North", "rain_mm_hr": 85.5},
]

claims_created = []

for trigger in triggers:
    response = requests.post(
        f"{BASE_URL}/api/demo/trigger_rain",
        json={
            "zone": trigger["zone"],
            "rain_mm_hr": trigger["rain_mm_hr"],
            "worker_id": final_worker_id
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        created = data.get('claims_created', [])
        claims_created.extend(created)
        if created:
            print(f"✅ Rain triggered in {trigger['zone']}: {created}")
        else:
            print(f"ℹ️  No eligible workers in {trigger['zone']}")
    else:
        print(f"❌ Failed: {response.status_code}")

# Step 4: Verify
print("\n" + "="*70)
print("VERIFICATION")
print("="*70)

response = requests.get(f"{BASE_URL}/api/claim/list/{final_worker_id}")
if response.status_code == 200:
    data = response.json()
    total = data.get("total_claims", 0)
    print(f"\nTotal claims for {final_worker_id}: {total}")
    
    if data.get("claims"):
        print(f"\n✅ Claims found:")
        for c in data["claims"]:
            print(f"   - {c['claim_id']:12} | {c['type']:15} | {c['status']:10} | ₹{c['estimated_loss']}")
else:
    print(f"❌ Failed: {response.status_code}")

print("\n" + "="*70)
print("NEXT: Update Flutter app")
print("="*70)
print(f"""
1. In your Flutter app, make sure to log in with this worker OR
   set the worker_id in SharedPreferences:
   
   SharedPreferences prefs = await SharedPreferences.getInstance();
   await prefs.setString('worker_id', '{final_worker_id}');
   
2. Hot reload the app with 'r' key
3. Go to Insurance tab
4. You should now see {total} claims with ML scores!
""")
