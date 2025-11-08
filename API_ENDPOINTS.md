# 📡 API Endpoints Documentation

## 🚀 Base URL
```
http://localhost:8000
```

---

## 📋 Available Endpoints

### **1. Health Check Endpoints**

#### `GET /`
**Description:** Root health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-08T03:00:00",
  "agents_loaded": 6
}
```

#### `GET /health`
**Description:** Detailed health check

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-08T03:00:00",
  "agents_loaded": 6
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### **2. File Upload Endpoint**

#### `POST /upload`
**Description:** Upload invoice/PO files to the server

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:** Files (CSV, PDF, PNG, JPG)

**Response:**
```json
{
  "status": "success",
  "files_uploaded": 2,
  "file_paths": [
    "data/temp/abc123.csv",
    "data/temp/def456.csv"
  ]
}
```

**Example (Python):**
```python
import requests

files = [
    ('files', open('invoices.csv', 'rb')),
    ('files', open('purchase_orders.csv', 'rb'))
]

response = requests.post('http://localhost:8000/upload', files=files)
print(response.json())
```

**Example (cURL):**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "files=@invoices.csv" \
  -F "files=@purchase_orders.csv"
```

---

### **3. Reconciliation Endpoints**

#### `POST /reconcile`
**Description:** Main reconciliation endpoint - runs all 6 agents synchronously

**Request Body:**
```json
{
  "file_paths": [
    "data/invoices/invoices.csv",
    "data/po_repository/purchase_orders.csv"
  ],
  "user_id": "user_001",
  "session_id": "session_20251108_030000"
}
```

**Response:**
```json
{
  "status": "complete",
  "session_id": "session_20251108_030000",
  "runtime_seconds": 45.2,
  "extracted_df": {...},
  "match_report": {
    "total_items": 71,
    "perfect_matches": 45,
    "mismatched_items": 20,
    "missing_po_items": 6,
    "avg_risk_score": 0.35,
    "high_risk_items": 5,
    "alerts": [
      "Invoice #INV-00001 has quantity 31 but PO shows 60 → Difference: -29 units"
    ]
  },
  "validation_result": {
    "points_earned": 30,
    "recommendations": [
      "Review quantity discrepancies with vendor"
    ]
  },
  "audit_result": {
    "blockchain_tx_hash": "0x1234567890abcdef",
    "timestamp": "2025-11-08T03:00:00"
  },
  "sustainability_result": {
    "vendor_scores": [
      {
        "vendor_name": "Bryant-Lopez",
        "sustainability_score": 7.5,
        "eco_badges": ["Green Certified"]
      }
    ]
  }
}
```

**Example (Python):**
```python
import requests

payload = {
    "file_paths": [
        "data/invoices/invoices.csv"
    ],
    "user_id": "user_123",
    "session_id": "session_001"
}

response = requests.post('http://localhost:8000/reconcile', json=payload)
result = response.json()

print(f"Total Items: {result['match_report']['total_items']}")
print(f"Mismatches: {result['match_report']['mismatched_items']}")
print(f"Points Earned: {result['validation_result']['points_earned']}")
```

**Example (cURL):**
```bash
curl -X POST "http://localhost:8000/reconcile" \
  -H "Content-Type: application/json" \
  -d '{
    "file_paths": ["data/invoices/invoices.csv"],
    "user_id": "user_001"
  }'
```

---

#### `POST /reconcile-async`
**Description:** Async reconciliation - returns immediately, processes in background

**Request Body:**
```json
{
  "file_paths": ["data/invoices/invoices.csv"],
  "user_id": "user_001"
}
```

**Response:**
```json
{
  "status": "processing",
  "session_id": "session_abc123",
  "message": "Reconciliation started. Check status with /status/{session_id}"
}
```

