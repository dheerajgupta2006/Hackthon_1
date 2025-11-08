"""
Simple API Readiness Check
"""

print("\n" + "="*60)
print("API READINESS CHECK")
print("="*60 + "\n")

# Check imports
print("Checking dependencies...\n")

missing = []

try:
    from fastapi import FastAPI
    print("[OK] FastAPI")
except:
    print("[MISSING] FastAPI")
    missing.append("fastapi")

try:
    import uvicorn
    print("[OK] Uvicorn")
except:
    print("[MISSING] Uvicorn")
    missing.append("uvicorn")

try:
    import aiofiles
    print("[OK] AIOFiles")
except:
    print("[MISSING] AIOFiles")
    missing.append("aiofiles")

try:
    from langgraph.graph import StateGraph
    print("[OK] LangGraph")
except:
    print("[MISSING] LangGraph")
    missing.append("langgraph")

try:
    from orchestrator import InvoicePOOrchestrator
    print("[OK] Orchestrator")
except Exception as e:
    print(f"[ERROR] Orchestrator - {str(e)[:50]}")
    missing.append("orchestrator")

print("\n" + "="*60)
print("RESULT")
print("="*60 + "\n")

if not missing:
    print("SUCCESS! All dependencies are installed.")
    print("\nYou can start the API server:")
    print("  python api.py")
    print("\nOr:")
    print("  uvicorn api:app --host 0.0.0.0 --port 8000 --reload")
    print("\nThen visit: http://localhost:8000/docs")
else:
    print(f"MISSING: {len(missing)} package(s)")
    print(f"  {', '.join(missing)}")
    print("\nTo fix, run:")
    print("  pip install -r requirements.txt")

print("\n" + "="*60 + "\n")
