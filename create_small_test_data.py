"""
Create small test invoice and PO files for fast demo
"""
import pandas as pd
from pathlib import Path

print("=" * 70)
print("CREATING SMALL TEST DATA")
print("=" * 70)

# Create small invoice file (10 items)
invoices = pd.DataFrame([
    {'Invoice_Number': 'INV-001', 'PO_Number': 'PO-001', 'Product_ID': 'PROD-A', 
     'Quantity_Invoiced': 100, 'Unit_Price': 10.00, 'Vendor_Name': 'Vendor A', 'Invoice_Date': '2025-01-15'},
    {'Invoice_Number': 'INV-001', 'PO_Number': 'PO-001', 'Product_ID': 'PROD-B', 
     'Quantity_Invoiced': 50, 'Unit_Price': 20.00, 'Vendor_Name': 'Vendor A', 'Invoice_Date': '2025-01-15'},
    {'Invoice_Number': 'INV-002', 'PO_Number': 'PO-002', 'Product_ID': 'PROD-C', 
     'Quantity_Invoiced': 75, 'Unit_Price': 15.00, 'Vendor_Name': 'Vendor B', 'Invoice_Date': '2025-01-16'},
    {'Invoice_Number': 'INV-002', 'PO_Number': 'PO-002', 'Product_ID': 'PROD-D', 
     'Quantity_Invoiced': 200, 'Unit_Price': 5.00, 'Vendor_Name': 'Vendor B', 'Invoice_Date': '2025-01-16'},
    {'Invoice_Number': 'INV-003', 'PO_Number': 'PO-003', 'Product_ID': 'PROD-E', 
     'Quantity_Invoiced': 150, 'Unit_Price': 8.00, 'Vendor_Name': 'Vendor C', 'Invoice_Date': '2025-01-17'},
])

# Create small PO file (10 items with some mismatches)
purchase_orders = pd.DataFrame([
    {'PO_Number': 'PO-001', 'Product_ID': 'PROD-A', 'Vendor_Name': 'Vendor A',
     'Quantity_Ordered': 50, 'Unit_Price': 10.00, 'Date': '2025-01-10', 'Status': 'Approved'},  # Quantity mismatch!
    {'PO_Number': 'PO-001', 'Product_ID': 'PROD-B', 'Vendor_Name': 'Vendor A',
     'Quantity_Ordered': 50, 'Unit_Price': 20.00, 'Date': '2025-01-10', 'Status': 'Approved'},  # Perfect match
    {'PO_Number': 'PO-002', 'Product_ID': 'PROD-C', 'Vendor_Name': 'Vendor B',
     'Quantity_Ordered': 75, 'Unit_Price': 15.00, 'Date': '2025-01-11', 'Status': 'Approved'},  # Perfect match
    {'PO_Number': 'PO-002', 'Product_ID': 'PROD-D', 'Vendor_Name': 'Vendor B',
     'Quantity_Ordered': 250, 'Unit_Price': 5.00, 'Date': '2025-01-11', 'Status': 'Approved'},  # Quantity mismatch!
    {'PO_Number': 'PO-003', 'Product_ID': 'PROD-E', 'Vendor_Name': 'Vendor C',
     'Quantity_Ordered': 150, 'Unit_Price': 7.50, 'Date': '2025-01-12', 'Status': 'Approved'},  # Price mismatch!
])

# Save files
invoice_path = Path("data/invoices/test_invoices_small.csv")
po_path = Path("data/po_repository/test_pos_small.csv")

invoices.to_csv(invoice_path, index=False)
purchase_orders.to_csv(po_path, index=False)

print(f"\n✓ Created invoice file: {invoice_path}")
print(f"  - {len(invoices)} line items")
print(f"  - 3 invoices")

print(f"\n✓ Created PO file: {po_path}")
print(f"  - {len(purchase_orders)} PO line items")
print(f"  - 3 purchase orders")

print("\n" + "=" * 70)
print("TEST DATA INCLUDES:")
print("=" * 70)
print("✅ Perfect matches (PROD-B, PROD-C)")
print("⚠️ Quantity mismatches (PROD-A: 100 vs 50, PROD-D: 200 vs 250)")
print("⚠️ Price mismatch (PROD-E: $8.00 vs $7.50)")

print("\n" + "=" * 70)
print("EXPECTED ACTIONS:")
print("=" * 70)
print("• PROD-A: OVERPAYMENT - Refund $500 OR Ship 50 units")
print("• PROD-D: UNDERPAYMENT - Request $250 payment for 50 units")
print("• PROD-E: PRICE OVERCHARGE - Refund $75 (50¢ × 150 units)")

print("\n" + "=" * 70)
print("NEXT STEPS:")
print("=" * 70)
print("1. Use these files in the dashboard")
print("2. Upload: test_invoices_small.csv")
print("3. Upload: test_pos_small.csv")
print("4. Click 'Start Reconciliation'")
print("5. Processing will be FAST (< 30 seconds)")
