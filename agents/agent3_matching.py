"""
AGENT 3: MATCHING AGENT
Compares Invoice vs PO fields using Pandas
Generates natural language mismatch alerts
Predictive ML risk scoring using scikit-learn
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import pickle
from pathlib import Path

from config import settings


class MatchingAgent:
    """Agent 3: Matches invoices with POs and detects discrepancies"""
    
    def __init__(self):
        """Initialize matching agent with ML model"""
        self.scaler = StandardScaler()
        self.risk_model = LogisticRegression(random_state=42)
        self.model_trained = False
        
        # Try to load pre-trained model
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained risk scoring model if available"""
        model_path = settings.DATA_DIR / "risk_model.pkl"
        scaler_path = settings.DATA_DIR / "risk_scaler.pkl"
        
        try:
            if model_path.exists() and scaler_path.exists():
                with open(model_path, 'rb') as f:
                    self.risk_model = pickle.load(f)
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                self.model_trained = True
                print("✓ Loaded pre-trained risk model")
        except Exception as e:
            print(f"Could not load model: {str(e)}")
            self._train_default_model()
    
    def _train_default_model(self):
        """Train a default risk model with synthetic data"""
        # Create synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        # Features: qty_diff_pct, price_diff_pct, total_diff_pct, missing_po
        X = np.random.randn(n_samples, 4)
        
        # Labels: high risk if any difference > 10% or missing PO
        y = ((np.abs(X[:, 0]) > 0.1) | 
             (np.abs(X[:, 1]) > 0.1) | 
             (np.abs(X[:, 2]) > 0.1) | 
             (X[:, 3] > 0)).astype(int)
        
        # Train model
        X_scaled = self.scaler.fit_transform(X)
        self.risk_model.fit(X_scaled, y)
        self.model_trained = True
        
        # Save model
        try:
            with open(settings.DATA_DIR / "risk_model.pkl", 'wb') as f:
                pickle.dump(self.risk_model, f)
            with open(settings.DATA_DIR / "risk_scaler.pkl", 'wb') as f:
                pickle.dump(self.scaler, f)
        except Exception as e:
            print(f"Could not save model: {str(e)}")
    
    def compare_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compare invoice and PO fields to detect mismatches
        
        Args:
            df: Enriched DataFrame from Agent 2
        
        Returns:
            DataFrame with comparison results and flags
        """
        result_df = df.copy()
        
        # Calculate differences
        result_df['Quantity_Diff'] = result_df['Quantity_Inv'] - result_df['Quantity_PO']
        result_df['Price_Diff'] = result_df['Price_Inv'] - result_df['Price_PO']
        result_df['Total_Diff'] = result_df['Line_Total_Inv'] - result_df['Line_Total_PO']
        
        # Calculate percentage differences
        result_df['Quantity_Diff_Pct'] = (
            result_df['Quantity_Diff'] / result_df['Quantity_PO'].replace(0, 1) * 100
        )
        result_df['Price_Diff_Pct'] = (
            result_df['Price_Diff'] / result_df['Price_PO'].replace(0, 1) * 100
        )
        result_df['Total_Diff_Pct'] = (
            result_df['Total_Diff'] / result_df['Line_Total_PO'].replace(0, 1) * 100
        )
        
        # Flag mismatches (tolerance: 1%)
        tolerance = 1.0
        result_df['Quantity_Mismatch'] = np.abs(result_df['Quantity_Diff_Pct']) > tolerance
        result_df['Price_Mismatch'] = np.abs(result_df['Price_Diff_Pct']) > tolerance
        result_df['Total_Mismatch'] = np.abs(result_df['Total_Diff_Pct']) > tolerance
        
        # Overall mismatch flag
        result_df['Has_Mismatch'] = (
            result_df['Quantity_Mismatch'] | 
            result_df['Price_Mismatch'] | 
            result_df['Total_Mismatch']
        )
        
        # Missing PO flag
        result_df['Missing_PO'] = (
            (result_df['PO_Number'] == 'UNKNOWN') | 
            (result_df['PO_Number'].isna())
        )
        
        return result_df
    
    def generate_alerts(self, df: pd.DataFrame) -> List[str]:
        """
        Generate natural language alerts for mismatches with actionable recommendations
        
        Args:
            df: DataFrame with comparison results
        
        Returns:
            List of alert messages with actions
        """
        alerts = []
        
        for idx, row in df.iterrows():
            invoice_num = row['Invoice_Number']
            product_id = row['Product_ID']
            po_num = row['PO_Number']
            
            # Missing PO alert
            if row['Missing_PO']:
                alerts.append(
                    f"⚠️ Invoice #{invoice_num} (Product {product_id}) is MISSING a PO number. "
                    f"Please provide a valid PO number."
                )
                continue
            
            # Quantity mismatch with actionable recommendations
            if row['Quantity_Mismatch']:
                qty_inv = int(row['Quantity_Inv'])
                qty_po = int(row['Quantity_PO'])
                qty_diff = int(row['Quantity_Diff'])
                price = row['Price_Inv']
                amount_diff = abs(qty_diff * price)
                
                if qty_diff > 0:
                    # Invoiced MORE than PO (customer received less than paid for)
                    alerts.append(
                        f"⚠️ OVERPAYMENT: Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Invoiced: {qty_inv} units | PO Ordered: {qty_po} units\n"
                        f"   Customer paid for {qty_diff} extra units (${amount_diff:.2f})\n"
                        f"   📋 ACTION REQUIRED:\n"
                        f"      Option 1: REFUND ${amount_diff:.2f} to customer\n"
                        f"      Option 2: SHIP remaining {qty_diff} units to customer"
                    )
                else:
                    # Invoiced LESS than PO (customer paid less than ordered)
                    qty_unpaid = abs(qty_diff)
                    alerts.append(
                        f"⚠️ UNDERPAYMENT: Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Invoiced: {qty_inv} units | PO Ordered: {qty_po} units\n"
                        f"   Customer only paid for {qty_inv} units, ordered {qty_po} units\n"
                        f"   Missing payment: {qty_unpaid} units (${amount_diff:.2f})\n"
                        f"   📋 ACTION REQUIRED:\n"
                        f"      Option 1: REQUEST payment of ${amount_diff:.2f} for {qty_unpaid} units\n"
                        f"      Option 2: ADJUST PO to match invoice quantity ({qty_inv} units)"
                    )
            
            # Price mismatch with action
            if row['Price_Mismatch']:
                price_diff = row['Price_Diff']
                qty = int(row['Quantity_Inv'])
                total_impact = abs(price_diff * qty)
                
                if price_diff > 0:
                    alerts.append(
                        f"⚠️ PRICE OVERCHARGE: Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Invoice Price: ${row['Price_Inv']:.2f} | PO Price: ${row['Price_PO']:.2f}\n"
                        f"   Overcharged by ${abs(price_diff):.2f} per unit\n"
                        f"   Total impact: ${total_impact:.2f} for {qty} units\n"
                        f"   📋 ACTION: REFUND ${total_impact:.2f} to customer"
                    )
                else:
                    alerts.append(
                        f"⚠️ PRICE UNDERCHARGE: Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Invoice Price: ${row['Price_Inv']:.2f} | PO Price: ${row['Price_PO']:.2f}\n"
                        f"   Undercharged by ${abs(price_diff):.2f} per unit\n"
                        f"   Total impact: ${total_impact:.2f} for {qty} units\n"
                        f"   📋 ACTION: REQUEST additional payment of ${total_impact:.2f}"
                    )
            
            # Total mismatch
            if row['Total_Mismatch'] and not (row['Quantity_Mismatch'] or row['Price_Mismatch']):
                total_diff = row['Total_Diff']
                if total_diff > 0:
                    alerts.append(
                        f"⚠️ Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Line Total Mismatch: Invoice ${row['Line_Total_Inv']:.2f} | PO ${row['Line_Total_PO']:.2f}\n"
                        f"   📋 ACTION: REFUND ${abs(total_diff):.2f}"
                    )
                else:
                    alerts.append(
                        f"⚠️ Invoice #{invoice_num} (Product {product_id}, PO {po_num})\n"
                        f"   Line Total Mismatch: Invoice ${row['Line_Total_Inv']:.2f} | PO ${row['Line_Total_PO']:.2f}\n"
                        f"   📋 ACTION: REQUEST payment of ${abs(total_diff):.2f}"
                    )
            
            # Perfect match
            if not row['Has_Mismatch'] and not row['Missing_PO']:
                alerts.append(
                    f"✅ Invoice #{invoice_num} (Product {product_id}, PO {po_num}) "
                    f"matches perfectly! No action needed."
                )
        
        return alerts
    
    def calculate_risk_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate risk scores using ML model
        
        Args:
            df: DataFrame with comparison results
        
        Returns:
            DataFrame with risk scores added
        """
        if not self.model_trained:
            self._train_default_model()
        
        result_df = df.copy()
        
        # Prepare features for risk scoring
        features = []
        for idx, row in result_df.iterrows():
            feature_vector = [
                row['Quantity_Diff_Pct'] / 100.0,  # Normalize to 0-1 range
                row['Price_Diff_Pct'] / 100.0,
                row['Total_Diff_Pct'] / 100.0,
                1.0 if row['Missing_PO'] else 0.0
            ]
            features.append(feature_vector)
        
        X = np.array(features)
        X_scaled = self.scaler.transform(X)
        
        # Predict risk probabilities
        try:
            risk_probs = self.risk_model.predict_proba(X_scaled)[:, 1]
            result_df['Risk_Score'] = risk_probs
        except Exception as e:
            # Fallback: calculate risk based on differences
            print(f"ML model prediction failed: {str(e)}, using fallback scoring")
            result_df['Risk_Score'] = (
                result_df['Quantity_Diff_Pct'].abs() / 100 * 0.4 +
                result_df['Price_Diff_Pct'].abs() / 100 * 0.4 +
                result_df['Missing_PO'].astype(float) * 0.2
            ).clip(0, 1)
        
        # Categorize risk
        result_df['Risk_Level'] = pd.cut(
            result_df['Risk_Score'],
            bins=[0, 0.3, 0.7, 1.0],
            labels=['low_risk', 'medium_risk', 'high_risk']
        )
        
        return result_df
    
    def generate_match_report(self, df: pd.DataFrame, alerts: List[str]) -> Dict:
        """
        Generate comprehensive match report with action summary
        
        Args:
            df: DataFrame with all analysis
            alerts: List of alert messages
        
        Returns:
            Dictionary with report summary and actionable insights
        """
        total_items = len(df)
        mismatched_items = df['Has_Mismatch'].sum()
        missing_po_items = df['Missing_PO'].sum()
        perfect_matches = total_items - mismatched_items - missing_po_items
        
        avg_risk_score = df['Risk_Score'].mean()
        high_risk_items = (df['Risk_Level'] == 'high_risk').sum()
        
        # Calculate action summary
        total_refund_needed = 0.0
        total_payment_needed = 0.0
        items_to_ship = 0
        
        for idx, row in df.iterrows():
            if row['Has_Mismatch']:
                # Quantity discrepancies
                if row['Quantity_Mismatch']:
                    qty_diff = row['Quantity_Diff']
                    amount = abs(qty_diff * row['Price_Inv'])
                    if qty_diff > 0:
                        total_refund_needed += amount
                        items_to_ship += abs(int(qty_diff))
                    else:
                        total_payment_needed += amount
                
                # Price discrepancies
                if row['Price_Mismatch']:
                    price_diff = row['Price_Diff']
                    qty = row['Quantity_Inv']
                    amount = abs(price_diff * qty)
                    if price_diff > 0:
                        total_refund_needed += amount
                    else:
                        total_payment_needed += amount
        
        report = {
            'total_items': int(total_items),
            'perfect_matches': int(perfect_matches),
            'mismatched_items': int(mismatched_items),
            'missing_po_items': int(missing_po_items),
            'avg_risk_score': float(avg_risk_score),
            'high_risk_items': int(high_risk_items),
            'alerts': alerts,
            'mismatch_rate': float(mismatched_items / total_items * 100) if total_items > 0 else 0.0,
            'action_summary': {
                'total_refund_needed': float(total_refund_needed),
                'total_payment_needed': float(total_payment_needed),
                'items_to_ship': int(items_to_ship)
            }
        }
        
        return report
    
    def process(self, enriched_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Main processing method
        
        Args:
            enriched_df: DataFrame from Agent 2
        
        Returns:
            Tuple of (analyzed DataFrame, match report)
        """
        print(f"\n{'='*60}")
        print("AGENT 3: MATCHING AGENT - Starting")
        print(f"{'='*60}")
        
        # Compare fields
        compared_df = self.compare_fields(enriched_df)
        
        # Generate alerts
        alerts = self.generate_alerts(compared_df)
        
        # Calculate risk scores
        final_df = self.calculate_risk_scores(compared_df)
        
        # Generate report
        report = self.generate_match_report(final_df, alerts)
        
        print(f"\n✓ Analyzed {report['total_items']} line items")
        print(f"✓ Perfect matches: {report['perfect_matches']}")
        print(f"✓ Mismatches: {report['mismatched_items']}")
        print(f"✓ Missing POs: {report['missing_po_items']}")
        print(f"✓ Average risk score: {report['avg_risk_score']:.2f}")
        print(f"{'='*60}\n")
        
        return final_df, report


# Test function
if __name__ == "__main__":
    # Create sample data
    sample_data = pd.DataFrame([
        {
            'Invoice_Number': 'INV-2025-0481',
            'PO_Number': 'PO-2025-001',
            'Product_ID': 'ABC12345',
            'Quantity_Inv': 50,
            'Quantity_PO': 45,
            'Price_Inv': 10.50,
            'Price_PO': 10.50,
            'Line_Total_Inv': 525.00,
            'Line_Total_PO': 472.50,
            'similarity_score': 0.95,
            'vendor_name': 'TechCorp Inc'
        }
    ])
    
    agent = MatchingAgent()
    result_df, report = agent.process(sample_data)
    
    print("\nAlerts:")
    for alert in report['alerts']:
        print(alert)
