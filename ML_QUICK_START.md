# ML Integration Quick Start

## What Was Added

Your project now has **ML-powered claim scoring** integrated with the backend and insurance UI.

### 3 New Files

```
✓ figgy_backend/app/utils/ml_service.py
  └─ ML model loader & inference engine

✓ figgy_backend/app/routes/ml_scoring.py
  └─ API routes for model predictions

✓ Figgy-main/lib/screens/insurance_screen_with_ml.dart
  └─ Enhanced insurance page with ML visualization
```

### 1 Modified File

```
✓ figgy_backend/app/__init__.py
  └─ Registered ml_bp blueprint (already done)
```

---

## 5-Minute Setup

### Backend

```bash
cd figgy_backend

# Install ML dependencies
pip install torch scikit-learn xgboost

# Start server
python run.py
```

### Frontend

1. **Replace insurance screen import:**

   ```dart
   // In your app's main navigation or routes.dart
   import 'package:figgy_app/screens/insurance_screen_with_ml.dart';

   // Use it:
   InsuranceScreenWithML()
   ```

2. **Run the app:**
   ```bash
   cd Figgy-main
   flutter run
   ```

### Test It

```bash
# Test ML endpoint (no models needed - uses mock data)
curl -X POST http://localhost:5000/api/ml/mock_prediction \
  -H "Content-Type: application/json" \
  -d '{"worker_id":"w_test","claim_id":"CLM-001","income_loss":500,"claim_type":"heavy_rain"}'
```

**You should see:** Full ML scoring output with composite scores and routing decisions ✓

---

## What It Does

### Backend (`/api/ml/`)

| Endpoint                | Does What              |
| ----------------------- | ---------------------- |
| `GET /status`           | Check if models loaded |
| `POST /mock_prediction` | Generate test scores   |
| `POST /score`           | Full ML inference      |
| `POST /composite`       | Fuse model outputs     |

### Frontend (Insurance Page)

- **Shows claims** with AI predictions
- **Color-coded scores**: 🟢 Genuine (auto-payout) → 🟠 Review (soft-verify) → 🔴 Flagged (manual)
- **ML Analytics**: Summary of all claims' decisions
- **Per-claim breakdown**: LSTM/Isolation Forest/GBM scores

---

## How It Works

### Input Format

Your trained ML model processes:

```json
{
  "worker_id": "w_12345",
  "claim_type": "heavy_rain",
  "income_loss": 500,
  "feature_vector": {
    "gps_displacement_m": 245.3,
    "motion_continuity_score": 0.88,
    "road_match_score": 0.92,
    "rainfall_mm_per_hr": 25.5,
    "aqi_index_current": 285,
    ...45 more features
  }
}
```

### Output Format

```json
{
  "composite_claim_score": 0.78,        // 0-1 scale
  "confidence_level": "high",           // high|medium|low
  "routing_decision": "auto_payout",    // auto_payout|soft_verify|manual_flag
  "lstm_score": { ... },                // Model 1: LSTM PoW
  "if_score": { ... },                  // Model 2: Isolation Forest
  "gbm_score": { ... },                 // Model 3: GBM
  "payout_info": {
    "eligible": true,
    "estimated_payout_inr": 480,
    "processing_time_hours": 0.5
  }
}
```

### Score Calculation

```
COMPOSITE = (
  0.35 × LSTM Confidence +
  0.30 × (1 - IF Fraud Risk) +
  0.25 × (1 - GBM Fraud Prob) +
  0.10 × Parametric Trigger
)
```

**Decision:**

- Score ≥ 0.75 → ✅ Auto Payout (30 sec)
- Score 0.50-0.75 → ⏳ Soft Verify (1-2 hr)
- Score < 0.50 → 🚩 Manual Flag (24-48 hr)

---

## Without Trained Models?

**No problem!** The `/api/ml/mock_prediction` endpoint generates realistic test scores without any models loaded.

Perfect for:

- Frontend development
- UI testing
- Demo purposes
- Understanding the output format

```bash
# This works out of the box
curl -X POST http://localhost:5000/api/ml/mock_prediction \
  -H "Content-Type: application/json" \
  -d '{"worker_id":"w_123","claim_id":"CLM-001","income_loss":600,"claim_type":"curfew"}'
```

---

## With Your Trained Models

Place model files here:

```
sore/sore/asdfghjkl;ASDFGHJKL/models/
├── lstm/
│   └── checkpoint.pt       (PyTorch)
├── isolation_forest/
│   └── model.pkl           (scikit-learn)
└── gbm/
    └── model.pkl           (XGBoost)
```

Then `/api/ml/status` will show:

```json
{
  "status": "operational",
  "models": {
    "lstm": true,
    "isolation_forest": true,
    "gbm": true
  }
}
```

Any endpoints will use real models instead of fallbacks.

---

## Demo Flow

1. **Backend running:** `python figgy_backend/run.py`
2. **Flutter app open:** Insurance tab
3. **See claims** with ML predictions
4. **Toggle analytics** via icon button
5. **View breakdown**: Why each claim got its score

---

## Key Files to Know

| File                                                   | Purpose            |
| ------------------------------------------------------ | ------------------ |
| `figgy_backend/app/utils/ml_service.py`                | Core ML engine     |
| `figgy_backend/app/routes/ml_scoring.py`               | API endpoints      |
| `Figgy-main/lib/screens/insurance_screen_with_ml.dart` | UI with scores     |
| `MODEL_INPUT_OUTPUT_GUIDE.md`                          | Feature specs      |
| `ML_INTEGRATION_GUIDE.md`                              | Full documentation |

---

## Troubleshooting

### "ML scores not showing"

→ Check `/api/ml/status` endpoint

### "Models not found"

→ Place trained models in `sore/sore/asdfghjkl;ASDFGHJKL/models/`

### "Slow loading"

→ First load takes longer (model initialization). Use mock endpoint for testing.

### "API connection error"

→ Verify `ApiBaseUrl.host` matches your backend URL

---

## Next Steps

1. ✅ Test with mock data (no models needed)
2. ✅ Add your trained models when ready
3. ✅ Deploy backend with models to production
4. ✅ Monitor ML scoring performance

---

## Questions?

- See: `ML_INTEGRATION_GUIDE.md` (detailed documentation)
- Data format: `MODEL_INPUT_OUTPUT_GUIDE.md`
- Input specs: `LAYER_INPUT_REQUIREMENTS.md`

**Ready to go!** 🚀
