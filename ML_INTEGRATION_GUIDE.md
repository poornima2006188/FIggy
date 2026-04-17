# ML Model Integration Guide for Figgy GigShield

## Overview

This document explains how to integrate the trained ML model with the Figgy backend and display dynamic ML-powered results on the insurance page.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  FLUTTER MOBILE APP (Insurance Screen with ML)                 │
│  - Displays claim history with ML scores                        │
│  - Shows composite claim scores (0-1 scale)                     │
│  - Visualizes routing decisions (auto_payout/soft_verify/flag) │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ↓ HTTP POST/GET
┌─────────────────────────────────────────────────────────────────┐
│  FLASK BACKEND (NEW: app/routes/ml_scoring.py)                 │
│  ┌─────────────────────────────────────────────────────────────┐
│  │ Routes:                                                      │
│  │  POST /api/ml/score           - Generate all ML scores     │
│  │  POST /api/ml/composite        - Fuse model outputs        │
│  │  POST /api/ml/mock_prediction  - Mock data for testing     │
│  │  GET  /api/ml/status           - Check model availability  │
│  └─────────────────────────────────────────────────────────────┘
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────────────┐
│  ML SERVICE LAYER (NEW: app/utils/ml_service.py)               │
│  ┌─────────────────────────────────────────────────────────────┐
│  │ MLScoringService:                                           │
│  │  - generate_lstm_score()         (PyTorch model)           │
│  │  - generate_isolation_forest_score() (scikit-learn)        │
│  │  - generate_gbm_score()          (XGBoost)                 │
│  │  - compute_composite_score()     (Fusion)                  │
│  │                                                             │
│  │ ModelLoader:                                                │
│  │  - load_lstm()                                             │
│  │  - load_isolation_forest()                                 │
│  │  - load_gbm()                                              │
│  └─────────────────────────────────────────────────────────────┘
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────────────┐
│  TRAINED ML MODELS (sore/sore/asdfghjkl;ASDFGHJKL/models/)     │
│  ├─ lstm/checkpoint.pt (PyTorch LSTM)                          │
│  ├─ isolation_forest/model.pkl (scikit-learn)                  │
│  └─ gbm/model.pkl (XGBoost)                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Backend Integration

### 1. ML Service Module (`app/utils/ml_service.py`)

This module handles:

- **Model Loading**: Loads trained LSTM, Isolation Forest, and GBM models
- **Inference**: Runs predictions on feature vectors
- **Fallback Heuristics**: Gracefully degrades if models are unavailable
- **Score Fusion**: Combines 3 model outputs into a composite recommendation

**Key Classes:**

- `MLScoringService`: Main prediction engine
- `ModelLoader`: Handles model persistence and loading
- `LSTMScore`, `IsolationForestScore`, `GBMScore`: Output schemas
- `MLCompositeScore`: Fusion result

### 2. ML Routes (`app/routes/ml_scoring.py`)

Exposes 4 endpoints:

#### a) `POST /api/ml/mock_prediction`

**Purpose:** Quick testing without trained models

**Request:**

```json
{
  "worker_id": "w_12345",
  "claim_id": "CLM-2026-04-16-001",
  "income_loss": 600,
  "claim_type": "heavy_rain"
}
```

**Response:**

```json
{
  "worker_id": "w_12345",
  "claim_id": "CLM-2026-04-16-001",
  "claim_type": "heavy_rain",

  "lstm_score": {
    "lstm_pow_confidence": 0.87,
    "lstm_motion_continuity_score": 0.88,
    "lstm_road_match_score": 0.92,
    "lstm_app_foreground_ratio": 0.95,
    "lstm_inference_latency_ms": 12.4
  },

  "if_score": {
    "if_anomaly_score": -0.15,
    "if_fraud_risk_score": 0.12,
    "if_is_anomalous": false,
    "if_inference_latency_ms": 6.8
  },

  "gbm_score": {
    "gbm_fraud_probability": 0.08,
    "gbm_fraud_risk_score": 0.08,
    "gbm_inference_latency_ms": 9.2
  },

  "composite_score": {
    "composite_claim_score": 0.78,
    "confidence_level": "high",
    "routing_decision": "auto_payout",
    "route_reason": "high_confidence_genuine (score: 0.78)",
    "composite_scores": {
      "lstm_raw": 0.87,
      "if_raw": 0.88,
      "gbm_raw": 0.92,
      "parametric_trigger": 0.9
    }
  },

  "payout_info": {
    "eligible": true,
    "estimated_payout_inr": 480.0,
    "processing_time_hours": 0.5
  },

  "inference_time_ms": 35.2,
  "timestamp": "2026-04-16T10:35:00Z"
}
```

