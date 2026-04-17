# ML Integration - Testing Guide with Sample Data

## 🎯 Goal

See the ML scoring components in action with realistic test data

## 📋 Prerequisites

- ✅ Flutter app running on Insurance tab
- ✅ Backend running on `http://localhost:5000`

---

## 🚀 3 Ways to Test

### **METHOD 1: Test ML Endpoint Only (No Database Setup)**

**Fastest way to verify ML is working!**

```bash
# Terminal 1: Start backend
cd d:\POOO-MODEL\figgy_backend
python run.py
```

```bash
# Terminal 2: Run test script (no database needed)
cd d:\POOO-MODEL\figgy_backend
python test_ml_with_data.py
```

**Expected Output:**

```
============================================================
Checking ML Model Status
============================================================

Status: degraded
LSTM Model: False
Isolation Forest: False
GBM Model: False

✅ No models loaded, using mock predictions
============================================================
Testing ML Prediction Endpoint
============================================================

Status: 200
✅ ML Prediction Success!

Composite Score: 0.78
Routing Decision: auto_payout
LSTM Confidence: 0.87
IF Fraud Risk: 0.12
GBM Fraud Prob: 0.08
```

✅ **This confirms ML endpoint is working!**

---

### **METHOD 2: Seed Database with Test Claims (Full Test)**

**See actual claims with ML scores in the app!**

#### Step 1: Start Backend

```bash
cd d:\POOO-MODEL\figgy_backend
python run.py
```

#### Step 2: Seed Database with Test Data

```bash
# In a new terminal
cd d:\POOO-MODEL\figgy_backend
python seed_test_data.py
```

**Output:**

```
======================================================================
SEEDING TEST CLAIMS TO DATABASE
======================================================================

Adding 4 test claims for worker: w_demo_worker

1. Adding CLM-2026-04-17-A001
   Type: heavy_rain
   Status: Approved
   Loss: ₹600 → Payout: ₹480
   ✅ Saved

2. Adding CLM-2026-04-17-A002
   Type: curfew
   Status: Verifying
   Loss: ₹500 → Payout: ₹0
   ✅ Saved

3. Adding CLM-2026-04-17-A003
   Type: flood
   Status: Rejected
   Loss: ₹300 → Payout: ₹0
   ✅ Saved

4. Adding CLM-2026-04-17-A004
   Type: heavy_rain
   Status: Approved
   Loss: ₹450 → Payout: ₹360
   ✅ Saved

======================================================================
✅ DATABASE SEEDING COMPLETE
======================================================================
```

#### Step 3: Make Sure Flutter App Has Correct Worker ID

In Flutter app, check SharedPreferences or set worker_id to `w_demo_worker`:

```dart
// In your app startup or profile screen
SharedPreferences prefs = await SharedPreferences.getInstance();
await prefs.setString('worker_id', 'w_demo_worker');
```

#### Step 4: Refresh Insurance Tab

1. Open Flutter app
2. Go to **Insurance tab** (🛡️)
3. Pull down to refresh or restart the app
4. **You should now see 4 test claims!**

---

### **METHOD 3: Manual API Testing (Advanced)**

**Test individual components directly**

#### Test ML Mock Prediction

```bash
curl -X POST http://localhost:5000/api/ml/mock_prediction \
  -H "Content-Type: application/json" \
  -d {
    "worker_id": "w_demo_worker",
    "claim_id": "CLM-2026-04-17-TEST",
    "income_loss": 600,
    "claim_type": "heavy_rain"
  }
```

**Expected Response:**

```json
{
  "composite_claim_score": 0.78,
  "confidence_level": "high",
  "routing_decision": "auto_payout",
  "lstm_score": {
    "lstm_pow_confidence": 0.87
  },
  "if_score": {
    "if_fraud_risk_score": 0.12
  },
  "gbm_score": {
    "gbm_fraud_probability": 0.08
  }
}
```

#### Test Claims List

```bash
curl http://localhost:5000/api/claim/list/w_demo_worker
```

**Expected Response:**

```json
{
  "worker_id": "w_demo_worker",
  "total_claims": 4,
  "claims": [
    {
      "claim_id": "CLM-2026-04-17-A001",
      "status": "Approved",
      "estimated_loss": 600,
      "compensation": 480
    },
    ...
  ]
}
```

#### Test ML Status

```bash
curl http://localhost:5000/api/ml/status
```

---

## 📊 What You Should See in Flutter

### **When ML Data is Present:**

