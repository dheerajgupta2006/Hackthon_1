# 🚀 Deployment Guide

## Production Deployment for AgenThink Platform

This guide covers deploying the Invoice-PO Reconciliation Agent to the AgenThink platform and other production environments.

---

## 📋 Pre-Deployment Checklist

- [ ] All dependencies installed (`requirements.txt`)
- [ ] Environment variables configured (`.env`)
- [ ] Tesseract OCR installed and in PATH
- [ ] Google Gemini API key obtained
- [ ] Sample data generated (`python setup.py`)
- [ ] System tests passed (`python test_system.py`)

---

## 🎯 AgenThink Platform Deployment

### Platform Configuration

**Agent Type**: Python Agent  
**Provider**: Google  
**Model**: gemini-1.5-flash  
**Environment**: Hybrid (CPU + GPU recommended)  
**Memory**: 8GB RAM minimum  
**Storage**: 5GB for vector stores and cache  

### Required Endpoints

```python
# Main reconciliation endpoint
POST /reconcile
{
  "file_paths": ["path/to/invoice.pdf"],
  "user_id": "user_001",
  "session_id": "optional_session_id"
}

# Upload endpoint
POST /upload
Content-Type: multipart/form-data
files: [invoice1.pdf, invoice2.pdf]

# Status check
GET /health

# Leaderboard
GET /leaderboard?top_n=10

# Sustainability check
GET /sustainability/{vendor_name}

# Audit trail
GET /audit/{session_id}
```

### Environment Variables for AgenThink

```env
# Required
GOOGLE_API_KEY=your_gemini_api_key

# Optional (use platform defaults if available)
REDIS_HOST=agenthink_redis_host
REDIS_PORT=6379
WEB3_PROVIDER_URI=http://blockchain_node:7545
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Deployment Steps

1. **Package the application**:
```bash
# Create deployment package
zip -r invoice-po-agent.zip . -x "*.git*" -x "*venv*" -x "*__pycache__*"
```

2. **Upload to AgenThink**:
   - Navigate to AgenThink dashboard
   - Create new Python agent
   - Upload `invoice-po-agent.zip`
   - Configure environment variables
   - Set entry point: `api.py`

3. **Configure resources**:
   - CPU: 4 cores
   - RAM: 8GB
   - GPU: Optional (for faster OCR)
   - Storage: 5GB

4. **Test deployment**:
```bash
curl -X POST https://your-agent.agenthink.io/health
```

---

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create data directories
RUN python -c "from config import settings; settings.create_directories()"

# Expose ports
EXPOSE 8000 8501

# Run setup
RUN python setup.py

# Start API server
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - REDIS_HOST=redis
      - WEB3_PROVIDER_URI=http://ganache:7545
    depends_on:
      - redis
      - ganache
    volumes:
      - ./data:/app/data

  dashboard:
    build: .
    command: streamlit run dashboard.py --server.port=8501
    ports:
      - "8501:8501"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - REDIS_HOST=redis
    depends_on:
      - api
      - redis
    volumes:
      - ./data:/app/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  ganache:
    image: trufflesuite/ganache:latest
    ports:
      - "7545:7545"
    command: --deterministic --accounts 10

volumes:
  redis_data:
```

### Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## ☁️ Cloud Deployment

### AWS Deployment

#### EC2 Instance Setup

```bash
# Launch EC2 instance (t3.large or larger)
# Ubuntu 22.04 LTS

# SSH into instance
ssh -i key.pem ubuntu@ec2-instance

# Install dependencies
sudo apt update
sudo apt install -y python3-pip tesseract-ocr poppler-utils redis-server

# Clone repository
git clone https://github.com/your-repo/invoice-po-agent.git
cd invoice-po-agent

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Add API keys

# Run setup
python setup.py

# Start services with systemd
sudo cp deployment/invoice-po-api.service /etc/systemd/system/
sudo systemctl enable invoice-po-api
sudo systemctl start invoice-po-api
```

#### Systemd Service File

```ini
[Unit]
Description=Invoice-PO Reconciliation API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/invoice-po-agent
Environment="PATH=/home/ubuntu/invoice-po-agent/venv/bin"
ExecStart=/home/ubuntu/invoice-po-agent/venv/bin/uvicorn api:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Azure Deployment

```bash
# Create Azure Web App
az webapp create \
  --resource-group invoice-po-rg \
  --plan invoice-po-plan \
  --name invoice-po-agent \
  --runtime "PYTHON:3.9"

