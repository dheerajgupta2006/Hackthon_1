# 🏗️ System Architecture

## Overview

The Invoice-PO Reconciliation Agent is a **6-agent enterprise system** built with LangGraph orchestration, featuring parallel processing, blockchain audit trails, and sustainability scoring.

---

## 🎯 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INTERACTION LAYER                        │
│  Streamlit Dashboard | FastAPI REST API | Python SDK             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  LANGGRAPH ORCHESTRATOR                          │
│  Sequential: Extract → Retrieve → Match → Validate              │
│  Parallel: Audit + Extension                                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      6-AGENT SYSTEM                              │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   AGENT 1    │  │   AGENT 2    │  │   AGENT 3    │         │
│  │  Extraction  │→ │  Retrieval   │→ │   Matching   │         │
│  │ OCR + Gemini │  │  RAG + FAISS │  │ Pandas + ML  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                              ↓                                   │
│                    ┌──────────────┐                             │
│                    │   AGENT 4    │                             │
│                    │  Validation  │                             │
│                    │ Gamification │                             │
│                    └──────────────┘                             │
│                         ↓     ↓                                 │
│              ┌──────────┘     └──────────┐                     │
│              ↓                            ↓                     │
│    ┌──────────────┐              ┌──────────────┐             │
│    │   AGENT 5    │              │   AGENT 6    │             │
│    │    Audit     │              │  Extension   │             │
│    │  Blockchain  │              │Sustainability│             │
│    └──────────────┘              └──────────────┘             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    PERSISTENCE LAYER                             │
│  SQLite | Redis | Chroma | FAISS | Blockchain                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 Agent Details

### Agent 1: Extraction Agent
**Purpose**: Extract structured data from unstructured documents

**Technology Stack**:
- Tesseract OCR for text extraction
- Google Gemini 1.5 Flash for refinement
- LayoutLMv3 (optional) for document understanding
- pdf2image for PDF processing

**Input**: 
- PDF files
- Image files (PNG, JPG, JPEG)
- Voice commands (future)
- Gmail attachments (future)

**Output**: 
- Pandas DataFrame with 9 required columns:
  - `Invoice_Number`, `PO_Number`, `Product_ID`
  - `Quantity_Inv`, `Quantity_PO`
  - `Price_Inv`, `Price_PO`
  - `Line_Total_Inv`, `Line_Total_PO`

**Key Features**:
- Multi-format support
- Regex-based parsing
- AI refinement with Gemini
- Strict schema validation

---

### Agent 2: Retrieval Agent
**Purpose**: Retrieve matching PO data using RAG

**Technology Stack**:
- Sentence Transformers (all-MiniLM-L6-v2)
- Chroma vector database
- FAISS for similarity search
- TTL caching (5 minutes)

**Input**: 
- Extracted invoice data
- PO number + Product ID

**Output**: 
- Enriched DataFrame with PO data
- Similarity scores
- Vendor information

**Key Features**:
- Semantic search
- Top-K retrieval (default K=3)
- Automatic indexing
- Query caching

**Vector Store Schema**:
```python
{
  "documents": ["PO Number: X Product: Y Vendor: Z..."],
  "metadatas": [{"PO_Number": "X", "Product_ID": "Y", ...}],
  "ids": ["po_0", "po_1", ...]
}
```

---

### Agent 3: Matching Agent
**Purpose**: Compare invoice vs PO and detect discrepancies

**Technology Stack**:
- Pandas for data manipulation
- scikit-learn LogisticRegression for risk scoring
- StandardScaler for feature normalization

**Input**: 
- Enriched DataFrame from Agent 2

**Output**: 
- Analyzed DataFrame with:
  - Difference calculations
  - Mismatch flags
  - Risk scores (0.0-1.0)
  - Risk levels (low/medium/high)
- Match report with natural language alerts

**Comparison Logic**:
```python
# Calculate differences
Quantity_Diff = Quantity_Inv - Quantity_PO
Price_Diff = Price_Inv - Price_PO
Total_Diff = Line_Total_Inv - Line_Total_PO

# Calculate percentage differences
Quantity_Diff_Pct = (Quantity_Diff / Quantity_PO) * 100

# Flag mismatches (1% tolerance)
Has_Mismatch = abs(Diff_Pct) > 1.0
```

