"""
Prepare system for fast demo by temporarily moving large PO files
"""
import shutil
from pathlib import Path

print("=" * 70)
print("PREPARING FAST DEMO - Moving Large Files")
print("=" * 70)

po_dir = Path("data/po_repository")
backup_dir = Path("data/po_repository_backup")

# Create backup directory
backup_dir.mkdir(exist_ok=True)

# Move large files
large_files = ["purchase_orders.csv", "purchase_orders_BACKUP.csv"]

for filename in large_files:
    source = po_dir / filename
    if source.exists():
        dest = backup_dir / filename
        shutil.move(str(source), str(dest))
        print(f"✓ Moved {filename} to backup")

print("\n" + "=" * 70)
print("✅ READY FOR FAST DEMO!")
print("=" * 70)
print(f"\nOnly small sample file remains: sample_pos.csv (10 records)")
print(f"\nNow:")
print("1. Restart backend: python api.py")
print("2. Open dashboard: http://localhost:8501")
print("3. Upload your small invoice file")
print("4. Processing will be FAST (< 1 minute)")
print(f"\nTo restore large files:")
print(f"   Move files back from {backup_dir} to {po_dir}")