# Configure app settings
az webapp config appsettings set \
  --resource-group invoice-po-rg \
  --name invoice-po-agent \
  --settings GOOGLE_API_KEY="your_key"

# Deploy code
az webapp up --name invoice-po-agent
```

### GCP Deployment

```bash
# Deploy to Cloud Run
gcloud run deploy invoice-po-agent \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY="your_key"
```

---

## 🔧 Production Configuration

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Dashboard
    location / {
        proxy_pass http://localhost:8501/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

### SSL/TLS with Let's Encrypt

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

---

## 📊 Monitoring & Logging

### Application Monitoring

```python
# Add to api.py
from prometheus_client import Counter, Histogram
import time

reconciliation_counter = Counter('reconciliations_total', 'Total reconciliations')
reconciliation_duration = Histogram('reconciliation_duration_seconds', 'Reconciliation duration')

@app.post("/reconcile")
async def reconcile_invoices(request: ReconcileRequest):
    start_time = time.time()
    reconciliation_counter.inc()
    
    try:
        result = orchestrator.reconcile(...)
        reconciliation_duration.observe(time.time() - start_time)
        return result
    except Exception as e:
        raise HTTPException(...)
```

### Log Aggregation

```python
# Configure logging
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/invoice-po.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[handler]
)
```

---

## 🔐 Security Best Practices

### API Security

```python
# Add authentication
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

@app.post("/reconcile")
async def reconcile_invoices(
    request: ReconcileRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    # Verify token
    if not verify_token(credentials.credentials):
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Process request
    ...
```

### Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/reconcile")
@limiter.limit("10/minute")
async def reconcile_invoices(request: Request, ...):
    ...
```

---

## 🧪 Production Testing

### Load Testing

```bash
# Install locust
pip install locust

# Create locustfile.py
from locust import HttpUser, task, between

class InvoiceUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def reconcile(self):
        self.client.post("/reconcile", json={
            "file_paths": ["test.pdf"],
            "user_id": "load_test_user"
        })

# Run load test
locust -f locustfile.py --host=http://localhost:8000
```

### Health Checks

```python
@app.get("/health/live")
async def liveness():
    return {"status": "alive"}

@app.get("/health/ready")
async def readiness():
    # Check dependencies
    checks = {
        "redis": check_redis(),
        "vector_store": check_vector_store(),
        "gemini": check_gemini_api()
    }
    
    if all(checks.values()):
        return {"status": "ready", "checks": checks}
    else:
        raise HTTPException(status_code=503, detail="Not ready")
```

---

## 📈 Scaling Strategy

### Horizontal Scaling

```yaml
# Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: invoice-po-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: invoice-po-agent
  template:
    metadata:
      labels:
        app: invoice-po-agent
    spec:
      containers:
      - name: api
        image: invoice-po-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: GOOGLE_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: google-api-key
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
```

### Auto-scaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: invoice-po-agent-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: invoice-po-agent
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
name: Deploy Invoice-PO Agent

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: python test_system.py

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          # Deploy script here
          echo "Deploying to production..."
```

---

## 📞 Support & Maintenance

### Backup Strategy

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/invoice-po-$DATE"

# Backup data
cp -r data/ $BACKUP_DIR/data/

# Backup database
sqlite3 data/invoice_po.db ".backup $BACKUP_DIR/invoice_po.db"

# Backup Redis
redis-cli --rdb $BACKUP_DIR/redis.rdb

# Compress
tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR/
rm -rf $BACKUP_DIR/
```

### Update Procedure

```bash
# Pull latest code
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Run migrations (if any)
python migrate.py

# Restart services
sudo systemctl restart invoice-po-api
sudo systemctl restart invoice-po-dashboard
```

---

## 🎯 Performance Benchmarks

**Expected Performance (60 invoices)**:
- Total runtime: 11.8 seconds
- Throughput: ~5 invoices/second
- Memory usage: ~2GB
- CPU usage: ~60% (4 cores)

**Optimization Tips**:
- Enable GPU for OCR (3x faster)
- Use Redis caching (50% faster retrieval)
- Batch processing for large volumes
- Pre-compute embeddings

---

## ✅ Post-Deployment Checklist

- [ ] Health checks passing
- [ ] API endpoints responding
- [ ] Dashboard accessible
- [ ] Redis connected
- [ ] Vector store indexed
- [ ] Logs being written
- [ ] Monitoring active
- [ ] Backups configured
- [ ] SSL/TLS enabled
- [ ] Rate limiting active

---

**Your Invoice-PO Reconciliation Agent is now production-ready! 🚀**