**ML Risk Model**:
- Features: [qty_diff_pct, price_diff_pct, total_diff_pct, missing_po]
- Algorithm: Logistic Regression
- Output: Risk probability (0.0-1.0)

---

### Agent 4: Validation & Interaction Agent
**Purpose**: Gamification and user interaction

**Technology Stack**:
- Redis for leaderboard
- Google Gemini for clarification prompts
- Session management

**Input**: 
- Analyzed DataFrame from Agent 3
- Match report

**Output**: 
- Points earned
- Leaderboard position
- Clarification prompts
- AI recommendations

**Points System**:
```python
if mismatches == 0:
    points = 100 * total_items
else:
    points = 30 * total_items

if avg_risk_score < 0.3:
    points += 50  # Low risk bonus
```

**Redis Schema**:
```
leaderboard (sorted set):
  user_001 → 1500
  user_002 → 1200
  ...

session:{session_id} (hash):
  user_id, points_earned, total_score, timestamp
```

---

### Agent 5: Audit & Ethics Agent
**Purpose**: Blockchain audit trail and bias detection

**Technology Stack**:
- Web3.py for blockchain interaction
- Ganache for local blockchain
- AIF360 for bias detection
- SHA-256 for data hashing

**Input**: 
- Final analyzed DataFrame
- Match report
- Validation result

**Output**: 
- Audit log with data hash
- Blockchain transaction hash
- Bias analysis report
- Compliance status

**Audit Log Structure**:
```json
{
  "timestamp": "2025-01-15T10:30:00",
  "total_items_processed": 10,
  "perfect_matches": 8,
  "mismatches": 2,
  "data_hash": "a3f5c8...",
  "workflow_version": "1.0.0"
}
```

**Bias Detection**:
- Analyzes vendor-based pricing disparities
- Calculates coefficient of variation
- Checks mismatch rate variance
- Flags bias if score > 0.3

---

### Agent 6: Extension Agent
**Purpose**: Sustainability scoring and recommendations

**Technology Stack**:
- Green vendor database (CSV)
- Google Gemini for insights
- RAG on sustainability data

**Input**: 
- Analyzed DataFrame with vendor info

**Output**: 
- Sustainability analysis
- Vendor scores (0-10)
- Eco-badges (Platinum/Gold/Silver/Bronze/Basic)
- AI-powered recommendations

**Green Vendor Schema**:
```csv
vendor_name, sustainability_score, carbon_neutral, renewable_energy,
eco_certifications, recycled_materials_pct, waste_reduction_pct
```

**Eco Badge Thresholds**:
- 🟢 PLATINUM: 9.0+
- 🟢 GOLD: 8.0-8.9
- 🟡 SILVER: 7.0-7.9
- 🟡 BRONZE: 6.0-6.9
- 🔴 BASIC: <6.0

---

## 🔄 Workflow Execution

### Sequential Flow (Agents 1-4)
```python
state = {
    'file_paths': [...],
    'user_id': 'user_001',
    'session_id': 'session_xyz'
}

# Agent 1
state['extracted_df'] = agent1.process(state['file_paths'])

# Agent 2
state['enriched_df'] = agent2.process(state['extracted_df'])

# Agent 3
state['analyzed_df'], state['match_report'] = agent3.process(state['enriched_df'])

# Agent 4
state['validation_result'] = agent4.process(
    state['analyzed_df'],
    state['match_report'],
    state['user_id'],
    state['session_id']
)
```

### Parallel Flow (Agents 5-6)
```python
# Run concurrently
import asyncio

audit_task = asyncio.create_task(
    agent5.process(state['analyzed_df'], state['match_report'], state['validation_result'])
)

sustainability_task = asyncio.create_task(
    agent6.process(state['analyzed_df'])
)

state['audit_result'], state['sustainability_result'] = await asyncio.gather(
    audit_task, sustainability_task
)
```

---

## 💾 Data Flow

### 1. Input Stage
```
User uploads → Temp storage → File paths list
```

