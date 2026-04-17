"""
Database Seeder - Add test claims directly to the backend database
This will populate mock claims that you'll see in the Flutter app
"""

import sys
sys.path.insert(0, '.')

from app import create_app
from app.models import db_handler, CLAIM_SCHEMA_TEMPLATE, ClaimStatus
from datetime import datetime, timedelta
import json

def seed_test_claims(worker_id="w_demo_worker"):
    """Add realistic test claims to the database"""
    
    print("\n" + "="*70)
    print("SEEDING TEST CLAIMS TO DATABASE")
    print("="*70)
    
    test_claims = [
        # Claim 1: Genuine rain disruption (auto-payout)
        {
            "claim_id": "CLM-2026-04-17-A001",
            "worker_id": worker_id,
            "zone": "Mumbai_Zone_5",
            "claim_type": "heavy_rain",
            "disruption_type": "heavy_rain",
            "disruption_event_id": "event_rain_001",
            "trigger_type": "parametric",
            "status": "Approved",
            "payout_status": "Paid",
            "created_at": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
            "estimated_loss": 600,
            "eligible_payout": 480,
            "claim_source": "auto",
            "description": "Heavy rain caused no deliveries for 3 hours",
            "active_minutes": 180,
            "delivery_attempts": 0,
            "raw_features": {
                "gps_displacement_m": 150.2,
                "motion_continuity_score": 0.92,
                "road_match_score": 0.95,
                "app_foreground_ratio": 0.98,
                "rainfall_mm_per_hr": 35.5,
                "aqi_index_current": 150,
                "loss_plausibility_score": 0.94,
                "delivery_rate_vs_baseline": 0.05,
            }
        },
        
        # Claim 2: Medium confidence (soft-verify)
        {
            "claim_id": "CLM-2026-04-17-A002",
            "worker_id": worker_id,
            "zone": "Mumbai_Zone_5",
            "claim_type": "curfew",
            "disruption_type": "curfew",
            "disruption_event_id": "event_curfew_001",
            "trigger_type": "parametric",
            "status": "Verifying",
            "payout_status": "Pending",
            "created_at": (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z",
            "estimated_loss": 500,
            "eligible_payout": 0,
            "claim_source": "auto",
            "description": "Curfew enforced, unable to work",
            "active_minutes": 120,
            "delivery_attempts": 2,
            "raw_features": {
                "gps_displacement_m": 450.5,
                "motion_continuity_score": 0.65,
                "road_match_score": 0.72,
                "app_foreground_ratio": 0.85,
                "rainfall_mm_per_hr": 2.1,
                "aqi_index_current": 180,
                "loss_plausibility_score": 0.68,
                "delivery_rate_vs_baseline": 0.35,
            }
        },
        
        # Claim 3: Low confidence (manual flag)
        {
            "claim_id": "CLM-2026-04-17-A003",
            "worker_id": worker_id,
            "zone": "Mumbai_Zone_5",
            "claim_type": "flood",
            "disruption_type": "flood",
            "disruption_event_id": "event_flood_001",
            "trigger_type": "manual",
            "status": "Rejected",
            "payout_status": "Denied",
            "created_at": (datetime.utcnow() - timedelta(hours=5)).isoformat() + "Z",
            "estimated_loss": 300,
            "eligible_payout": 0,
            "claim_source": "manual",
            "description": "Claimed flood but GPS shows high movement",
            "active_minutes": 45,
            "delivery_attempts": 12,
            "raw_features": {
                "gps_displacement_m": 2500.8,
                "motion_continuity_score": 0.15,
                "road_match_score": 0.22,
                "app_foreground_ratio": 0.10,
                "rainfall_mm_per_hr": 5.2,
                "aqi_index_current": 120,
                "loss_plausibility_score": 0.25,
                "delivery_rate_vs_baseline": 1.2,
            }
        },
        
        # Claim 4: Very genuine (high score)
        {
            "claim_id": "CLM-2026-04-17-A004",
            "worker_id": worker_id,
            "zone": "Mumbai_Zone_5",
            "claim_type": "heavy_rain",
            "disruption_type": "heavy_rain",
            "disruption_event_id": "event_rain_002",
            "trigger_type": "parametric",
            "status": "Approved",
            "payout_status": "Paid",
            "created_at": (datetime.utcnow() - timedelta(days=1)).isoformat() + "Z",
            "estimated_loss": 450,
            "eligible_payout": 360,
            "claim_source": "auto",
            "description": "Heavy downpour, stayed home",
            "active_minutes": 240,
            "delivery_attempts": 1,
            "raw_features": {
                "gps_displacement_m": 80.3,
                "motion_continuity_score": 0.96,
                "road_match_score": 0.98,
                "app_foreground_ratio": 0.99,
                "rainfall_mm_per_hr": 45.2,
                "aqi_index_current": 200,
                "loss_plausibility_score": 0.97,
                "delivery_rate_vs_baseline": 0.01,
            }
        },
    ]
    
    print(f"\nAdding {len(test_claims)} test claims for worker: {worker_id}\n")
    
    for i, claim in enumerate(test_claims, 1):
        try:
            claim_id = claim['claim_id']
            print(f"{i}. Adding {claim_id}")
            print(f"   Type: {claim['claim_type']}")
            print(f"   Status: {claim['status']}")
            print(f"   Loss: ₹{claim['estimated_loss']} → Payout: ₹{claim['eligible_payout']}")
            
            # Save to database
            claim_id_result = db_handler.save_claim(claim)
            print(f"   ✅ Saved (ID: {claim_id_result})\n")
            
        except Exception as e:
            print(f"   ❌ Error: {e}\n")
    
    print("="*70)
    print("✅ DATABASE SEEDING COMPLETE")
    print("="*70)
    print(f"\nWorker ID: {worker_id}")
    print(f"\nNow:")
    print("1. Open Flutter app")
    print("2. Go to Insurance tab")
    print("3. You should see {len(test_claims)} claims with ML scores!")
    print("\n" + "="*70)


if __name__ == "__main__":
    # Create app context for database operations
    app = create_app()
    with app.app_context():
        seed_test_claims(worker_id="w_demo_worker")
