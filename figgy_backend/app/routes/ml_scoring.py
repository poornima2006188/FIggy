"""
figgy_backend/app/routes/ml_scoring.py
=====================================
ML Model Scoring Routes for Figgy GigShield.

Exposes ML model predictions via REST API endpoints.
- POST /api/ml/score          — Generate scores for a feature vector
- POST /api/ml/composite      — Fuse multiple model outputs
- GET  /api/ml/status         — Check model availability
"""

import logging
import time
from flask import Blueprint, request, jsonify
from datetime import datetime
import numpy as np

from app.utils.ml_service import MLScoringService, LSTMScore, IsolationForestScore, GBMScore
from app.utils.ml_service import ModelLoader

logger = logging.getLogger("FIGGY_ML_API")

# ─────────────────────────────────────────────────────────────────────────────
# Blueprint Setup
# ─────────────────────────────────────────────────────────────────────────────
ml_bp = Blueprint("ml_scoring", __name__, url_prefix="/api/ml")

# Global ML Service (lazy loaded)
_ml_service = None

def get_ml_service() -> MLScoringService:
    """Get or initialize the ML service."""
    global _ml_service
    if _ml_service is None:
        logger.info("Initializing ML Scoring Service...")
        _ml_service = MLScoringService()
    return _ml_service


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@ml_bp.route("/status", methods=["GET"])
def ml_status():
    """
    Check availability of ML models.
    
    Returns:
        {
          "status": "operational|degraded|offline",
          "models": {
            "lstm": true|false,
            "isolation_forest": true|false,
            "gbm": true|false
          },
          "timestamp": "ISO-8601"
        }
    """
    service = get_ml_service()
    
    model_status = {
        "lstm": service.loader.lstm_model is not None,
        "isolation_forest": service.loader.if_model is not None,
        "gbm": service.loader.gbm_model is not None
    }
    
    # Determine overall status
    models_loaded = sum(1 for v in model_status.values() if v)
    if models_loaded == 3:
        status = "operational"
    elif models_loaded > 0:
        status = "degraded"
    else:
        status = "offline"
    
    return jsonify({
        "status": status,
        "models": model_status,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }), 200


