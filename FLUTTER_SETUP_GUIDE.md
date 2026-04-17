# Flutter Setup - View Test Claims with ML Scores

## 🎯 Current Status

✅ **Backend:** 5 static test claims loaded into memory  
✅ **ML Endpoint:** Working (mock predictions)  
❌ **Flutter:** Needs to use correct worker_id

---

## 📱 Setup Flutter App for Test Data

### **Step 1: Set Worker ID to Demo Account**

Add this initialization code to your main.dart or app startup:

```dart
import 'package:shared_preferences/shared_preferences.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Set demo worker for testing
  final prefs = await SharedPreferences.getInstance();
  await prefs.setString('worker_id', 'w_demo_worker');

  runApp(const MyApp());
}
```

**OR** - Set it directly in the Insurance Screen init:

```dart
@override
void initState() {
  super.initState();
  _setDemoWorkerAndLoad();
}

Future<void> _setDemoWorkerAndLoad() async {
  final prefs = await SharedPreferences.getInstance();
  await prefs.setString('worker_id', 'w_demo_worker');
  _loadWorkerData();
}
```

---

### **Step 2: Refresh Flutter App**

**Option A - Hot Reload (Fastest):**

```
In Flutter terminal: press 'r'
```

**Option B - Manual Refresh:**

1. Stop the app (Ctrl+C in terminal)
2. Run again: `flutter run`

---

### **Step 3: Navigate to Insurance Tab**

1. Open the Flutter app
2. Tap the **Insurance** tab (🛡️ icon at bottom)
3. You should now see:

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
│ ✅ Auto Payout: 2    (Green)            │
│ ⏳ Soft Verify: 2    (Orange)           │
│ 🚩 Manual Flag: 1    (Red)              │
│ Avg Score: 62%                          │
│                                         │
├─────────────────────────────────────────┤
│ Claim History             (5 claims)    │
├─────────────────────────────────────────┤
│                                         │
│ #CLM-2026-04-17-A005 [⏳ Verifying]    │
│ Loss: ₹550  →  Compensation: ₹0        │
│ 🤖 ML Analysis                          │
│ Score: ███████░░░ 62%   [SOFT_VERIFY]  │
│ [LSTM 68%] [IF 68%] [GBM 62%]           │
│                                         │
│ #CLM-2026-04-17-A004 [✅ Approved]     │
│ Loss: ₹450  →  Compensation: ₹360      │
│ 🤖 ML Analysis                          │
│ Score: ████████░░ 82%   [AUTO_PAYOUT]   │
│ [LSTM 85%] [IF 85%] [GBM 88%]           │
│                                         │
│ ... more claims ...                     │
│                                         │
└─────────────────────────────────────────┘
```

---

## 📊 Test Data Breakdown

| ID   | Type         | Status       | Loss | ML Score | Routing        |
| ---- | ------------ | ------------ | ---- | -------- | -------------- |
| A001 | Heavy Rain   | ✅ Approved  | ₹600 | 87%      | 🟢 AUTO_PAYOUT |
| A002 | Curfew       | ⏳ Verifying | ₹500 | 58%      | 🟠 SOFT_VERIFY |
| A003 | Flood        | ❌ Rejected  | ₹800 | 38%      | 🔴 MANUAL_FLAG |
| A004 | Extreme Heat | ✅ Approved  | ₹450 | 82%      | 🟢 AUTO_PAYOUT |
| A005 | Heavy Rain   | ⏳ Verifying | ₹550 | 62%      | 🟠 SOFT_VERIFY |

---

## 🔍 How It Works

### **Backend Flow:**

1. Flask starts → Loads 5 static claims into `memory_claims` list
2. Each claim includes pre-computed ML scores for demo
3. API `/api/claim/list/w_demo_worker` returns all claims

### **Flutter Flow:**

1. App initializes with `worker_id = "w_demo_worker"`
2. Insurance Screen fetches: `GET /api/claim/list/w_demo_worker`
3. Gets 5 claims back → Displays with ML analytics
4. Shows composite score bars, routing badges, model percentages

### **ML Data Included:**

Each claim includes:

- `composite_claim_score`: Fused ML score (0-1)
- `routing_decision`: auto_payout | soft_verify | manual_flag
- `lstm_pow_confidence`: Proof-of-Work confidence (%)
- `if_fraud_risk_score`: Isolation Forest fraud risk (%)
- `gbm_fraud_probability`: GBM fraud probability (%)

---

## 🔧 Backend Status

```bash
✅ Flask running on http://localhost:5000
✅ Data loaded into memory_claims (5 claims)
✅ ML status endpoint: /api/ml/status
✅ Claims list endpoint: /api/claim/list/{worker_id}
✅ ML mock prediction: /api/ml/mock_prediction
```

---

## ✅ Verification Checklist

- [ ] Set `worker_id = "w_demo_worker"` in app
- [ ] Backend is running (`python run.py`)
- [ ] Insurance Screen shows "5 claims" (not "0 claims")
- [ ] Each claim displays a colored bar (green/orange/red)
- [ ] ML Analytics section shows: 2 Auto Payout, 2 Soft Verify, 1 Manual Flag
- [ ] Tapping claims shows individual model scores (LSTM, IF, GBM)

---

## 🚀 Quick Start Commands

**Terminal 1 - Start Backend:**

```bash
cd d:\POOO-MODEL\figgy_backend
python run.py
```

**Terminal 2 - Run Flutter:**

```bash
cd d:\POOO-MODEL\Figgy-main
flutter run
```

Then:

1. Ensure `worker_id` is set to `w_demo_worker`
2. Hot reload (press `r`)
3. Go to Insurance tab
4. See 5 claims with ML scores! 🎉

---

## 🐛 Troubleshooting

**Problem: Still showing "0 claims"**

- [ ] Check `worker_id` is "w_demo_worker" (not "GS-OVVSRL" or others)
- [ ] Check API response: `curl http://localhost:5000/api/claim/list/w_demo_worker`
- [ ] Try hot reload or full app restart

**Problem: ML scores not showing**

- [ ] Check `/api/ml/status` endpoint returns 200
- [ ] Check `ml_scores` field is in claim object
- [ ] Make sure backend is running fresh (has static data loaded)

**Problem: Backend shows "0 claims" when tested**

- [ ] Restart backend: `taskkill /F /IM python.exe` then `python run.py`
- [ ] Check logs for "✅ Loaded X static test claims"

---

Done! Once you set `worker_id = "w_demo_worker"` and refresh Flutter, you'll see all 5 claims with full ML scoring! 🎯
