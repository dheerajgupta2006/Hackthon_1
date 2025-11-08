"""
Test Agent 3 with quantity discrepancies to verify action recommendations
"""
import pandas as pd
from agents.agent3_matching import MatchingAgent

print("=" * 70)
print("TESTING AGENT 3 - QUANTITY DISCREPANCY ACTIONS")
print("=" * 70)

# Test scenarios
test_data = pd.DataFrame([
    {
        'Invoice_Number': 'INV-001',
        'PO_Number': 'PO-001',
        'Product_ID': 'PROD-A',
        'Quantity_Inv': 100,  # Invoiced 100
        'Quantity_PO': 50,    # PO only for 50 - OVERPAYMENT
        'Price_Inv': 10.00,
        'Price_PO': 10.00,
        'Line_Total_Inv': 1000.00,
        'Line_Total_PO': 500.00,
        'similarity_score': 0.95,
        'vendor_name': 'Vendor A'
    },
    {
        'Invoice_Number': 'INV-002',
        'PO_Number': 'PO-002',
        'Product_ID': 'PROD-B',
        'Quantity_Inv': 50,   # Invoiced 50
        'Quantity_PO': 100,   # PO for 100 - UNDERPAYMENT
        'Price_Inv': 20.00,
        'Price_PO': 20.00,
        'Line_Total_Inv': 1000.00,
        'Line_Total_PO': 2000.00,
        'similarity_score': 0.95,
        'vendor_name': 'Vendor B'
    },
    {
        'Invoice_Number': 'INV-003',
        'PO_Number': 'PO-003',
        'Product_ID': 'PROD-C',
        'Quantity_Inv': 75,   # Perfect match
        'Quantity_PO': 75,
        'Price_Inv': 15.00,
        'Price_PO': 15.00,
        'Line_Total_Inv': 1125.00,
        'Line_Total_PO': 1125.00,
        'similarity_score': 1.0,
        'vendor_name': 'Vendor C'
    }
])

# Process with Agent 3
agent3 = MatchingAgent()
result_df, report = agent3.process(test_data)

print("\n" + "=" * 70)
print("MATCH REPORT")
print("=" * 70)
print(f"Total Items: {report['total_items']}")
print(f"Perfect Matches: {report['perfect_matches']}")
print(f"Mismatches: {report['mismatched_items']}")
print(f"Average Risk Score: {report['avg_risk_score']:.2f}")

print("\n" + "=" * 70)
print("ACTION SUMMARY")
print("=" * 70)
action_summary = report['action_summary']
print(f"💵 Total Refund Needed: ${action_summary['total_refund_needed']:,.2f}")
print(f"💳 Total Payment Needed: ${action_summary['total_payment_needed']:,.2f}")
print(f"📦 Items to Ship: {action_summary['items_to_ship']} units")

print("\n" + "=" * 70)
print("DETAILED ALERTS")
print("=" * 70)
for i, alert in enumerate(report['alerts'], 1):
    print(f"\n{i}. {alert}")
    print("-" * 70)

print("\n" + "=" * 70)
print("✅ TEST COMPLETE")
print("=" * 70)
print("\nExpected Results:")
print("- INV-001: OVERPAYMENT - Refund $500 OR Ship 50 units")
print("- INV-002: UNDERPAYMENT - Request $1000 payment for 50 units")
print("- INV-003: Perfect match - No action needed")
