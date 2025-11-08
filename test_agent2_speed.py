"""
Quick test to verify Agent 2 performance optimization
"""
import time
from agents.agent2_retrieval import RetrievalAgent
import pandas as pd

print("Testing Agent 2 Performance...")
print("=" * 60)

# Test 1: Initialization (should skip re-indexing if already done)
start = time.time()
agent2 = RetrievalAgent()
init_time = time.time() - start
print(f"\n✓ Agent 2 initialized in {init_time:.2f} seconds")

# Test 2: Process sample invoice
sample_invoice = pd.DataFrame([{
    'Invoice_Number': 'INV-2025-0481',
    'PO_Number': 'PO-2025-001',
    'Product_ID': 'ABC12345',
    'Quantity_Inv': 50,
    'Quantity_PO': 0,
    'Price_Inv': 10.50,
    'Price_PO': 0,
    'Line_Total_Inv': 525.00,
    'Line_Total_PO': 0,
    'Vendor_Name': 'Test Vendor'
}])

start = time.time()
result = agent2.process(sample_invoice)
process_time = time.time() - start

print(f"\n✓ Processed 1 invoice in {process_time:.2f} seconds")
print(f"\nResult:")
print(result[['Invoice_Number', 'PO_Number', 'similarity_score']].to_string())

print("\n" + "=" * 60)
print(f"TOTAL TIME: {init_time + process_time:.2f} seconds")
print("=" * 60)

if init_time < 5:
    print("\n✅ PERFORMANCE OPTIMIZED - Agent 2 is fast!")
else:
    print("\n⚠️ Still slow - may need to clear vector store and re-index")