#### b) `GET /api/ml/status`

**Purpose:** Check which models are loaded

**Response:**

```json
{
  "status": "operational|degraded|offline",
  "models": {
    "lstm": true|false,
    "isolation_forest": true|false,
    "gbm": true|false
  },
  "timestamp": "2026-04-16T10:35:00Z"
}
```

#### c) `POST /api/ml/score`

**Purpose:** Full feature-based scoring (production)

#### d) `POST /api/ml/composite`

**Purpose:** Fuse pre-computed model scores

---

## ML Output Format

### Composite Claim Score (0-1 scale)

```
Composite Score = (
  0.35 × LSTM PoW Confidence +
  0.30 × (1 - IF Fraud Risk) +
  0.25 × (1 - GBM Fraud Probability) +
  0.10 × Parametric Trigger Signal
)
```

### Routing Decision

| Score       | Decision        | Processing Time |
| ----------- | --------------- | --------------- |
| ≥ 0.75      | **auto_payout** | 30 sec          |
| 0.50 - 0.75 | **soft_verify** | 1-2 hours       |
| < 0.50      | **manual_flag** | 24-48 hours     |

---

## Flutter Integration

### Insurance Screen with ML (`insurance_screen_with_ml.dart`)

**Features:**

1. **Dynamic Claim Enrichment**: Each claim fetches ML predictions via `_enrichClaimWithMLScore()`
2. **ML Analytics Summary**: Dashboard showing:
   - Total auto-payout claims
   - Soft-verify claims
   - Manual-flag claims
   - Average composite score
3. **Per-Claim ML Visualization**:
   - Composite score progress bar (color-coded)
   - Routing decision badge
   - Individual model confidence scores (LSTM, Isolation Forest, GBM)
   - Inference latency

### Usage

Replace your existing insurance screen import:

```dart
// OLD:
// import 'package:figgy_app/screens/insurance_screen.dart';

// NEW:
import 'package:figgy_app/screens/insurance_screen_with_ml.dart';

// Update route:
InsuranceScreenWithML()  // Instead of InsuranceScreen()
```

### UI Components

#### 1. Active Policy Card

Shows current coverage tier, premium, and validity.

#### 2. ML Analytics Summary (Togglable)

Displays aggregated metrics across all claims:

- Icon button to toggle visibility
- Breakdown by routing decision
- Average claim score

#### 3. Enhanced Claim Card

For each claim:

- Base info: ID, status, loss, compensation
- ML Section (if data available):
  - Composite score bar (green/orange/red)
  - Routing decision badge
  - Individual model scores

---

## Integration Steps

### Step 1: Backend Setup

1. **Ensure ML models are in place:**

   ```
   sore/sore/asdfghjkl;ASDFGHJKL/models/
   ├── lstm/checkpoint.pt
   ├── isolation_forest/model.pkl
   └── gbm/model.pkl
   ```

2. **Install Python dependencies:**

   ```bash
   cd figgy_backend
   pip install torch scikit-learn xgboost  # If not already installed
   ```

3. **Verify Flask app registration:**
   - Check `app/__init__.py` has registered `ml_bp` (ALREADY DONE ✓)

4. **Start the backend:**
   ```bash
   python run.py
   ```

### Step 2: Frontend Setup

1. **Add the new Flutter screen:**

   ```
   Figgy-main/lib/screens/insurance_screen_with_ml.dart
   ```

2. **Update navigation in your main router:**

   ```dart
   // In your routes.dart or main app navigation:
   import 'package:figgy_app/screens/insurance_screen_with_ml.dart';

   // Use InsuranceScreenWithML() where needed
   ```

3. **Verify API base URL:**
   - Ensure `ApiBaseUrl.host` points to your backend (default: `localhost:5000`)

### Step 3: Testing

#### Quick Test (Mock Data - No Trained Models Needed)

