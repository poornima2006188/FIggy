"""
Static test data initialization for demo/development
This data is loaded into memory when the Flask app starts
"""

from datetime import datetime, timedelta


def get_static_test_data():
    """Returns a list of realistic test claims for demo purposes"""
    
    worker_id = "w_demo_worker"
    now = datetime.utcnow()
    
    test_claims = [
        # Claim 1: Genuine rain disruption (auto-payout) - 2 hours ago
        {
            "claim_id": "CLM-2026-04-17-A001",
            "worker_id": worker_id,
            "zone": "North",
            "claim_type": "heavy_rain",
            "disruption_type": "heavy_rain",
            "trigger_type": "parametric",
            "status": "approved",
            "payout_status": "paid",
            "created_at": (now - timedelta(hours=2)).isoformat() + "Z",
            "updated_at": (now - timedelta(hours=1, minutes=30)).isoformat() + "Z",
            "estimated_loss": 600,
            "eligible_payout": 480,
            "compensation": 480,
            "claim_source": "auto",
            "description": "Heavy rain caused no deliveries for 3 hours",
            "active_minutes": 180,
            "delivery_attempts": 0,
            "ml_score": {
                "composite_claim_score": 0.87,
                "confidence_level": "high",
                "routing_decision": "auto_payout",
                "lstm_pow_confidence": 0.88,
                "if_fraud_risk_score": 0.12,
                "gbm_fraud_probability": 0.08
            }
        },
        
        # Claim 2: Medium confidence (soft-verify) - 1 hour ago
        {
            "claim_id": "CLM-2026-04-17-A002",
            "worker_id": worker_id,
            "zone": "North",
            "claim_type": "curfew",
            "disruption_type": "curfew",
            "trigger_type": "parametric",
            "status": "verifying",
            "payout_status": "pending",
            "created_at": (now - timedelta(hours=1)).isoformat() + "Z",
            "updated_at": (now - timedelta(minutes=45)).isoformat() + "Z",
            "estimated_loss": 500,
            "eligible_payout": 0,
            "compensation": 0,
            "claim_source": "auto",
            "description": "Curfew enforced, unable to work",
            "active_minutes": 120,
            "delivery_attempts": 2,
            "ml_score": {
                "composite_claim_score": 0.58,
                "confidence_level": "medium",
                "routing_decision": "soft_verify",
                "lstm_pow_confidence": 0.62,
                "if_fraud_risk_score": 0.35,
                "gbm_fraud_probability": 0.42
            }
        },
        
        # Claim 3: Low confidence (manual flag) - 45 mins ago
        {
            "claim_id": "CLM-2026-04-17-A003",
            "worker_id": worker_id,
            "zone": "North",
            "claim_type": "flood",
            "disruption_type": "flood",
            "trigger_type": "parametric",
            "status": "rejected",
            "payout_status": "rejected",
            "created_at": (now - timedelta(minutes=45)).isoformat() + "Z",
            "updated_at": (now - timedelta(minutes=30)).isoformat() + "Z",
            "estimated_loss": 800,
            "eligible_payout": 0,
            "compensation": 0,
            "claim_source": "auto",
            "description": "Flood reported in area, but high suspicious activity",
            "active_minutes": 90,
            "delivery_attempts": 8,
            "ml_score": {
                "composite_claim_score": 0.38,
                "confidence_level": "low",
                "routing_decision": "manual_flag",
                "lstm_pow_confidence": 0.42,
                "if_fraud_risk_score": 0.68,
                "gbm_fraud_probability": 0.72
            }
        },
        
        # Claim 4: Another high confidence (auto-payout) - 30 mins ago
        {
            "claim_id": "CLM-2026-04-17-A004",
            "worker_id": worker_id,
            "zone": "North",
            "claim_type": "extreme_heat",
            "disruption_type": "heat",
            "trigger_type": "parametric",
            "status": "approved",
            "payout_status": "paid",
            "created_at": (now - timedelta(minutes=30)).isoformat() + "Z",
            "updated_at": (now - timedelta(minutes=15)).isoformat() + "Z",
            "estimated_loss": 450,
            "eligible_payout": 360,
            "compensation": 360,
            "claim_source": "auto",
            "description": "Extreme heat (45°C) caused reduced delivery capacity",
            "active_minutes": 150,
            "delivery_attempts": 1,
            "ml_score": {
                "composite_claim_score": 0.82,
                "confidence_level": "high",
                "routing_decision": "auto_payout",
                "lstm_pow_confidence": 0.85,
                "if_fraud_risk_score": 0.15,
                "gbm_fraud_probability": 0.12
            }
        },
        
        # Claim 5: Mixed evidence (soft-verify) - 20 mins ago
        {
            "claim_id": "CLM-2026-04-17-A005",
            "worker_id": worker_id,
            "zone": "North",
            "claim_type": "heavy_rain",
            "disruption_type": "heavy_rain",
            "trigger_type": "parametric",
            "status": "verifying",
            "payout_status": "pending",
            "created_at": (now - timedelta(minutes=20)).isoformat() + "Z",
            "updated_at": (now - timedelta(minutes=10)).isoformat() + "Z",
            "estimated_loss": 550,
            "eligible_payout": 0,
            "compensation": 0,
            "claim_source": "auto",
            "description": "Rain reported, but some activity detected during claim period",
            "active_minutes": 140,
            "delivery_attempts": 3,
            "ml_score": {
                "composite_claim_score": 0.62,
                "confidence_level": "medium",
                "routing_decision": "soft_verify",
                "lstm_pow_confidence": 0.68,
                "if_fraud_risk_score": 0.32,
                "gbm_fraud_probability": 0.38
            }
        }
    ]
    
    return worker_id, test_claims


def get_static_worker_data():
    """Returns test worker profile"""
    
    return {
        "worker_id": "w_demo_worker",
        "name": "Demo Worker",
        "phone": "+91-9876543210",
        "email": "demo.worker@figgy.app",
        "zone": "North",
        "vehicle_type": "2wheeler",
        "active_tier": "Smart",
        "premium_status": "Active",
        "date_joined": (datetime.utcnow() - timedelta(days=365)).isoformat() + "Z",
        "total_premium_paid": 1040,
        "rating": 4.8,
        "is_active": True
    }


def seed_static_data_to_memory():
    """
    Loads static test data into in-memory database on startup
    Call this from app/__init__.py after creating the app
    """
    from app.models import memory_claims, memory_workers
    import logging
    
    logger = logging.getLogger("FIGGY_STATIC_DATA")
    
    try:
        # Add worker to the memory_workers list
        worker = get_static_worker_data()
        memory_workers.append(worker)
        logger.info(f"✅ Loaded static worker: {worker['worker_id']}")
        
        # Add claims to the memory_claims list
        worker_id, claims = get_static_test_data()
        for claim in claims:
            memory_claims.append(claim)
        
        logger.info(f"✅ Loaded {len(claims)} static test claims for {worker_id}")
        
    except Exception as e:
        logger.error(f"❌ Error loading static data: {e}")