**Example (Python):**
```python
import requests

payload = {
    "file_paths": ["data/invoices/invoices.csv"],
    "user_id": "user_123"
}

response = requests.post('http://localhost:8000/reconcile-async', json=payload)
session_id = response.json()['session_id']
print(f"Session ID: {session_id}")
```

---

### **4. Risk Prediction Endpoint**

#### `GET /predict/{invoice_number}`
**Description:** Predict risk score for a specific invoice

**Parameters:**
- `invoice_number` (path): Invoice number to predict

**Response:**
```json
{
  "invoice_number": "INV-00001",
  "risk_score": 0.45,
  "risk_level": "medium_risk",
  "recommendation": "Review quantity discrepancy with vendor"
}
```

**Example (Python):**
```python
import requests

response = requests.get('http://localhost:8000/predict/INV-00001')
risk_data = response.json()

print(f"Risk Score: {risk_data['risk_score']}")
print(f"Risk Level: {risk_data['risk_level']}")
```

**Example (cURL):**
```bash
curl http://localhost:8000/predict/INV-00001
```

---

### **5. Audit Trail Endpoint**

#### `GET /audit/{session_id}`
**Description:** Get audit trail for a reconciliation session

**Parameters:**
- `session_id` (path): Session ID from reconciliation

**Response:**
```json
{
  "session_id": "session_20251108_030000",
  "blockchain_tx_hash": "0x1234567890abcdef",
  "audit_log": {
    "timestamp": "2025-11-08T03:00:00",
    "total_items": 71,
    "status": "completed",
    "agents_executed": [
      "extraction",
      "retrieval",
      "matching",
      "validation",
      "audit",
      "extension"
    ]
  }
}
```

**Example (Python):**
```python
import requests

session_id = "session_20251108_030000"
response = requests.get(f'http://localhost:8000/audit/{session_id}')
audit = response.json()

print(f"Blockchain Hash: {audit['blockchain_tx_hash']}")
```

**Example (cURL):**
```bash
curl http://localhost:8000/audit/session_20251108_030000
```

---

### **6. Gamification Endpoints**

#### `GET /score/{user_id}`
**Description:** Get user's gamification score and leaderboard rank

**Parameters:**
- `user_id` (path): User identifier

**Response:**
```json
{
  "user_id": "user_001",
  "total_score": 450,
  "rank": 3
}
```

**Example (Python):**
```python
import requests

response = requests.get('http://localhost:8000/score/user_001')
score_data = response.json()

print(f"Total Score: {score_data['total_score']}")
print(f"Rank: #{score_data['rank']}")
```

**Example (cURL):**
```bash
curl http://localhost:8000/score/user_001
```

---

#### `GET /leaderboard?top_n=10`
**Description:** Get top N users from leaderboard

**Query Parameters:**
- `top_n` (optional): Number of top users to return (default: 10)

**Response:**
```json
{
  "leaderboard": [
    {
      "rank": 1,
      "user_id": "user_005",
      "score": 1200
    },
    {
      "rank": 2,
      "user_id": "user_003",
      "score": 850
    },
    {
      "rank": 3,
      "user_id": "user_001",
      "score": 450
    }
  ],
  "total_users": 25
}
```

**Example (Python):**
```python
import requests

response = requests.get('http://localhost:8000/leaderboard?top_n=5')
leaderboard = response.json()

for entry in leaderboard['leaderboard']:
    print(f"#{entry['rank']}: {entry['user_id']} - {entry['score']} points")
```

**Example (cURL):**
```bash
curl "http://localhost:8000/leaderboard?top_n=5"
```

---

### **7. Sustainability Endpoint**

#### `GET /sustainability/{vendor_name}`
**Description:** Get sustainability score for a vendor

**Parameters:**
- `vendor_name` (path): Vendor name

**Response:**
```json
{
  "vendor_name": "Bryant-Lopez",
  "sustainability_score": 7.5,
  "eco_badges": ["Green Certified", "Carbon Neutral"],
  "recommendations": [
    "Excellent sustainability practices",
    "Recommended for green procurement"
  ]
}
```

