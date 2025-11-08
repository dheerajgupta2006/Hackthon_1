"""
EMERGENCY: Reduce PO dataset for fast review demo
Creates a smaller PO file with 1000 records instead of 52K
"""
import pandas as pd
from pathlib import Path

print("=" * 70)
print("REDUCING PO DATASET FOR FAST DEMO")
print("=" * 70)

# Paths
large_file = Path("data/po_repository/purchase_orders.csv")
small_file = Path("data/po_repository/purchase_orders_BACKUP.csv")
output_file = Path("data/po_repository/purchase_orders.csv")

# Backup original
if large_file.exists():
    print(f"\n1. Backing up original file...")
    import shutil
    shutil.copy(large_file, small_file)
    print(f"   ✓ Backup saved to: {small_file}")
    
    # Read and reduce
    print(f"\n2. Reading large file...")
    df = pd.read_csv(large_file)
    original_size = len(df)
    print(f"   Original size: {original_size} records")
    
    # Keep only first 1000 rows
    df_small = df.head(1000)
    print(f"   Reduced size: {len(df_small)} records")
    
    # Save reduced version
    print(f"\n3. Saving reduced dataset...")
    df_small.to_csv(output_file, index=False)
    print(f"   ✓ Saved to: {output_file}")
    
    print("\n" + "=" * 70)
    print("✅ DATASET REDUCED!")
    print("=" * 70)
    print(f"\nOriginal: {original_size} records → Reduced: {len(df_small)} records")
    print(f"Backup saved at: {small_file}")
    print("\nNow:")
    print("1. Delete vector store: data/chroma_db/*")
    print("2. Restart your reconciliation")
    print("3. Processing will be FAST (< 1 minute)")
    print("\nTo restore original:")
    print(f"   Copy {small_file} back to {output_file}")
    
else:
    print(f"\n❌ File not found: {large_file}")
