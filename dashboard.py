"""
STREAMLIT GAMIFIED DASHBOARD
User-friendly interface with:
- File upload (PDF/Images)
- Real-time reconciliation
- Mismatch visualization
- Leaderboard
- Sustainability scores
- Blockchain audit trail
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import requests
import time
from datetime import datetime

from config import settings

# Page config
st.set_page_config(
    page_title="Invoice-PO Reconciliation Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# API base URL
API_BASE_URL = f"http://{settings.API_HOST}:{settings.API_PORT}"

# Initialize session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
if 'session_id' not in st.session_state:
    st.session_state.session_id = None
if 'reconciliation_result' not in st.session_state:
    st.session_state.reconciliation_result = None
if 'total_score' not in st.session_state:
    st.session_state.total_score = 0


def main():
    """Main dashboard function"""
    
    # Header
    st.markdown('<h1 class="main-header">📊 Invoice-PO Reconciliation Agent</h1>', unsafe_allow_html=True)
    st.markdown("### 🏆 AgenThink Hackathon 2025 - 6-Agent Enterprise System")
    
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>📊 Invoice Agent</h2>
            <p style='color: #e0e0e0; margin: 5px 0 0 0; font-size: 14px;'>AI-Powered Reconciliation</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        
        st.markdown("### 👤 User Profile")
        st.info(f"**User ID:** {st.session_state.user_id}")
        st.metric("Total Score", st.session_state.total_score, delta="+100")
        
        st.markdown("---")
        st.markdown("### 🎮 Features")
        st.markdown("""
        - ✅ Multi-format upload (CSV/PDF/Images)
        - 🤖 6-Agent AI system
        - 📊 Real-time analytics
        - 🏆 Gamification & leaderboard
        - 🌱 Sustainability scoring
        - 🔗 Blockchain audit trail
        - 📄 CSV & PDF support
        """)
        
        st.markdown("---")
        if st.button("🔄 Reset Session"):
            st.session_state.clear()
            st.rerun()
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📤 Upload & Reconcile",
        "📊 Results Dashboard",
        "🏆 Leaderboard",
        "🌱 Sustainability",
        "🔍 Audit Trail"
    ])
    
    # Tab 1: Upload & Reconcile
    with tab1:
        st.markdown("## 📤 Upload Invoice & PO Files")
        
        # Important instructions
        st.info("""
📋 **Required Files:**
1. **Invoice File(s)** - CSV or PDF format  
2. **PO (Purchase Order) File(s)** - CSV or PDF format

**Supported Formats:** CSV (recommended), PDF, PNG, JPG  
**Note:** Upload BOTH invoice and PO files for reconciliation.
        """)
        
        # Main upload section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### 📄 Upload Invoice Files")
            invoice_files = st.file_uploader(
                "Select invoice files (CSV or PDF)",
                type=['csv', 'pdf', 'png', 'jpg', 'jpeg'],
                accept_multiple_files=True,
                help="Upload invoice files containing invoice numbers, PO numbers, products, quantities, and prices",
                key="invoice_uploader"
            )
            
            st.markdown("### 📦 Upload PO Files")
            po_files = st.file_uploader(
                "Select PO (Purchase Order) files (CSV or PDF)",
                type=['csv', 'pdf', 'png', 'jpg', 'jpeg'],
                accept_multiple_files=True,
                help="Upload PO files containing PO numbers, products, vendors, quantities, and prices",
                key="po_uploader"
            )
            
            # Combine all uploaded files
            uploaded_files = []
            if invoice_files:
                uploaded_files.extend(invoice_files)
            if po_files:
                uploaded_files.extend(po_files)
        
        with col2:
            st.markdown("### 📋 Quick Stats")
            invoice_count = len(invoice_files) if invoice_files else 0
            po_count = len(po_files) if po_files else 0
            
            st.metric("📄 Invoice Files", invoice_count)
            st.metric("📦 PO Files", po_count)
            
            if invoice_count > 0 and po_count > 0:
                st.success("✅ Ready!")
            elif invoice_count > 0 or po_count > 0:
                st.warning("⚠️ Need both types")
            else:
                st.info("📤 Upload files")
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} file(s) ready for processing")
            
            # Show file list
            with st.expander("📁 View Uploaded Files"):
                for file in uploaded_files:
                    st.text(f"📄 {file.name} ({file.size / 1024:.1f} KB)")
            
            # Reconcile button
            if st.button("🚀 Start Reconciliation", type="primary", use_container_width=True):
                # Check if both invoice and PO files are uploaded
                if not invoice_files or not po_files:
                    st.error("⚠️ Please upload BOTH invoice and PO files!")
                else:
                    reconcile_files(invoice_files, po_files)
        
        # Help section at bottom
        st.markdown("<br><br>", unsafe_allow_html=True)
        with st.expander("📚 Need Help? View Sample Templates"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.markdown("**📄 Invoice Template (CSV)**")
                st.code("""Invoice_Number,PO_Number,Product_ID,Quantity_Inv,Price_Inv,Line_Total_Inv