**Example (Python):**
```python
import requests

vendor = "Bryant-Lopez"
response = requests.get(f'http://localhost:8000/sustainability/{vendor}')
sustainability = response.json()

print(f"Vendor: {sustainability['vendor_name']}")
print(f"Score: {sustainability['sustainability_score']}/10")
print(f"Badges: {', '.join(sustainability['eco_badges'])}")
```

**Example (cURL):**
```bash
curl http://localhost:8000/sustainability/Bryant-Lopez
```

---

## 🚀 How to Start the API Server

### **Method 1: Direct Python**
```bash
python api.py
```

### **Method 2: Uvicorn**
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

**Output:**
```
======================================================================
INVOICE-PO RECONCILIATION API SERVER
======================================================================
Starting server on 0.0.0.0:8000
======================================================================

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## 📖 Interactive API Documentation

Once the server is running, visit:

### **Swagger UI (Recommended)**
```
http://localhost:8000/docs
```

### **ReDoc**
```
http://localhost:8000/redoc
```

These provide:
- ✅ Interactive API testing
- ✅ Request/response examples
- ✅ Schema documentation
- ✅ Try-it-out functionality

---

## 🔄 Complete Workflow Example

### **Step 1: Upload Files**
```python
import requests

# Upload files
files = [
    ('files', open('invoices.csv', 'rb')),
    ('files', open('purchase_orders.csv', 'rb'))
]
upload_response = requests.post('http://localhost:8000/upload', files=files)
file_paths = upload_response.json()['file_paths']
```

### **Step 2: Run Reconciliation**
```python
# Reconcile
reconcile_payload = {
    "file_paths": file_paths,
    "user_id": "user_123"
}
reconcile_response = requests.post(
    'http://localhost:8000/reconcile',
    json=reconcile_payload
)
result = reconcile_response.json()
session_id = result['session_id']
```

### **Step 3: Get Results**
```python
# Check audit trail
audit_response = requests.get(f'http://localhost:8000/audit/{session_id}')
audit = audit_response.json()

# Check user score
score_response = requests.get('http://localhost:8000/score/user_123')
score = score_response.json()

# Check leaderboard
leaderboard_response = requests.get('http://localhost:8000/leaderboard')
leaderboard = leaderboard_response.json()

print(f"Total Items: {result['match_report']['total_items']}")
print(f"Mismatches: {result['match_report']['mismatched_items']}")
print(f"Points Earned: {result['validation_result']['points_earned']}")
print(f"Your Score: {score['total_score']}")
print(f"Your Rank: #{score['rank']}")
```

---

## 🛠️ Error Handling

All endpoints return standard HTTP status codes:

- **200**: Success
- **400**: Bad Request (invalid input)
- **404**: Not Found
- **500**: Internal Server Error

**Error Response Format:**
```json
{
  "detail": "Error message here"
}
```

**Example:**
```python
try:
    response = requests.post('http://localhost:8000/reconcile', json=payload)
    response.raise_for_status()
    result = response.json()
except requests.exceptions.HTTPError as e:
    print(f"Error: {e.response.json()['detail']}")
```

---

## 📊 Summary

**Total Endpoints:** 10

1. ✅ `GET /` - Health check
2. ✅ `GET /health` - Detailed health
3. ✅ `POST /upload` - Upload files
4. ✅ `POST /reconcile` - Sync reconciliation
5. ✅ `POST /reconcile-async` - Async reconciliation
6. ✅ `GET /predict/{invoice_number}` - Risk prediction
7. ✅ `GET /audit/{session_id}` - Audit trail
8. ✅ `GET /score/{user_id}` - User score
9. ✅ `GET /leaderboard` - Leaderboard
10. ✅ `GET /sustainability/{vendor_name}` - Sustainability score

**All endpoints are fully functional and ready to use!** 🎉
