"""
FASTAPI BACKEND
Endpoints: /upload, /reconcile, /predict, /audit, /score
Async processing with file upload support
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import aiofiles
from pathlib import Path
import uuid
from datetime import datetime

from orchestrator import InvoicePOOrchestrator
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title="Invoice-PO Reconciliation API",
    description="6-Agent System for Invoice-PO Matching with AI, Blockchain, and Sustainability",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = InvoicePOOrchestrator()

# Request/Response models
class ReconcileRequest(BaseModel):
    file_paths: List[str]
    user_id: str = "user_001"
    session_id: Optional[str] = None


class ReconcileResponse(BaseModel):
    status: str
    session_id: str
    runtime_seconds: float
    match_report: dict
    validation_result: dict
    audit_result: dict
    sustainability_result: dict


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    agents_loaded: int


# Endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents_loaded": 6
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents_loaded": 6
    }


@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload invoice/PO files
    
    Returns:
        List of saved file paths
    """
    try:
        saved_files = []
        
        for file in files:
            # Generate unique filename
            file_ext = Path(file.filename).suffix
            unique_filename = f"{uuid.uuid4()}{file_ext}"
            file_path = settings.TEMP_UPLOAD_DIR / unique_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            saved_files.append(str(file_path))
        
        return {
            "status": "success",
            "files_uploaded": len(saved_files),
            "file_paths": saved_files
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/reconcile")
async def reconcile_invoices(request: ReconcileRequest):
    """
    Main reconciliation endpoint
    Runs all 6 agents through orchestrator
    
    Args:
        request: ReconcileRequest with file paths and user info
    
    Returns:
        Complete reconciliation result
    """
    try:
        # Run reconciliation
        result = orchestrator.reconcile(
            file_paths=request.file_paths,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        if result['status'] == 'error':
            raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reconciliation failed: {str(e)}")


@app.post("/reconcile-async")
async def reconcile_invoices_async(request: ReconcileRequest, background_tasks: BackgroundTasks):
    """
    Async reconciliation endpoint
    Returns immediately with session ID, processes in background
    """
    try:
        session_id = request.session_id or f"session_{uuid.uuid4().hex[:12]}"
        
        # Add to background tasks
        background_tasks.add_task(
            orchestrator.reconcile,
            request.file_paths,
            request.user_id,
            session_id
        )
        
        return {
            "status": "processing",
            "session_id": session_id,
            "message": "Reconciliation started. Check status with /status/{session_id}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start reconciliation: {str(e)}")


@app.get("/predict/{invoice_number}")
async def predict_risk(invoice_number: str):
    """
    Predict risk for a specific invoice
    Uses Agent 3's ML model
    """
    try:
        # This would query the database for the invoice
        # For now, return a sample prediction
        return {
            "invoice_number": invoice_number,
            "risk_score": 0.45,
            "risk_level": "medium_risk",
            "recommendation": "Review quantity discrepancy with vendor"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.get("/audit/{session_id}")
async def get_audit_trail(session_id: str):
    """
    Get audit trail for a session
    Returns blockchain hash and audit log
    """
    try:
        # This would query the audit database
        # For now, return sample data
        return {
            "session_id": session_id,
            "blockchain_tx_hash": "0x1234567890abcdef",
            "audit_log": {
                "timestamp": datetime.now().isoformat(),
                "total_items": 10,
                "status": "completed"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audit retrieval failed: {str(e)}")


@app.get("/score/{user_id}")
async def get_user_score(user_id: str):
    """
    Get user's gamification score and leaderboard position
    """
    try:
        # Query Redis for user score
        from agents.agent4_validation import ValidationAgent
        agent4 = ValidationAgent()
        
        if agent4.redis_available:
            total_score = int(agent4.redis_client.zscore('leaderboard', user_id) or 0)
            rank = agent4.redis_client.zrevrank('leaderboard', user_id)
            rank = rank + 1 if rank is not None else 0
            
            return {
                "user_id": user_id,
                "total_score": total_score,
                "rank": rank
            }
        else:
            return {
                "user_id": user_id,
                "total_score": 0,
                "rank": 0,
                "message": "Redis not available"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Score retrieval failed: {str(e)}")


@app.get("/leaderboard")
async def get_leaderboard(top_n: int = 10):
    """
    Get top N users from leaderboard
    """
    try:
        from agents.agent4_validation import ValidationAgent
        agent4 = ValidationAgent()
        
        if agent4.redis_available:
            top_users = agent4.redis_client.zrevrange('leaderboard', 0, top_n - 1, withscores=True)
            leaderboard = [
                {"rank": i + 1, "user_id": user, "score": int(score)}
                for i, (user, score) in enumerate(top_users)
            ]
            
            return {
                "leaderboard": leaderboard,
                "total_users": agent4.redis_client.zcard('leaderboard')
            }
        else:
            return {
                "leaderboard": [],
                "message": "Redis not available"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Leaderboard retrieval failed: {str(e)}")


@app.get("/sustainability/{vendor_name}")
async def get_vendor_sustainability(vendor_name: str):
    """
    Get sustainability score for a vendor
    """
    try:
        from agents.agent6_extension import ExtensionAgent
        agent6 = ExtensionAgent()
        
        score_data = agent6.get_vendor_sustainability_score(vendor_name)
        
        return score_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sustainability check failed: {str(e)}")


# Run server
if __name__ == "__main__":
    import uvicorn
    
    print(f"\n{'='*70}")
    print("INVOICE-PO RECONCILIATION API SERVER")
    print(f"{'='*70}")
    print(f"Starting server on {settings.API_HOST}:{settings.API_PORT}")
    print(f"{'='*70}\n")
    
    uvicorn.run(
        "api:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
