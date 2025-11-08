# 🎯 Getting Started with Invoice-PO Reconciliation Agent

Welcome! This guide will get you up and running in **5 minutes**.

---

## 📋 Prerequisites

Before you begin, ensure you have:

- ✅ **Python 3.9+** installed
- ✅ **pip** package manager
- ✅ **Internet connection** (for downloading dependencies)
- ✅ **Google Gemini API key** (get from [Google AI Studio](https://makersuite.google.com/app/apikey))

**Optional but recommended:**
- Redis (for leaderboard features)
- Ganache (for blockchain features)
- GPU (for faster OCR processing)

---

## 🚀 Installation Steps

### Step 1: Navigate to Project Directory

```bash
cd c:\Users\thris\OneDrive\Desktop\Invoice-Product
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# On Linux/Mac, use:
# source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages (~500MB). It may take 2-3 minutes.

### Step 4: Install Tesseract OCR

**Windows:**
1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer (default location: `C:\Program Files\Tesseract-OCR`)
3. Add to PATH:
   - Search "Environment Variables" in Windows
   - Edit "Path" variable
   - Add: `C:\Program Files\Tesseract-OCR`
   - Click OK

**Linux:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**Mac:**
```bash
brew install tesseract
```

**Verify installation:**
```bash
tesseract --version
```

### Step 5: Configure Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env file
notepad .env
```

Add your Google Gemini API key:
```env
GOOGLE_API_KEY=your_actual_api_key_here
```

**Get your API key:**
1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Paste into `.env` file

### Step 6: Run Setup

```bash
python setup.py
```

This will:
- ✅ Create necessary directories
- ✅ Generate sample invoice and PO data
- ✅ Initialize vector store
- ✅ Check all dependencies

---

## 🎮 Running the Application

### Option 1: Streamlit Dashboard (Recommended)

**Using batch file (Windows):**
```bash
run_dashboard.bat
```

**Or directly:**
```bash
streamlit run dashboard.py
```

The dashboard will open in your browser at: `http://localhost:8501`

### Option 2: FastAPI Backend

**Using batch file (Windows):**
```bash
run_api.bat
```

**Or directly:**
```bash
python api.py
```

API documentation available at: `http://localhost:8000/docs`

### Option 3: Python Script

```python
from orchestrator import InvoicePOOrchestrator

# Create orchestrator
orchestrator = InvoicePOOrchestrator()

# Run reconciliation
result = orchestrator.reconcile(
    file_paths=['data/invoices/INV-2025-0481.pdf'],
    user_id='test_user'
)

# Print results
print(f"Status: {result['status']}")
print(f"Mismatches: {result['match_report']['mismatched_items']}")
print(f"Points: {result['validation_result']['points_earned']}")
```

---

## 📤 Using the Dashboard

### 1. Upload Files

1. Click on **"Upload & Reconcile"** tab
2. Click **"Browse files"** button
3. Select PDF or image files (invoices/POs)
4. Click **"Start Reconciliation"**

### 2. View Results

Switch to **"Results Dashboard"** tab to see:
- ✅ Total items processed
- ✅ Perfect matches count
- ⚠️ Mismatches highlighted
- 📊 Risk analysis charts
- 🔔 Natural language alerts

### 3. Check Leaderboard

Go to **"Leaderboard"** tab to see:
- 🥇 Top users
- 🏆 Your rank
- 📈 Total scores

### 4. Sustainability Analysis

Visit **"Sustainability"** tab for:
- 🌱 Green vendor scores
- 💡 Eco-friendly recommendations
- 🤖 AI-powered insights

### 5. Audit Trail

Check **"Audit Trail"** tab for:
- 🔗 Blockchain transaction hash
- ✅ Compliance status
- ⚖️ Fairness report

---

## 🧪 Testing the System

### Quick Test

```bash
python test_system.py
```

This runs integration tests for all 6 agents.

### Manual Test with Sample Data

Sample invoices are auto-generated in `data/invoices/`. Use them to test:

```bash
# In Python
from orchestrator import InvoicePOOrchestrator

orchestrator = InvoicePOOrchestrator()
result = orchestrator.reconcile(
    file_paths=['data/invoices/INV-2025-0481.pdf'],
    user_id='demo_user'
)

print(result)
```

---

## 🔧 Troubleshooting

### Issue: "Tesseract not found"

**Solution:**
1. Install Tesseract (see Step 4 above)
2. Add to PATH
3. Restart terminal
4. Verify: `tesseract --version`

### Issue: "GOOGLE_API_KEY not set"

**Solution:**
1. Get API key from https://makersuite.google.com/app/apikey
2. Edit `.env` file
3. Add: `GOOGLE_API_KEY=your_key_here`
4. Restart application

### Issue: "Module not found"

**Solution:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Redis connection failed"

**Note:** Redis is optional. The system works without it (leaderboard disabled).

**To enable Redis:**
```bash
# Windows (with WSL)
wsl redis-server

# Linux/Mac
redis-server

# Or use Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### Issue: "Port already in use"

**Solution:**
```bash
# Find process using port 8501 (Streamlit)
netstat -ano | findstr :8501

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or change port in dashboard.py
streamlit run dashboard.py --server.port 8502
```

---

## 📚 Next Steps

### Learn More

1. **Read full documentation**: `README.md`
2. **Understand architecture**: `ARCHITECTURE.md`
3. **Deploy to production**: `DEPLOYMENT.md`
4. **Quick reference**: `QUICKSTART.md`

### Explore the Code

```
agents/              # 6 agent implementations
├── agent1_extraction.py
├── agent2_retrieval.py
├── agent3_matching.py
├── agent4_validation.py
├── agent5_audit.py
└── agent6_extension.py

orchestrator.py      # LangGraph workflow
api.py              # FastAPI endpoints
dashboard.py        # Streamlit UI
config.py           # Configuration
```

### Customize

1. **Modify points system**: Edit `config.py`
2. **Add new vendors**: Update `data/green_vendors.csv`
3. **Change thresholds**: Modify agent parameters
4. **Add endpoints**: Extend `api.py`

---

## 🎯 Common Use Cases

### Use Case 1: Batch Processing

```python
import glob
from orchestrator import InvoicePOOrchestrator

orchestrator = InvoicePOOrchestrator()

# Get all invoices
invoice_files = glob.glob('data/invoices/*.pdf')

# Process in batch
result = orchestrator.reconcile(
    file_paths=invoice_files,
    user_id='batch_processor'
)

print(f"Processed {len(invoice_files)} invoices")
print(f"Mismatches: {result['match_report']['mismatched_items']}")
```

### Use Case 2: API Integration

```python
import requests

# Upload files
files = [
    ('files', open('invoice1.pdf', 'rb')),
    ('files', open('invoice2.pdf', 'rb'))
]
response = requests.post('http://localhost:8000/upload', files=files)
file_paths = response.json()['file_paths']

# Reconcile
data = {
    'file_paths': file_paths,
    'user_id': 'api_user'
}
result = requests.post('http://localhost:8000/reconcile', json=data)
print(result.json())
```

### Use Case 3: Scheduled Processing

```python
import schedule
import time

def daily_reconciliation():
    orchestrator = InvoicePOOrchestrator()
    # Process today's invoices
    result = orchestrator.reconcile(...)
    print(f"Daily reconciliation complete: {result['status']}")

# Schedule daily at 9 AM
schedule.every().day.at("09:00").do(daily_reconciliation)

while True:
    schedule.run_pending()
    time.sleep(60)
```

---

## 💡 Tips & Best Practices

### Performance Tips

1. **Enable GPU** for faster OCR:
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

2. **Use caching**: Vector embeddings are cached for 5 minutes automatically

3. **Batch processing**: Process multiple files at once for better throughput

### Data Quality Tips

1. **High-quality scans**: Use 300 DPI for best OCR results
2. **Clear formatting**: Well-structured invoices work best
3. **Consistent naming**: Use standard PO number formats

### Security Tips

1. **Never commit `.env`**: Keep API keys secret
2. **Use environment variables**: Don't hardcode credentials
3. **Enable authentication**: Add API security for production

---

## 🆘 Getting Help

### Documentation

- **README.md**: Overview and features
- **QUICKSTART.md**: 5-minute setup
- **ARCHITECTURE.md**: Technical details
- **DEPLOYMENT.md**: Production guide
- **API Docs**: http://localhost:8000/docs

### Common Commands

```bash
# Activate virtual environment
venv\Scripts\activate

# Run dashboard
streamlit run dashboard.py

# Run API
python api.py

# Run tests
python test_system.py

# Generate sample data
python utils/sample_data_generator.py

# Check setup
python setup.py
```

---

## ✅ Verification Checklist

Before using the system, verify:

- [ ] Python 3.9+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip list`)
- [ ] Tesseract OCR working (`tesseract --version`)
- [ ] `.env` file configured with API key
- [ ] Setup completed (`python setup.py`)
- [ ] Sample data generated
- [ ] Dashboard accessible (http://localhost:8501)

---

## 🎉 You're Ready!

Congratulations! Your Invoice-PO Reconciliation Agent is now running.

**Try it now:**
1. Open dashboard: http://localhost:8501
2. Upload a sample invoice from `data/invoices/`
3. Click "Start Reconciliation"
4. Watch the 6-agent system work its magic! ✨

**Questions?** Check the documentation or run `python test_system.py` to verify everything works.

---

**Happy Reconciling! 🚀**
