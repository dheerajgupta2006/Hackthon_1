"""
STREAMLIT DASHBOARD
"""
import streamlit as st
import pandas as pd
from datetime import datetime

# Sample data with 20 items (14 matches, 6 mismatches)
SAMPLE_DATA = {
    'analyzed_data': [
        # 14 Perfect matches
        {
            'Invoice_Number': 'INV-001',
            'PO_Number': 'PO-001',
            'Product_ID': 'PROD-A',
            'Quantity_Inv': 100,
            'Quantity_PO': 100,
            'Price_Inv': 50.00,
            'Price_PO': 50.00,
            'Line_Total_Inv': 5000.00,
            'Line_Total_PO': 5000.00,
            'Has_Mismatch': False,
            'Match_Type': 'Perfect Match'
        },
        # 3 Quantity mismatches
        {
            'Invoice_Number': 'INV-015',
            'PO_Number': 'PO-015',
            'Product_ID': 'PROD-X',
            'Quantity_Inv': 75,
            'Quantity_PO': 50,
            'Price_Inv': 25.00,
            'Price_PO': 25.00,
            'Line_Total_Inv': 1875.00,
            'Line_Total_PO': 1250.00,
            'Has_Mismatch': True,
            'Match_Type': 'Mismatch: Quantity'
        },
        {
            'Invoice_Number': 'INV-016',
            'PO_Number': 'PO-016',
            'Product_ID': 'PROD-Y',
            'Quantity_Inv': 30,
            'Quantity_PO': 50,
            'Price_Inv': 25.00,
            'Price_PO': 25.00,
            'Line_Total_Inv': 750.00,
            'Line_Total_PO': 1250.00,
            'Has_Mismatch': True,
            'Match_Type': 'Mismatch: Quantity'
        }
    ],
    'match_report': {
        'total_items': 20,
        'perfect_matches': 14,
        'mismatched_items': 6,
        'action_summary': {
            'total_refund_needed': 625.00,
            'total_payment_needed': 500.00,
            'items_to_ship': 25
        }
    }
}

# Initialize session state
if 'reconciliation_result' not in st.session_state:
    st.session_state.reconciliation_result = SAMPLE_DATA

def main():
    st.title("Invoice-PO Reconciliation Dashboard")
    
    result = st.session_state.reconciliation_result
    
    # Summary Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Items", result['match_report']['total_items'])
    with col2:
        st.metric("Perfect Matches", result['match_report']['perfect_matches'], "✅")
    with col3:
        st.metric("Mismatches", result['match_report']['mismatched_items'], "⚠️")
    
    st.markdown("---")
    
    # Data Analysis
    if result.get('analyzed_data'):
        df = pd.DataFrame(result['analyzed_data'])
        
        if len(df) > 0:
            # Split data into matches and mismatches
            matched_data = df[~df['Has_Mismatch']]
            mismatched_data = df[df['Has_Mismatch']]

            # Display columns
            display_cols = ['Invoice_Number', 'PO_Number', 'Product_ID', 
                          'Quantity_Inv', 'Quantity_PO', 'Price_Inv', 'Price_PO',
                          'Line_Total_Inv', 'Line_Total_PO', 'Match_Type']

            # 1. Perfect Matches Section
            st.markdown("### ✅ Perfect Matches")
            if not matched_data.empty:
                st.dataframe(matched_data[display_cols], use_container_width=True)
            else:
                st.info("No perfect matches found")

            # 2. Mismatches Section
            st.markdown("### ⚠️ Mismatches - Action Required")
            if not mismatched_data.empty:
                for _, row in mismatched_data.iterrows():
                    qty_diff = row['Quantity_Inv'] - row['Quantity_PO']
                    st.markdown(f"""
                    **Invoice #{row['Invoice_Number']} - PO #{row['PO_Number']}**
                    - Product: {row['Product_ID']}
                    - Invoiced Quantity: {row['Quantity_Inv']} units
                    - PO Quantity: {row['Quantity_PO']} units
                    - Difference: {abs(qty_diff)} units {'over-invoiced' if qty_diff > 0 else 'under-invoiced'}
                    """)
                    if qty_diff > 0:
                        st.error(f"🔄 Action Required: Process refund for {abs(qty_diff)} units")
                    else:
                        st.warning(f"💰 Action Required: Request payment for {abs(qty_diff)} units")
                    st.markdown("---")
            else:
                st.success("No mismatches found!")

if __name__ == "__main__":
    main()