### 2. Extraction Stage
```
PDF/Image → OCR → Text → Regex parsing → Gemini refinement → DataFrame
```

### 3. Retrieval Stage
```
DataFrame → Query generation → Vector search → PO matching → Enriched DataFrame
```

### 4. Matching Stage
```
Enriched DF → Field comparison → Mismatch detection → Risk scoring → Analyzed DF + Report
```

### 5. Validation Stage
```
Report → Points calculation → Redis update → Prompts generation → Validation result
```

### 6. Parallel Stage
```
Analyzed DF → [Audit logging + Bias check] || [Sustainability scoring]
```

### 7. Output Stage
```
All results → JSON response → Dashboard visualization
```

---

## 🗄️ Database Schema

### SQLite (Sessions)
```sql
CREATE TABLE sessions (
    session_id TEXT PRIMARY KEY,
    user_id TEXT,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    status TEXT,
    total_items INTEGER,
    mismatches INTEGER,
    points_earned INTEGER
);
```

### Redis (Leaderboard)
```
ZADD leaderboard 1500 user_001
ZADD leaderboard 1200 user_002
ZREVRANGE leaderboard 0 9 WITHSCORES
```

### Chroma (Vector Store)
```python
collection.add(
    documents=["PO text..."],
    metadatas=[{"PO_Number": "X", ...}],
    ids=["po_0"]
)

results = collection.query(
    query_texts=["PO X Product Y"],
    n_results=3
)
```

---

## 🔐 Security & Compliance

### Data Security
- API keys stored in `.env` (not committed)
- File uploads sanitized
- Temporary files cleaned up
- Session-based access control

### Audit Trail
- Every reconciliation logged
- Blockchain immutability
- SHA-256 data hashing
- Timestamp verification

### Bias & Fairness
- AIF360 metrics
- Vendor treatment analysis
- Pricing disparity detection
- Compliance reporting

---

## ⚡ Performance Optimization

### Caching Strategy
```python
# TTL Cache (5 minutes)
cache = TTLCache(maxsize=1000, ttl=300)

# Cache embeddings
if query in cache:
    return cache[query]
else:
    result = compute_embedding(query)
    cache[query] = result
    return result
```

### Parallel Processing
- Agents 5 & 6 run concurrently
- Async file uploads
- Background task queue

### Vector Store Optimization
- Pre-computed embeddings
- Indexed search
- Batch operations

---

## 🚀 Scalability

### Horizontal Scaling
- Stateless API servers
- Redis cluster for leaderboard
- Distributed vector store
- Load balancer

### Vertical Scaling
- GPU acceleration for OCR
- Multi-core processing
- Memory optimization
- Batch processing

---

## 🔧 Configuration

### Environment Variables
```env
GOOGLE_API_KEY=xxx
REDIS_HOST=localhost
REDIS_PORT=6379
WEB3_PROVIDER_URI=http://127.0.0.1:7545
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Agent Configuration
```python
settings = {
    'REQUIRED_COLUMNS': [...],
    'POINTS_ZERO_MISMATCH': 100,
    'POINTS_WITH_MISMATCH': 30,
    'OCR_LANGUAGE': 'eng'
}
```

---

## 📊 Monitoring & Logging

### Metrics Tracked
- Processing time per agent
- Total reconciliation time
- Mismatch rate
- Risk score distribution
- User engagement (points, sessions)

### Logging Levels
```python
INFO: Agent started/completed
WARNING: Missing data, low similarity
ERROR: Processing failures
DEBUG: Detailed execution trace
```

---

## 🎯 Future Enhancements

1. **Voice Integration**: Speech-to-text for verbal approvals
2. **Gmail Auto-Pull**: Automatic invoice fetching
3. **Mobile App**: React Native dashboard
4. **Advanced ML**: Transformer-based matching
5. **Multi-Language**: OCR support for 50+ languages
6. **Real-time Collaboration**: WebSocket updates
7. **Advanced Analytics**: Predictive forecasting

---

This architecture delivers a **production-ready, enterprise-grade** invoice-PO reconciliation system with cutting-edge AI, blockchain, and sustainability features. 🏆
