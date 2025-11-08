# 🚀 Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies (2 minutes)

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Install Tesseract OCR (1 minute)

**Windows:**
- Download: https://github.com/UB-Mannheim/tesseract/wiki
- Install to: `C:\Program Files\Tesseract-OCR`
- Add to PATH

**Already installed?** Skip this step!

### Step 3: Configure API Key (1 minute)

```bash
# Copy environment template
copy .env.example .env

# Edit .env and add your Gemini API key
# Get key from: https://makersuite.google.com/app/apikey
```

### Step 4: Run Setup (1 minute)

```bash
python setup.py
```

This will:
- ✅ Create directories
- ✅ Generate sample data
- ✅ Initialize vector store
- ✅ Check dependencies

### Step 5: Launch Dashboard (30 seconds)

```bash
# Option 1: Use batch file (Windows)
run_dashboard.bat

# Option 2: Direct command
streamlit run dashboard.py
```

Open browser to: `http://localhost:8501`

---

## 🎮 Using the Dashboard

### 1. Upload Files
- Click "Browse files" in Upload tab
- Select PDF or image files (invoices/POs)
- Click "Start Reconciliation"

### 2. View Results
- Switch to "Results Dashboard" tab
- See mismatches highlighted in yellow
- Review natural language alerts

### 3. Check Leaderboard
- View your score and rank
- Compete with other users

### 4. Sustainability
- See green scores for vendors
- Get eco-friendly recommendations

### 5. Audit Trail
- View blockchain transaction hash
- Check compliance status

---

## 🔧 Alternative: API Mode

```bash
# Start API server
python api.py

# API docs at: http://localhost:8000/docs
```

### Example API Call

```python
import requests

# Upload files
files = [('files', open('invoice.pdf', 'rb'))]
response = requests.post('http://localhost:8000/upload', files=files)
file_paths = response.json()['file_paths']

# Reconcile
data = {
    'file_paths': file_paths,
    'user_id': 'user_001'
}
result = requests.post('http://localhost:8000/reconcile', json=data)
print(result.json())
```

---

## 🧪 Test with Sample Data

Sample data is auto-generated during setup:
- **Location**: `data/invoices/` and `data/po_repository/`
- **Count**: 10 invoices with ~30% mismatch rate

### Manual Test

```python
from orchestrator import InvoicePOOrchestrator

orchestrator = InvoicePOOrchestrator()
result = orchestrator.reconcile(
    file_paths=['data/invoices/INV-2025-0481.pdf'],
    user_id='test_user'
)

print(f"Status: {result['status']}")
print(f"Mismatches: {result['match_report']['mismatched_items']}")
```

---

## ⚡ Performance Tips

### 1. Enable GPU (Optional)
For faster OCR processing:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 2. Start Redis (Optional)
For leaderboard features:
```bash
# Windows (with WSL)
wsl redis-server

# Linux/Mac
redis-server
```

### 3. Use Caching
Vector embeddings are cached for 5 minutes automatically.

---

## 🐛 Troubleshooting

### "Tesseract not found"
- Install Tesseract OCR
- Add to PATH: `C:\Program Files\Tesseract-OCR`

### "GOOGLE_API_KEY not set"
- Edit `.env` file
- Add: `GOOGLE_API_KEY=your_key_here`

### "Redis connection failed"
- Redis is optional
- System works without it (no leaderboard)

### "Module not found"
```bash
pip install -r requirements.txt
```

---

## 📚 Next Steps

1. **Read full README**: `README.md`
2. **Explore agents**: `agents/agent*.py`
3. **Check API docs**: `http://localhost:8000/docs`
4. **Customize config**: `config.py`

---

## 🎯 Key Files

- `dashboard.py` - Streamlit UI
- `api.py` - FastAPI backend
- `orchestrator.py` - LangGraph workflow
- `agents/` - 6 agent implementations
- `config.py` - Configuration
- `setup.py` - Setup script

---

## 💡 Tips

- **Upload multiple files** for batch processing
- **Check sustainability tab** for green recommendations
- **View audit trail** for blockchain verification
- **Earn points** by completing reconciliations
- **Compare with POs** in the results table

---

## 🏆 You're Ready!

The system is now running. Upload your first invoice and watch the 6-agent system work its magic! 🚀

**Questions?** Check `README.md` for detailed documentation.
