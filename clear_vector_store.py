"""
Clear vector store to force re-indexing with optimized code
"""
import shutil
from pathlib import Path

print("=" * 70)
print("CLEARING VECTOR STORE")
print("=" * 70)

chroma_dir = Path("data/chroma_db")

if chroma_dir.exists():
    print(f"\nDeleting: {chroma_dir}")
    shutil.rmtree(chroma_dir)
    print("✓ Vector store cleared")
    
    # Recreate directory
    chroma_dir.mkdir(parents=True, exist_ok=True)
    print("✓ Directory recreated")
    
    print("\n" + "=" * 70)
    print("✅ VECTOR STORE CLEARED!")
    print("=" * 70)
    print("\nNext reconciliation will re-index with optimized code.")
    print("This will be a ONE-TIME operation.")
    print("Subsequent runs will be fast (< 5 seconds).")
else:
    print(f"\n⚠️ Vector store directory not found: {chroma_dir}")
    print("Creating new directory...")
    chroma_dir.mkdir(parents=True, exist_ok=True)
    print("✓ Directory created")
