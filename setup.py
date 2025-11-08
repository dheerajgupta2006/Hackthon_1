"""
Setup script for Invoice-PO Reconciliation Agent
Initializes directories, databases, and sample data
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import settings
from utils.sample_data_generator import SampleDataGenerator


def setup_directories():
    """Create all necessary directories"""
    print("Creating directories...")
    settings.create_directories()
    print("✓ Directories created")


def generate_sample_data():
    """Generate sample POs and invoices"""
    print("\nGenerating sample data...")
    generator = SampleDataGenerator()
    
    try:
        generator.generate_sample_invoices(num_invoices=10, mismatch_rate=0.3)
        print("✓ Sample data generated")
    except Exception as e:
        print(f"⚠️ Could not generate PDFs (reportlab required): {str(e)}")
        print("  You can still use the system with uploaded files")


def initialize_vector_store():
    """Initialize vector store with PO data"""
    print("\nInitializing vector store...")
    
    try:
        from agents.agent2_retrieval import RetrievalAgent
        agent = RetrievalAgent()
        agent.index_po_repository()
        print("✓ Vector store initialized")
    except Exception as e:
        print(f"⚠️ Vector store initialization warning: {str(e)}")


def check_dependencies():
    """Check if all dependencies are installed"""
    print("\nChecking dependencies...")
    
    required = [
        'fastapi',
        'streamlit',
        'pandas',
        'pytesseract',
        'transformers',
        'chromadb',
        'redis',
        'google.generativeai'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"⚠️ Missing packages: {', '.join(missing)}")
        print("  Run: pip install -r requirements.txt")
    else:
        print("✓ All dependencies installed")


def check_tesseract():
    """Check if Tesseract OCR is installed"""
    print("\nChecking Tesseract OCR...")
    
    try:
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"✓ Tesseract {version} found")
    except Exception as e:
        print("⚠️ Tesseract not found or not in PATH")
        print("  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        print("  Linux: sudo apt-get install tesseract-ocr")
        print("  Mac: brew install tesseract")


def check_env_file():
    """Check if .env file exists"""
    print("\nChecking environment configuration...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️ .env file not found")
        print("  Copy .env.example to .env and add your API keys")
        
        # Create .env from example
        example_file = Path(".env.example")
        if example_file.exists():
            import shutil
            shutil.copy(example_file, env_file)
            print("✓ Created .env from .env.example")
    else:
        print("✓ .env file found")
    
    # Check for API key
    if not settings.GOOGLE_API_KEY:
        print("⚠️ GOOGLE_API_KEY not set in .env")
        print("  Get your API key from: https://makersuite.google.com/app/apikey")


def main():
    """Run full setup"""
    print("="*70)
    print("INVOICE-PO RECONCILIATION AGENT - SETUP")
    print("="*70)
    
    check_dependencies()
    check_tesseract()
    check_env_file()
    setup_directories()
    generate_sample_data()
    initialize_vector_store()
    
    print("\n" + "="*70)
    print("SETUP COMPLETE!")
    print("="*70)
    print("\nNext steps:")
    print("1. Add your GOOGLE_API_KEY to .env file")
    print("2. (Optional) Start Redis: redis-server")
    print("3. (Optional) Start Ganache for blockchain features")
    print("\nRun the application:")
    print("  Dashboard: streamlit run dashboard.py")
    print("  API:       python api.py")
    print("  Test:      python orchestrator.py")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