```bash
# Test mock prediction endpoint
curl -X POST http://localhost:5000/api/ml/mock_prediction \
  -H "Content-Type: application/json" \
  -d '{
    "worker_id": "w_test123",
    "claim_id": "CLM-2026-04-16-TEST",
    "income_loss": 500,
    "claim_type": "heavy_rain"
  }'
```

**Expected Response:** Full ML scoring output (see above)

#### Check Model Status

```bash
curl http://localhost:5000/api/ml/status
```

**Expected Response:**

```json
{
  "status": "operational|degraded|offline",
  "models": {
    "lstm": true|false,
    "isolation_forest": true|false,
    "gbm": true|false
  }
}
```

#### Full E2E Flow

1. Open Flutter app
2. Navigate to Insurance tab
3. See claim history enriched with ML predictions
4. Toggle ML analytics via icon button
5. View per-claim ML breakdown

---

## Configuration

### Model Loading Path

Default: `sore/sore/asdfghjkl;ASDFGHJKL/models/`

Override in `ml_service.py`:

```python
loader = ModelLoader(model_dir="/custom/path/to/models")
```

### Feature Dimensions

- **LSTM**: 30 timesteps × 10 features
- **Isolation Forest**: 10 features
- **GBM**: 10 session-level features

See `MODEL_INPUT_OUTPUT_GUIDE.md` for feature names.

---

## Fallback Behavior

If models fail to load or timeout:

1. **LSTM Falls Back To:** `0.5 × motion_continuity + 0.3 × road_match + 0.2 × app_foreground`
2. **Isolation Forest Falls Back To:** Simple GPS displacement heuristic
3. **GBM Falls Back To:** `1 - loss_plausibility_score`

This ensures the system remains operational even if one or more models are unavailable.

---

## Performance Metrics

Typical inference latencies (per claim):

| Component        | Latency      |
| ---------------- | ------------ |
| LSTM             | 10-15 ms     |
| Isolation Forest | 5-8 ms       |
| GBM              | 8-12 ms      |
| Score Fusion     | 1-2 ms       |
| **Total**        | **25-40 ms** |

Database enrichment per claim: ~50-100 ms (includes HTTP roundtrip)

---

## Troubleshooting

### Issue: "Model not found" error

**Solution:** Verify model files exist in `sore/sore/asdfghjkl;ASDFGHJKL/models/`

### Issue: ML scores not appearing in Flutter app

**Solution:**

1. Check `/api/ml/status` endpoint returns `"status": "operational"`
2. Verify `ApiBaseUrl.host` is correct
3. Check Flutter logs for HTTP errors

### Issue: Very slow claims loading

**Solution:** Model inference running in-process. Consider:

- Running models in separate service
- Caching pre-computed scores
- Using model compression

---

## Next Steps

1. **Deploy models to production:**
   - Container: Package models with Flask app
   - Cloud: Use serverless GPU (AWS Lambda, Google Cloud Functions)
   - Optimization: Model quantization, ONNX export

2. **Enhance UI:**
   - Add model feature explanations
   - Show attention visualizations from LSTM
   - Add "Why?" drill-downs for each decision

3. **Monitor performance:**
   - Log inference times
   - Track routing decision distributions
   - A/B test composite formula weights

4. **Continuous improvement:**
   - Collect real claim feedback
   - Retrain models monthly
   - Adjust fusion weights based on actual payout outcomes

---

## Files Added/Modified

### New Files

- ✅ `figgy_backend/app/utils/ml_service.py` (ML model service)
- ✅ `figgy_backend/app/routes/ml_scoring.py` (ML API endpoints)
- ✅ `Figgy-main/lib/screens/insurance_screen_with_ml.dart` (Enhanced UI)

### Modified Files

- ✅ `figgy_backend/app/__init__.py` (Registered ML blueprint)

### Configuration

- ✅ No additional config files needed (uses defaults)

---

## Support

For questions or issues:

1. Check `sore/sore/asdfghjkl;ASDFGHJKL/MODEL_INPUT_OUTPUT_GUIDE.md`
2. Review `sore/sore/asdfghjkl;ASDFGHJKL/LAYER_INPUT_REQUIREMENTS.md`
3. Inspect logs in `figgy_backend/logs/` directory

---

**Last Updated:** April 16, 2026
**Status:** Ready for Integration ✓
