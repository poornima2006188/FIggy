#!/usr/bin/env python
"""
Simple solution: Create multiple claims using the existing demo/trigger_rain endpoint
by registering a test worker first, then triggering rain multiple times.
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def register_test_worker():
    """Register w_demo_worker if not exists"""
    payload = {
        "first_name": "Demo",
        "last_name": "Worker",
        "phone": "9999999999",
        "upi_id": "demo@upi",
        "avg_daily_earnings": 800,
        "zone": "North",
        "tier": "Smart"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/worker/register",
        json=payload
    )
    
    if response.status_code in [200, 201]:
        worker = response.json()
        worker_id = worker.get('worker_id', 'unknown')
        print(f"✅ Worker registered: {worker_id}")
        return worker_id
    else:
        print(f"❌ Registration failed: {response.status_code}")
        print(response.text[:300])
        return None

def create_test_claims():
    """Create multiple test claims using demo trigger"""
    
    print("="*70)
    print("CREATING TEST CLAIMS USING DEMO TRIGGER ENDPOINT")
    print("="*70)
    
    # Try to use existing w_demo_worker, or register new one
    worker_id = "w_demo_worker"
    
    print(f"\nUsing worker: {worker_id}")
    print("Triggering rain events to create claims...")
    
    claims_all = []
    
    # Create multiple claims by triggering rain multiple times
    triggers = [
        {"zone": "North", "rain_mm_hr": 85.5, "name": "Heavy Rain (85mm/hr)"},
        {"zone": "East", "rain_mm_hr": 45.2, "name": "Moderate Rain (45mm/hr)"},
        {"zone": "South", "rain_mm_hr": 102.8, "name": "Extreme Rain (102mm/hr)"},
        {"zone": "West", "rain_mm_hr": 35.1, "name": "Light Rain (35mm/hr)"},
    ]
    
    for i, trigger in enumerate(triggers, 1):
        response = requests.post(
            f"{BASE_URL}/api/demo/trigger_rain",
            json={
                "zone": trigger["zone"],
                "rain_mm_hr": trigger["rain_mm_hr"],
                "worker_id": worker_id
            }
        )
        
        print(f"\n{i}. {trigger['name']}")
        if response.status_code == 200:
            data = response.json()
            created = data.get('claims_created', [])
            claims_all.extend(created)
            if created:
                print(f"   ✅ Created: {created}")
            else:
                print(f"   ℹ️  No worker eligible in this zone")
        else:
            print(f"   ❌ Failed: {response.status_code}")
    
    # Verify claims for the worker
    print("\n" + "="*70)
    print("VERIFICATION")
    print("="*70)
    
    response = requests.get(f"{BASE_URL}/api/claim/list/{worker_id}")
    if response.status_code == 200:
        data = response.json()
        total = data.get("total_claims", 0)
        print(f"\nTotal claims for {worker_id}: {total}")
        
        if data.get("claims"):
            print(f"\n✅ Claims created:")
            for c in data["claims"]:
                print(f"   - {c['claim_id']:12} | {c['type']:15} | {c['status']:10} | Loss: ₹{c['estimated_loss']} → Payout: ₹{c['compensation']}")
        else:
            print(f"⚠️ No claims found (worker may not exist in any zone)")
    else:
        print(f"❌ Failed to fetch: {response.status_code}")
        
    print("\n" + "="*70)
    print("Next steps:")
    print("1. Update Flutter app to use: worker_id = 'w_demo_worker'")
    print("2. Go to Insurance tab and refresh")
    print("3. You should see the claims with ML scores!")
    print("="*70)

if __name__ == "__main__":
    create_test_claims()
