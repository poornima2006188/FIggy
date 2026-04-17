#!/usr/bin/env python
"""
Directly insert claims into the running Flask server's in-memory database.
No need for API calls or workers - just populate the claims.
"""

import sys
import requests
sys.path.insert(0, '.')

from app import create_app
from app.models import db_handler, memory_claims
from datetime import datetime, timedelta

def add_demo_claims_directly():
    """Add claims directly to in-memory database"""
    
    app = create_app()
    
    with app.app_context():
        print("="*70)
        print("ADDING DEMO CLAIMS TO IN-MEMORY DATABASE")
        print("="*70)
        
        test_claims = [
            {
                "claim_id": "CLM-2026-04-17-A001",
                "worker_id": "w_demo_worker",
                "claim_type": "Heavy Rain",
                "status": "approved",
                "estimated_loss": 600,
                "eligible_payout": 480,
                "created_at": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
                "payout_status": "Paid"
            },
            {
                "claim_id": "CLM-2026-04-17-A002",
                "worker_id": "w_demo_worker",
                "claim_type": "Flood",
                "status": "verifying",
                "estimated_loss": 500,
                "eligible_payout": 0,
                "created_at": (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z",
                "payout_status": "Pending"
            },
            {
                "claim_id": "CLM-2026-04-17-A003",
                "worker_id": "w_demo_worker",
                "claim_type": "Extreme Heat",
                "status": "rejected",
                "estimated_loss": 300,
                "eligible_payout": 0,
                "created_at": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
                "payout_status": "Rejected"
            },
            {
                "claim_id": "CLM-2026-04-17-A004",
                "worker_id": "w_demo_worker",
                "claim_type": "Heavy Rain",
                "status": "approved",
                "estimated_loss": 450,
                "eligible_payout": 360,
                "created_at": (datetime.utcnow() - timedelta(hours=3)).isoformat() + "Z",
                "payout_status": "Paid"
            }
        ]
        
        print(f"\nAdding {len(test_claims)} claims to memory...\n")
        
        for i, claim in enumerate(test_claims, 1):
            try:
                # Direct insert into memory_claims list
                memory_claims.append(claim)
                print(f"{i}. {claim['claim_id']}")
                print(f"   Type: {claim['claim_type']}")
                print(f"   Loss: ₹{claim['estimated_loss']} → Payout: ₹{claim['eligible_payout']}")
                print(f"   Status: {claim['status']}")
                print(f"   ✅ Added to memory\n")
            except Exception as e:
                print(f"   ❌ Error: {e}\n")
        
        print("="*70)
        print("VERIFICATION")
        print("="*70)
        
        # Verify by fetching from db_handler
        all_claims = db_handler.get_all_claims()
        demo_worker_claims = db_handler.get_claims_by_worker("w_demo_worker")
        
        print(f"\nTotal claims in memory: {len(all_claims)}")
        print(f"Claims for w_demo_worker: {len(demo_worker_claims)}")
        
        if demo_worker_claims:
            print("\nClaims for w_demo_worker:")
            for c in demo_worker_claims:
                print(f"  - {c['claim_id']} ({c['claim_type']}) - {c['status']}")

if __name__ == "__main__":
    add_demo_claims_directly()