```
┌─────────────────────────────────────────┐
│ My Insurance              [📊 Analytics] │
├─────────────────────────────────────────┤
│                                         │
│ 🟠 Smart Shield                         │
│ Coverage up to ₹500 per disruption      │
│ Premium: ₹20/week                       │
│ Valid Until: Apr 20, 2026               │
│                                         │
├─────────────────────────────────────────┤
│ 📈 ML Scoring Analysis                  │ ← NEW
│ ✅ Auto Payout: 2    (Green boxes)      │
│ ⏳ Soft Verify: 1    (Orange boxes)     │
│ 🚩 Manual Flag: 1    (Red boxes)        │
│ Avg Score: 65%                          │
│                                         │
├─────────────────────────────────────────┤
│ Claim History             (4 claims)    │
├─────────────────────────────────────────┤
│                                         │
│ #CLM-2026-04-17-A001  [✅ Approved]     │
│ Loss: ₹600  →  Compensation: ₹480      │
│                                         │
│ 🤖 ML Analysis                          │ ← NEW
│ Composite Score: ████████░░ 78%         │ ← Green bar
│ AUTO PAYOUT / HIGH                      │ ← Green badge
│ [LSTM 87%] [IF 88%] [GBM 92%]           │ ← Model scores
│                                         │
│ ─────────────────────────────────────  │
│                                         │
│ #CLM-2026-04-17-A002  [⏳ Verifying]    │
│ Loss: ₹500  →  Compensation: ₹0        │
│                                         │
│ 🤖 ML Analysis                          │
│ Composite Score: ██████░░░░ 58%         │ ← Orange bar
│ SOFT VERIFY / MEDIUM                    │ ← Orange badge
│ [LSTM 72%] [IF 65%] [GBM 70%]           │
│                                         │
│ ─────────────────────────────────────  │
│                                         │
│ More claims...                          │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🔍 Sample Test Data Breakdown

### **Claim 1: HIGH CONFIDENCE (Auto-Payout)**

```json
{
  "claim_id": "CLM-2026-04-17-A001",
  "claim_type": "heavy_rain",
  "estimated_loss": 600,
  "status": "Approved",
  "features": {
    "gps_displacement": 150, // Low = stayed home
    "motion_continuity": 0.92, // High = consistent
    "rainfall": 35.5, // Very high = genuine
    "loss_plausibility": 0.94 // Very plausible
  },
  "expected_ml_score": "~0.85", // High confidence
  "expected_routing": "auto_payout" // Quick approval
}
```

### **Claim 2: MEDIUM CONFIDENCE (Soft Verify)**

```json
{
  "claim_id": "CLM-2026-04-17-A002",
  "claim_type": "curfew",
  "estimated_loss": 500,
  "status": "Verifying",
  "features": {
    "gps_displacement": 450, // Medium = some movement
    "motion_continuity": 0.65, // Medium = somewhat consistent
    "delivery_attempts": 2, // Some activity
    "loss_plausibility": 0.68 // Plausible but question
  },
  "expected_ml_score": "~0.58", // Medium confidence
  "expected_routing": "soft_verify" // Needs 1-2 hr review
}
```

### **Claim 3: LOW CONFIDENCE (Manual Flag)**

```json
{
  "claim_id": "CLM-2026-04-17-A003",
  "claim_type": "flood",
  "estimated_loss": 300,
  "status": "Rejected",
  "features": {
    "gps_displacement": 2500, // Very high = moving around
    "motion_continuity": 0.15, // Very low = erratic
    "delivery_attempts": 12, // High = actively working
    "loss_plausibility": 0.25 // Implausible claim
  },
  "expected_ml_score": "~0.35", // Low confidence
  "expected_routing": "manual_flag" // 24-48 hr manual review
}
```

---

## ✅ Verification Checklist

- [ ] Backend running (`python run.py`)
- [ ] ML endpoint responds to `/api/ml/status`
- [ ] Mock predictions work (`/api/ml/mock_prediction`)
- [ ] Test data seeded to database (`python seed_test_data.py`)
- [ ] Flutter app updated with `InsuranceScreenWithML`
- [ ] Insurance tab shows claims with ML scores
- [ ] Composite score bars are color-coded (green/orange/red)
- [ ] Routing badges show (AUTO PAYOUT / SOFT VERIFY / MANUAL FLAG)
- [ ] Individual model scores shown (LSTM / IF / GBM percentages)

---

## 🐛 Troubleshooting

### **No claims showing in app**

1. Check worker_id matches:

   ```bash
   # Terminal
   curl http://localhost:5000/api/claim/list/w_demo_worker
   ```

2. Verify SharedPreferences has correct worker_id:

   ```dart
   // In app
   final prefs = await SharedPreferences.getInstance();
   print(prefs.getString('worker_id'));  // Should print: w_demo_worker
   ```

3. Refresh app or hot reload

### **"Connection refused" error**

```bash
# Make sure backend is running
cd figgy_backend
python run.py
```

### **ML scores not showing (but claims show)**

1. Check `/api/ml/status` - should return response
2. Check Flutter logs for HTTP errors
3. Verify API base URL in config

---

## 🎬 Demo Video Flow

1. **Start Backend:**

   ```bash
   python figgy_backend/run.py
   ```

2. **Seed Data:**

   ```bash
   python figgy_backend/seed_test_data.py
   ```

3. **Open App & Navigate:**
   - Launch Flutter app
   - Tap 🛡️ Insurance tab
   - See 4 claims with ML scores!

4. **Interactive Testing:**
   - Tap analytics toggle 📊 to show/hide dashboard
   - Scroll through claims
   - Observe color-coded score bars
   - Check model confidence values

---

## 📚 Sample Output Files

After running tests, check:

- ML endpoint response (JSON)
- Database logs
- Flutter console for API calls

---

**Now you're ready to test!** 🚀 Pick your preferred method above and let me know if you hit any issues!
