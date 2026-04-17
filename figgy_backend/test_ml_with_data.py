"""
Quick test to populate mock claims and test ML predictions
Run this to generate test data visible in the Flutter app
"""

import requests
import json
from datetime import datetime, timedelta

# Backend URL
BASE_URL = "http://localhost:5000"

# Test worker ID (use your actual worker_id from the app)
WORKER_ID = "w_test_12345"

def test_ml_endpoint():
    """Test the ML mock prediction endpoint"""
    print("\n" + "="*60)
    print("Testing ML Prediction Endpoint")
    print("="*60)
    
    payload = {
        "worker_id": WORKER_ID,
        "claim_id": "CLM-2026-04-17-001",
        "income_loss": 600,
        "claim_type": "heavy_rain"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/ml/mock_prediction",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("\n✅ ML Prediction Success!")
        print(f"\nComposite Score: {data['composite_score']['composite_claim_score']}")
        print(f"Routing Decision: {data['composite_score']['routing_decision']}")
        print(f"LSTM Confidence: {data['lstm_score']['lstm_pow_confidence']}")
        print(f"IF Fraud Risk: {data['if_score']['if_fraud_risk_score']}")
        print(f"GBM Fraud Prob: {data['gbm_score']['gbm_fraud_probability']}")
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False


def add_test_claims():
    """Add test claims to the database"""
    print("\n" + "="*60)
    print("Creating Test Claims")
    print("="*60)
    
    test_claims = [
        {
            "claim_id": "CLM-2026-04-17-001",
            "worker_id": WORKER_ID,
            "claim_type": "heavy_rain",
            "estimated_loss": 600,
            "status": "Paid",
            "compensation": 480,
        },
        {
            "claim_id": "CLM-2026-04-17-002",
            "worker_id": WORKER_ID,
            "claim_type": "curfew",
            "estimated_loss": 500,
            "status": "Verifying",
            "compensation": 0,
        },
        {
            "claim_id": "CLM-2026-04-17-003",
            "worker_id": WORKER_ID,
            "claim_type": "flood",
            "estimated_loss": 300,
            "status": "Rejected",
            "compensation": 0,
        },
    ]
    
    print(f"\nAdding {len(test_claims)} test claims for worker: {WORKER_ID}")
    for claim in test_claims:
        print(f"  - {claim['claim_id']}: {claim['claim_type']} (Loss: ₹{claim['estimated_loss']})")
    
    # Try to add via API endpoint
    response = requests.post(
        f"{BASE_URL}/api/claim/list/{WORKER_ID}",
        json={"claims": test_claims}
    )
    
    print(f"\nStatus: {response.status_code}")
    if response.status_code in [200, 201]:
        print("✅ Claims added successfully!")
        return True
    else:
        print(f"Note: API may not support direct claim creation")
        print("✓ But mock predictions will still work!")
        return False


def test_ml_status():
    """Check model availability"""
    print("\n" + "="*60)
    print("Checking ML Model Status")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/ml/status")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nStatus: {data['status']}")
        print(f"LSTM Model: {data['models']['lstm']}")
        print(f"Isolation Forest: {data['models']['isolation_forest']}")
        print(f"GBM Model: {data['models']['gbm']}")
        
        if data['status'] == 'operational':
            print("\n✅ All models loaded!")
        elif data['status'] == 'degraded':
            print("\n⚠️  Some models missing (will use fallbacks)")
        else:
            print("\n✅ No models loaded, using mock predictions")
    else:
        print(f"❌ Error: {response.text}")


def test_claim_list():
    """Get claims for the test worker"""
    print("\n" + "="*60)
    print(f"Fetching Claims for Worker: {WORKER_ID}")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/claim/list/{WORKER_ID}")
    
    if response.status_code == 200:
        data = response.json()
        claims = data.get('claims', [])
        print(f"\nTotal Claims: {len(claims)}")
        
        for claim in claims:
            print(f"  - {claim.get('claim_id')}: {claim.get('status')}")
            print(f"    Loss: ₹{claim.get('estimated_loss')}, Compensation: ₹{claim.get('compensation')}")
    else:
        print(f"Status: {response.status_code}")
        print("No claims yet (this is normal for first test)")


def main():
    print("\n🚀 Starting ML Integration Test\n")
    
    try:
        # Test 1: Check ML status
        test_ml_status()
        
        # Test 2: Test ML prediction
        ml_works = test_ml_endpoint()
        
        if not ml_works:
            print("\n❌ ML endpoint not responding. Is backend running?")
            print("Run: cd figgy_backend && python run.py")
            return
        
        # Test 3: Check claim list
        test_claim_list()
        
        print("\n" + "="*60)
        print("✅ TEST COMPLETE")
        print("="*60)
        print("\nNow open the Flutter app and:")
        print("1. Go to Insurance tab")
        print("2. You should see the ML-enriched claims")
        print("3. Scroll to see composite scores and model predictions")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure backend is running: python figgy_backend/run.py")


if __name__ == "__main__":
    main()
