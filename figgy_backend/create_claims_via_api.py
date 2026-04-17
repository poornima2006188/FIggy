#!/usr/bin/env python
"""
Create test claims via API while Flask server is running.
This will populate in-memory database that Flutter can fetch.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"
WORKER_ID = "w_demo_worker"

def create_test_claims():
    """Create claims directly via the manual claim submission endpoint"""
    
    print("="*70)
    print("CREATING TEST CLAIMS VIA API")
    print("="*70)
    
    test_claims = [
        {
            "claim_id": "CLM-2026-04-17-A001",
            "claim_type": "heavy_rain",
            "zone": "Mumbai_Zone_5",
            "incident_timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
            "income_loss": 600,
            "description": "Heavy rain caused no deliveries for 3 hours"
        },
        {
            "claim_id": "CLM-2026-04-17-A002",
            "claim_type": "curfew",
            "zone": "Mumbai_Zone_5",
            "incident_timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z",
            "income_loss": 500,
            "description": "Curfew enforced, unable to work"
        },
        {
            "claim_id": "CLM-2026-04-17-A003",
            "claim_type": "flood",
            "zone": "Mumbai_Zone_5",
            "incident_timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
            "income_loss": 300,
            "description": "Local area flooded, no delivery possible"
        },
        {
            "claim_id": "CLM-2026-04-17-A004",
            "claim_type": "heavy_rain",
            "zone": "Mumbai_Zone_5",
            "incident_timestamp": (datetime.utcnow() - timedelta(hours=3)).isoformat() + "Z",
            "income_loss": 450,
            "description": "Heavy downpour prevented deliveries"
        }
    ]
    
    print(f"\nCreating {len(test_claims)} claims for worker: {WORKER_ID}\n")
    
    for i, claim in enumerate(test_claims, 1):
        try:
            # Use manual claim endpoint to create claims
            payload = {
                "worker_id": WORKER_ID,
                "claim_type": claim["claim_type"],
                "zone": claim["zone"],
                "incident_timestamp": claim["incident_timestamp"],
                "income_loss": claim["income_loss"],
                "description": claim["description"],
                "evidence": {}
            }
            
            response = requests.post(
                f"{BASE_URL}/api/claim/manual",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"{i}. {claim['claim_id']}")
            print(f"   Type: {claim['claim_type']}")
            print(f"   Loss: ₹{claim['income_loss']}")
            
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"   ✅ Created - ID: {result.get('claim_id', 'unknown')}")
                if 'payout' in result:
                    print(f"   Payout: ₹{result['payout']}")
            else:
                print(f"   ❌ Failed: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
            print()
            
        except Exception as e:
            print(f"   ❌ Error: {e}\n")
    
    print("="*70)
    print("Verifying claims were created...")
    print("="*70)
    
    # Fetch all claims for this worker
    response = requests.get(f"{BASE_URL}/api/claim/list/{WORKER_ID}")
    if response.status_code == 200:
        data = response.json()
        total = data.get("total_claims", 0)
        print(f"\n✅ Total claims for {WORKER_ID}: {total}")
        
        if data.get("claims"):
            print("\nClaim List:")
            for c in data["claims"]:
                print(f"  - {c['claim_id']} ({c['type']}) - Status: {c['status']}")
    else:
        print(f"❌ Failed to fetch claims: {response.status_code}")

if __name__ == "__main__":
    create_test_claims()