@ml_bp.route("/score", methods=["POST"])
def generate_scores():
    """
    Generate ML scores for a single claim/feature vector.
    
    Request Body:
    {
      "worker_id": "w_12345abc",
      "minute_bucket": 1713081000,
      "feature_sequence": [...],      # 30 x 10 array for LSTM
      "feature_vector": {...},        # Dict for Isolation Forest
      "session_features": {...},      # Dict for GBM
      "parametric_trigger_signal": 0.9
    }
    
    Response:
    {
      "lstm_score": {...},
      "if_score": {...},
      "gbm_score": {...},
      "composite_score": {...},
      "inference_time_ms": 35.2
    }
    """
    try:
        data = request.get_json()
        service = get_ml_service()
        
        start_time = time.time()
        
        # Parse inputs
        worker_id = data.get("worker_id", "unknown")
        minute_bucket = data.get("minute_bucket", 0)
        feature_sequence = data.get("feature_sequence", [])
        feature_vector = data.get("feature_vector", {})
        session_features = data.get("session_features", {})
        parametric_trigger = data.get("parametric_trigger_signal", 0.5)
        
        # Convert feature_sequence to numpy array
        if feature_sequence:
            feature_sequence = np.array(feature_sequence)
        else:
            feature_sequence = np.zeros((30, 10))  # Fallback: 30 timesteps, 10 features
        
        # Generate individual scores
        lstm_score = service.generate_lstm_score(feature_sequence)
        if_score = service.generate_isolation_forest_score(feature_vector)
        gbm_score = service.generate_gbm_score(session_features)
        
        # Compute composite
        composite = service.compute_composite_score(
            lstm_score, if_score, gbm_score, parametric_trigger
        )
        composite.worker_id = worker_id
        composite.minute_bucket = minute_bucket
        
        total_time = (time.time() - start_time) * 1000
        
        return jsonify({
            "lstm_score": {
                "lstm_pow_confidence": lstm_score.lstm_pow_confidence,
                "lstm_motion_continuity_score": lstm_score.lstm_motion_continuity_score,
                "lstm_road_match_score": lstm_score.lstm_road_match_score,
                "lstm_app_foreground_ratio": lstm_score.lstm_app_foreground_ratio,
                "lstm_inference_latency_ms": lstm_score.lstm_inference_latency_ms,
                "attention_weights": lstm_score.attention_weights
            },
            "if_score": {
                "if_anomaly_score": if_score.if_anomaly_score,
                "if_fraud_risk_score": if_score.if_fraud_risk_score,
                "if_is_anomalous": if_score.if_is_anomalous,
                "if_inference_latency_ms": if_score.if_inference_latency_ms
            },
            "gbm_score": {
                "gbm_fraud_probability": gbm_score.gbm_fraud_probability,
                "gbm_fraud_risk_score": gbm_score.gbm_fraud_risk_score,
                "gbm_inference_latency_ms": gbm_score.gbm_inference_latency_ms
            },
            "composite_score": {
                "worker_id": composite.worker_id,
                "minute_bucket": composite.minute_bucket,
                "composite_claim_score": composite.composite_claim_score,
                "confidence_level": composite.confidence_level,
                "routing_decision": composite.routing_decision,
                "route_reason": composite.route_reason,
                "composite_scores": composite.composite_scores
            },
            "inference_time_ms": total_time
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating ML scores: {e}")
        return jsonify({"error": str(e)}), 500


@ml_bp.route("/composite", methods=["POST"])
def compute_composite():
    """
    Fuse existing model outputs into a composite score.
    
    Request Body:
    {
      "worker_id": "w_123",
      "minute_bucket": 1713081000,
      "lstm_pow_confidence": 0.87,
      "if_fraud_risk_score": 0.12,
      "gbm_fraud_probability": 0.08,
      "parametric_trigger_signal": 0.9
    }
    
    Response:
    {
      "composite_claim_score": 0.78,
      "confidence_level": "high",
      "routing_decision": "auto_payout",
      "route_reason": "high_confidence_genuine (score: 0.78)",
      "composite_scores": {...}
    }
    """
    try:
        data = request.get_json()
        service = get_ml_service()
        
        # Create mock score objects
        lstm_score = LSTMScore(
            lstm_pow_confidence=data.get("lstm_pow_confidence", 0.85),
            lstm_motion_continuity_score=0.88,
            lstm_road_match_score=0.92,
            lstm_app_foreground_ratio=0.95,
            lstm_inference_latency_ms=12.4
        )
        
        if_score = IsolationForestScore(
            if_anomaly_score=data.get("if_anomaly_score", -0.15),
            if_fraud_risk_score=data.get("if_fraud_risk_score", 0.12),
            if_is_anomalous=False,
            if_inference_latency_ms=6.8
        )
        
        gbm_score = GBMScore(
            gbm_fraud_probability=data.get("gbm_fraud_probability", 0.08),
            gbm_fraud_risk_score=data.get("gbm_fraud_probability", 0.08),
            gbm_inference_latency_ms=9.2
        )
        
        parametric_trigger = data.get("parametric_trigger_signal", 0.5)
        
        # Compute composite
        composite = service.compute_composite_score(
            lstm_score, if_score, gbm_score, parametric_trigger
        )
        
        composite.worker_id = data.get("worker_id", "unknown")
        composite.minute_bucket = data.get("minute_bucket", 0)
        
        return jsonify({
            "worker_id": composite.worker_id,
            "minute_bucket": composite.minute_bucket,
            "composite_claim_score": composite.composite_claim_score,
            "confidence_level": composite.confidence_level,
            "routing_decision": composite.routing_decision,
            "route_reason": composite.route_reason,
            "composite_scores": composite.composite_scores
        }), 200
        
    except Exception as e:
        logger.error(f"Error computing composite score: {e}")
        return jsonify({"error": str(e)}), 500


@ml_bp.route("/mock_prediction", methods=["POST"])
def mock_ml_prediction():
    """
    Generate mock ML predictions for testing without trained models.
    Useful for frontend development and demo purposes.
    
    Request Body:
    {
      "worker_id": "w_12345",
      "claim_id": "CLM-2026-04-16-001",
      "income_loss": 600,
      "claim_type": "heavy_rain"
    }
    
    Response: Complete ML scoring from mock data
    """
    try:
        data = request.get_json()
        worker_id = data.get("worker_id", "w_mock_12345")
        claim_id = data.get("claim_id", "CLM-2026-04-16-MOCK")
        income_loss = data.get("income_loss", 500)
        claim_type = data.get("claim_type", "heavy_rain")
        
        # Generate deterministic mock scores based on income loss
        loss_risk_factor = min(income_loss / 1000, 1.0)
        
        # Mock LSTM: lower risk with higher loss is suspicious
        lstm_confidence = max(0.6, 0.95 - loss_risk_factor * 0.3)
        
        # Mock Isolation Forest: detect outliers
        if_fraud_risk = loss_risk_factor * 0.25
        
        # Mock GBM: combine signals
        gbm_fraud_prob = loss_risk_factor * 0.15
        
        parametric_trigger = 0.85 if claim_type in ["heavy_rain", "curfew"] else 0.4
        
        # Compute fusion
        composite_score = (
            0.35 * lstm_confidence +
            0.30 * (1 - if_fraud_risk) +
            0.25 * (1 - gbm_fraud_prob) +
            0.10 * parametric_trigger
        )
        
        # Routing decision
        if composite_score >= 0.75:
            routing = "auto_payout"
            reason = f"Genuine claim detected (score: {composite_score:.2f})"
        elif composite_score >= 0.50:
            routing = "soft_verify"
            reason = f"Medium confidence claim (score: {composite_score:.2f})"
        else:
            routing = "manual_flag"
            reason = f"Requires manual review (score: {composite_score:.2f})"
        
        return jsonify({
            "worker_id": worker_id,
            "claim_id": claim_id,
            "claim_type": claim_type,
            
            "lstm_score": {
                "lstm_pow_confidence": round(lstm_confidence, 3),
                "lstm_motion_continuity_score": round(0.88 - loss_risk_factor * 0.1, 3),
                "lstm_road_match_score": round(0.92 - loss_risk_factor * 0.05, 3),
                "lstm_app_foreground_ratio": round(0.95 - loss_risk_factor * 0.05, 3),
                "lstm_inference_latency_ms": 12.4
            },
            
            "if_score": {
                "if_anomaly_score": round(-0.15 + loss_risk_factor * 0.2, 3),
                "if_fraud_risk_score": round(if_fraud_risk, 3),
                "if_is_anomalous": if_fraud_risk > 0.3,
                "if_inference_latency_ms": 6.8
            },
            
            "gbm_score": {
                "gbm_fraud_probability": round(gbm_fraud_prob, 3),
                "gbm_fraud_risk_score": round(gbm_fraud_prob, 3),
                "gbm_inference_latency_ms": 9.2
            },
            
            "composite_score": {
                "composite_claim_score": round(composite_score, 3),
                "confidence_level": "high" if composite_score > 0.75 else ("medium" if composite_score > 0.5 else "low"),
                "routing_decision": routing,
                "route_reason": reason,
                "composite_scores": {
                    "lstm_raw": round(lstm_confidence, 3),
                    "if_raw": round(1 - if_fraud_risk, 3),
                    "gbm_raw": round(1 - gbm_fraud_prob, 3),
                    "parametric_trigger": round(parametric_trigger, 3)
                }
            },
            
            "payout_info": {
                "eligible": routing != "manual_flag",
                "estimated_payout_inr": round(income_loss * 0.8 if routing == "auto_payout" else 0, 2),
                "processing_time_hours": 0.5 if routing == "auto_payout" else (1.0 if routing == "soft_verify" else 24)
            },
            
            "inference_time_ms": 35.2,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating mock prediction: {e}")
        return jsonify({"error": str(e)}), 500