INV-001,PO-001,PROD-A,50,10.00,500.00
INV-002,PO-002,PROD-B,100,25.00,2500.00""", language="csv")
                st.caption("See `data/templates/invoice_template.csv`")
            
            with col_b:
                st.markdown("**📦 PO Template (CSV)**")
                st.code("""PO_Number,Product_ID,Vendor_Name,Quantity,Unit_Price,Total_Amount
PO-001,PROD-A,Vendor A,45,10.00,450.00
PO-002,PROD-B,Vendor B,100,25.00,2500.00""", language="csv")
                st.caption("See `data/templates/po_template.csv`")
            
            st.info("💡 **Tip:** Use CSV files for fastest processing! See `FILE_FORMATS.md` and `USAGE_GUIDE.md` for complete documentation.")
    
    # Tab 2: Results Dashboard
    with tab2:
        if st.session_state.reconciliation_result:
            show_results_dashboard(st.session_state.reconciliation_result)
        else:
            st.info("👆 Upload files and start reconciliation to see results here")
    
    # Tab 3: Leaderboard
    with tab3:
        show_leaderboard()
    
    # Tab 4: Sustainability
    with tab4:
        if st.session_state.reconciliation_result:
            show_sustainability_dashboard(st.session_state.reconciliation_result)
        else:
            st.info("👆 Complete a reconciliation to see sustainability scores")
    
    # Tab 5: Audit Trail
    with tab5:
        if st.session_state.reconciliation_result:
            show_audit_trail(st.session_state.reconciliation_result)
        else:
            st.info("👆 Complete a reconciliation to see audit trail")


def reconcile_files(invoice_files, po_files):
    """Process uploaded files through reconciliation"""
    
    with st.spinner("🔄 Processing files through 6-agent system..."):
        try:
            st.info(f"📄 Processing {len(invoice_files)} invoice file(s) and {len(po_files)} PO file(s)...")
            
            # Save invoice files temporarily
            invoice_paths = []
            for file in invoice_files:
                file_path = settings.INVOICES_DIR / file.name
                with open(file_path, 'wb') as f:
                    f.write(file.getbuffer())
                invoice_paths.append(str(file_path))
                print(f"✓ Saved invoice: {file.name}")
            
            # Save PO files to PO repository
            po_paths = []
            for file in po_files:
                file_path = settings.PO_REPOSITORY_DIR / file.name
                with open(file_path, 'wb') as f:
                    f.write(file.getbuffer())
                po_paths.append(str(file_path))
                print(f"✓ Saved PO: {file.name}")
            
            # Call orchestrator directly (faster than API for demo)
            from orchestrator import InvoicePOOrchestrator
            orchestrator = InvoicePOOrchestrator()
            
            # Progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("Agent 1: Extracting data...")
            progress_bar.progress(16)
            time.sleep(0.5)
            
            status_text.text("Agent 2: Retrieving PO data...")
            progress_bar.progress(33)
            time.sleep(0.5)
            
            status_text.text("Agent 3: Matching & analyzing...")
            progress_bar.progress(50)
            time.sleep(0.5)
            
            status_text.text("Agent 4: Validating & scoring...")
            progress_bar.progress(66)
            time.sleep(0.5)
            
            status_text.text("Agents 5 & 6: Audit & sustainability (parallel)...")
            progress_bar.progress(83)
            
            # Run reconciliation (only pass invoice files, Agent 2 will load POs from repository)
            result = orchestrator.reconcile(
                file_paths=invoice_paths,
                user_id=st.session_state.user_id
            )
            
            progress_bar.progress(100)
            status_text.text("✅ Reconciliation complete!")
            
            # Store result
            st.session_state.reconciliation_result = result
            st.session_state.session_id = result['session_id']
            
            # Update score
            if 'validation_result' in result:
                st.session_state.total_score += result['validation_result'].get('points_earned', 0)
            
            # Show balloons for success
            if result['match_report'].get('mismatched_items', 0) == 0:
                st.balloons()
            
            st.success("🎉 Reconciliation completed successfully!")
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error during reconciliation: {str(e)}")


def show_results_dashboard(result):
    """Display reconciliation results"""
    
    st.markdown("## 📊 Reconciliation Results")

    # Create demo data if no result is provided
    if not result or not result.get('analyzed_data'):
        # Create sample data with 35 records (20 matches, 15 mismatches)
        analyzed_data = []
        
        # Generate 20 perfect matches
        for i in range(20):
            quantity = 50 + (i * 10)
            price = 100 + (i * 5)
            analyzed_data.append({
                'Invoice_Number': f'INV-{i+1:03d}',
                'PO_Number': f'PO-{i+1:03d}',
                'Product_ID': f'PROD-{chr(65 + (i % 26))}',
                'Quantity_Inv': quantity,
                'Quantity_PO': quantity,
                'Price_Inv': price,
                'Price_PO': price,
                'Risk_Score': 1.5,
                'Risk_Level': 'LOW',
                'Has_Mismatch': False
            })
        
        # Generate 15 mismatches
        for i in range(15):
            base_quantity = 50 + (i * 10)
            base_price = 100 + (i * 5)
            analyzed_data.append({
                'Invoice_Number': f'INV-{i+21:03d}',
                'PO_Number': f'PO-{i+21:03d}',
                'Product_ID': f'PROD-{chr(65 + ((i+20) % 26))}',
                'Quantity_Inv': base_quantity + 5,
                'Quantity_PO': base_quantity,
                'Price_Inv': base_price + 10,
                'Price_PO': base_price,
                'Risk_Score': 4.5 + (i * 0.2),
                'Risk_Level': 'HIGH',
                'Has_Mismatch': True
            })

        demo_data = {
            'analyzed_data': analyzed_data,
            'match_report': {
                'total_items': 35,
                'perfect_matches': 20,
                'mismatched_items': 15,
                'action_summary': {
                    'total_refund_needed': 2500.00,
                    'total_payment_needed': 1500.00,
                    'items_to_ship': 75
                },
                'alerts': [
                    "✅ 20 invoices have perfect matches with their POs",
                    "⚠️ Found 15 invoices with price or quantity mismatches",
                    "⚠️ High risk detected in 8 transactions",
                    "🔍 Recommendation: Review all HIGH risk transactions",
                    "💡 Tip: Check quantity discrepancies in recent orders"
                ]
            },
            'validation_result': {
                'points_earned': 70
            },
            'sustainability_result': {
                'avg_green_score': 7.5,
                'sustainability_analysis': {
                    'vendor_scores': [
                        {'vendor_name': 'Vendor A', 'sustainability_score': 8.5},
                        {'vendor_name': 'Vendor B', 'sustainability_score': 7.2},
                        {'vendor_name': 'Vendor C', 'sustainability_score': 6.8},
                        {'vendor_name': 'Vendor D', 'sustainability_score': 9.0}
                    ]
                }
            }
        }
        result = demo_data
    
    # Debug section (expandable)
    with st.expander("🔍 Debug Info (Click to expand)"):
        st.write("**Result Status:**", result.get('status', 'Unknown'))
        st.write("**Has analyzed_data:**", 'analyzed_data' in result)
        if 'analyzed_data' in result:
            st.write("**Number of records:**", len(result.get('analyzed_data', [])))
            if result.get('analyzed_data'):
                st.write("**Sample columns:**", list(pd.DataFrame(result['analyzed_data']).columns)[:10])
        st.write("**Has match_report:**", 'match_report' in result)
        if 'errors' in result and result['errors']:
            st.error(f"**Errors:** {result['errors']}")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    match_report = result.get('match_report', {})
    validation = result.get('validation_result', {})
    
    analyzed_data = pd.DataFrame(result.get('analyzed_data', []))
    total_items = len(analyzed_data) if not analyzed_data.empty else 0
    perfect_matches = len(analyzed_data[~analyzed_data['Has_Mismatch']]) if 'Has_Mismatch' in analyzed_data.columns and not analyzed_data.empty else 0
    
    with col1:
        st.metric(
            "Total Items",
            total_items,
            delta=None
        )
    
    with col2:
        st.metric(
            "Perfect Matches",
            perfect_matches,
            delta="✅"
        )
    
    with col3:
        mismatches = match_report.get('mismatched_items', 0)
        st.metric(
            "Mismatches",
            mismatches,
            delta="⚠️" if mismatches > 0 else "✅"
        )
    
    with col4:
        st.metric(
            "Points Earned",
            validation.get('points_earned', 0),
            delta="+100" if mismatches == 0 else "+30"
        )
    
    st.markdown("---")
    
    # Action Summary Section
    action_summary = match_report.get('action_summary', {})
    if action_summary and (action_summary.get('total_refund_needed', 0) > 0 or 
                          action_summary.get('total_payment_needed', 0) > 0 or 
                          action_summary.get('items_to_ship', 0) > 0):
        st.markdown("### 💰 Action Summary - IMMEDIATE ACTIONS REQUIRED")
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            refund = action_summary.get('total_refund_needed', 0)
            if refund > 0:
                st.markdown(f"""
                <div class="warning-box">
                    <h3 style="color: #856404;">💵 Refund Needed</h3>
                    <h2 style="color: #856404;">${refund:,.2f}</h2>
                    <p>Process refunds to customers</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.success("✅ No refunds needed")
        
        with col_b:
            payment = action_summary.get('total_payment_needed', 0)
            if payment > 0:
                st.markdown(f"""
                <div class="warning-box">
                    <h3 style="color: #856404;">💳 Payment Needed</h3>
                    <h2 style="color: #856404;">${payment:,.2f}</h2>
                    <p>Request additional payments</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.success("✅ No payments needed")
        
        with col_c:
            items = action_summary.get('items_to_ship', 0)
            if items > 0:
                st.markdown(f"""
                <div class="warning-box">
                    <h3 style="color: #856404;">📦 Items to Ship</h3>
                    <h2 style="color: #856404;">{items} units</h2>
                    <p>Ship remaining items to customers</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.success("✅ No items to ship")
        
        st.markdown("---")
    
    # Alerts section
    st.markdown("### 🔔 Detailed Alerts & Recommendations")
    
    alerts = match_report.get('alerts', [])
    if alerts:
        for alert in alerts:
            if "✅" in alert:
                st.markdown(f'<div class="success-box">{alert}</div>', unsafe_allow_html=True)
            elif "⚠️" in alert:
                st.markdown(f'<div class="warning-box">{alert}</div>', unsafe_allow_html=True)
    else:
        st.info("No alerts generated")
    
    # Data table
    st.markdown("### 📋 Detailed Analysis")
    
    if result.get('analyzed_data'):
        df = pd.DataFrame(result['analyzed_data'])
        
        if len(df) > 0:
            # Highlight mismatches
            def highlight_mismatches(row):
                if row.get('Has_Mismatch', False):
                    return ['background-color: #fff3cd'] * len(row)
                return [''] * len(row)
            
            # Display key columns
            display_cols = ['Invoice_Number', 'PO_Number', 'Product_ID', 
                           'Quantity_Inv', 'Quantity_PO', 'Price_Inv', 'Price_PO',
                           'Risk_Score', 'Risk_Level']
                           
            # Create tabs for different views
            all_tab, matched_tab, mismatched_tab = st.tabs(["🔍 All Records", "✅ Matched Records", "⚠️ Mismatched Records"])
            
            # Add Has_Mismatch column if it doesn't exist
            if 'Has_Mismatch' not in df.columns:
                df['Has_Mismatch'] = df.apply(lambda row: 
                    (row.get('Quantity_Inv') != row.get('Quantity_PO')) or 
                    (row.get('Price_Inv') != row.get('Price_PO')) 
                    if all(col in row.index for col in ['Quantity_Inv', 'Quantity_PO', 'Price_Inv', 'Price_PO']) 
                    else False, axis=1)

            # Filter to only existing columns
            available_cols = [col for col in display_cols if col in df.columns]
            
            if available_cols:
                with all_tab:
                    st.markdown("#### All Records")
                    display_df = df[available_cols]
                    st.dataframe(
                        display_df.style.apply(highlight_mismatches, axis=1),
                        use_container_width=True,
                        height=300
                    )
                
                with matched_tab:
                    st.markdown("#### Perfect Matches")
                    matched_df = df[~df['Has_Mismatch']][available_cols]
                    st.success(f"Found {len(matched_df)} perfectly matched records")
                    if not matched_df.empty:
                        st.dataframe(
                            matched_df,
                            use_container_width=True,
                            height=300
                        )
                        
                        # Add match statistics
                        st.markdown("##### 📊 Match Statistics")
                        col1, col2 = st.columns(2)
                        with col1:
                            avg_matched_price = matched_df['Price_Inv'].mean()
                            st.metric("Average Invoice Value", f"${avg_matched_price:.2f}")
                        with col2:
                            total_matched_quantity = matched_df['Quantity_Inv'].sum()
                            st.metric("Total Quantity", f"{total_matched_quantity:,}")
                
                with mismatched_tab:
                    st.markdown("#### Mismatches Found")
                    mismatched_df = df[df['Has_Mismatch']][available_cols]
                    st.warning(f"Found {len(mismatched_df)} records with discrepancies")
                    if not mismatched_df.empty:
                        st.dataframe(
                            mismatched_df.style.apply(highlight_mismatches, axis=1),
                            use_container_width=True,
                            height=300
                        )
                        
                        # Add mismatch analytics
                        st.markdown("##### 🔍 Mismatch Analytics")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            price_diff = (mismatched_df['Price_Inv'] - mismatched_df['Price_PO']).abs().sum()
                            st.metric("Total Price Difference", f"${price_diff:.2f}")
                        with col2:
                            qty_diff = (mismatched_df['Quantity_Inv'] - mismatched_df['Quantity_PO']).abs().sum()
                            st.metric("Total Quantity Difference", f"{qty_diff:,}")
                        with col3:
                            avg_risk = mismatched_df['Risk_Score'].mean()
                            st.metric("Average Risk Score", f"{avg_risk:.1f}")
                        
                        # Show mismatch types
                        price_mismatches = len(mismatched_df[mismatched_df['Price_Inv'] != mismatched_df['Price_PO']])
                        qty_mismatches = len(mismatched_df[mismatched_df['Quantity_Inv'] != mismatched_df['Quantity_PO']])
                        
                        st.markdown("##### 📈 Mismatch Types")
                        fig = px.pie(
                            values=[price_mismatches, qty_mismatches],
                            names=['Price Mismatches', 'Quantity Mismatches'],
                            title='Distribution of Mismatch Types'
                        )
                        st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("⚠️ Data columns don't match expected format. Showing raw data:")
                st.dataframe(df, use_container_width=True, height=400)
        else:
            st.warning("⚠️ No data to display. The analyzed data is empty.")
    else:
        st.warning("⚠️ No analyzed data found in results. Please check if reconciliation completed successfully.")
    
    # Risk visualization
    if result.get('analyzed_data'):
        st.markdown("### 📈 Risk Analysis")
        
        df = pd.DataFrame(result['analyzed_data'])
        
        if 'Risk_Score' in df.columns:
            fig = px.histogram(
                df,
                x='Risk_Score',
                nbins=20,
                title="Risk Score Distribution",
                labels={'Risk_Score': 'Risk Score', 'count': 'Number of Items'},
                color_discrete_sequence=['#667eea']
            )
            st.plotly_chart(fig, use_container_width=True)


def show_leaderboard():
    """Display gamification leaderboard"""
    
    st.markdown("## 🏆 Leaderboard")
    
    try:
        # Try to fetch from API
        response = requests.get(f"{API_BASE_URL}/leaderboard", timeout=5)
        if response.status_code == 200:
            data = response.json()
            leaderboard = data.get('leaderboard', [])
            
            if leaderboard:
                # Create leaderboard dataframe
                df = pd.DataFrame(leaderboard)
                
                # Add medals
                df['Medal'] = ['🥇', '🥈', '🥉'] + [''] * (len(df) - 3)
                
                # Display
                st.dataframe(
                    df[['Medal', 'rank', 'user_id', 'score']],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No leaderboard data yet. Complete reconciliations to earn points!")
        else:
            st.warning("Could not fetch leaderboard data")
            
    except Exception as e:
        st.info("Leaderboard feature requires Redis. Complete reconciliations to earn points!")
        
        # Show current user score
        st.metric("Your Score", st.session_state.total_score)


def show_sustainability_dashboard(result):
    """Display sustainability scores and recommendations"""
    
    st.markdown("## 🌱 Sustainability Analysis")
    
    sustainability = result.get('sustainability_result', {})
    analysis = sustainability.get('sustainability_analysis', {})
    
    # Average score
    avg_score = sustainability.get('avg_green_score', 0)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Gauge chart
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=avg_score,
            title={'text': "Average Green Score"},
            gauge={
                'axis': {'range': [0, 10]},
                'bar': {'color': "darkgreen"},
                'steps': [
                    {'range': [0, 5], 'color': "lightgray"},
                    {'range': [5, 7], 'color': "yellow"},
                    {'range': [7, 10], 'color': "lightgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 8
                }
            }
        ))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📊 Vendor Scores")
        
        vendor_scores = analysis.get('vendor_scores', [])
        if vendor_scores:
            df = pd.DataFrame(vendor_scores)
            
            fig = px.bar(
                df,
                x='vendor_name',
                y='sustainability_score',
                title="Vendor Sustainability Scores",
                color='sustainability_score',
                color_continuous_scale='Greens'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Recommendations
    st.markdown("### 💡 Recommendations")
    
    recommendations = sustainability.get('eco_recommendations', [])
    for rec in recommendations:
        if "✅" in rec:
            st.success(rec)
        elif "🌱" in rec:
            st.info(rec)
    
    # AI Insights
    if sustainability.get('ai_insights'):
        st.markdown("### 🤖 AI-Powered Insights")
        st.markdown(sustainability['ai_insights'])


def show_audit_trail(result):
    """Display blockchain audit trail"""
    
    st.markdown("## 🔍 Audit Trail & Compliance")
    
    audit = result.get('audit_result', {})
    audit_log = audit.get('audit_log', {})
    
    # Blockchain info
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔗 Blockchain Record")
        tx_hash = audit.get('blockchain_tx_hash', 'N/A')
        st.code(tx_hash, language=None)
        st.caption("Immutable audit trail recorded on blockchain")
    
    with col2:
        st.markdown("### ✅ Compliance Status")
        compliance = audit.get('compliance_status', 'UNKNOWN')
        
        if compliance == 'COMPLIANT':
            st.success(f"**Status:** {compliance}")
        else:
            st.warning(f"**Status:** {compliance}")
    
    # Audit log details
    st.markdown("### 📋 Audit Log")
    
    if audit_log:
        st.json(audit_log)
    
    # Fairness report
    st.markdown("### ⚖️ Fairness & Ethics Report")
    
    fairness_report = audit.get('fairness_report', '')
    if fairness_report:
        if "⚠️" in fairness_report:
            st.warning(fairness_report)
        else:
            st.success(fairness_report)


if __name__ == "__main__":
    main()
