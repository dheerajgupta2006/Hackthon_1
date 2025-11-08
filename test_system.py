"""
System Integration Test
Tests all 6 agents and orchestrator
"""
import sys
from pathlib import Path
import pandas as pd

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.agent1_extraction import ExtractionAgent
from agents.agent2_retrieval import RetrievalAgent
from agents.agent3_matching import MatchingAgent
from agents.agent4_validation import ValidationAgent
from agents.agent5_audit import AuditAgent
from agents.agent6_extension import ExtensionAgent
from orchestrator import InvoicePOOrchestrator
from config import settings


def test_agent1():
    """Test Agent 1: Extraction"""
    print("\n" + "="*70)
    print("TEST: Agent 1 - Extraction Agent")
    print("="*70)
    
    try:
        agent = ExtractionAgent()
        
        # Create test data
        test_data = [{
            'Invoice_Number': 'INV-TEST-001',
            'PO_Number': 'PO-TEST-001',
            'Product_ID': 'TEST123',
            'Quantity_Inv': 10,
            'Quantity_PO': 10,
            'Price_Inv': 5.00,
            'Price_PO': 5.00,
            'Line_Total_Inv': 50.00,
            'Line_Total_PO': 50.00
        }]
        
        df = agent.to_dataframe(test_data)
        
        assert len(df) == 1
        assert all(col in df.columns for col in settings.REQUIRED_COLUMNS)
        
        print("✅ Agent 1 test passed")
        return True
        
    except Exception as e:
        print(f"❌ Agent 1 test failed: {str(e)}")
        return False


def test_agent2():
    """Test Agent 2: Retrieval"""
    print("\n" + "="*70)
    print("TEST: Agent 2 - Retrieval Agent")
    print("="*70)
    
    try:
        agent = RetrievalAgent()
        
        # Create test invoice data
        test_df = pd.DataFrame([{
            'Invoice_Number': 'INV-TEST-001',
            'PO_Number': 'PO-2025-001',
            'Product_ID': 'ABC12345',
            'Quantity_Inv': 50,
            'Quantity_PO': 0,
            'Price_Inv': 10.50,
            'Price_PO': 0,
            'Line_Total_Inv': 525.00,
            'Line_Total_PO': 0
        }])
        
        enriched_df = agent.process(test_df)
        
        assert 'similarity_score' in enriched_df.columns
        assert 'vendor_name' in enriched_df.columns
        
        print("✅ Agent 2 test passed")
        return True
        
    except Exception as e:
        print(f"❌ Agent 2 test failed: {str(e)}")
        return False


def test_agent3():
    """Test Agent 3: Matching"""
    print("\n" + "="*70)
    print("TEST: Agent 3 - Matching Agent")
    print("="*70)
    
    try:
        agent = MatchingAgent()
        
        # Create test data with mismatch
        test_df = pd.DataFrame([{
            'Invoice_Number': 'INV-TEST-001',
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
        }])
        
        result_df, report = agent.process(test_df)
        
        assert 'Risk_Score' in result_df.columns
        assert 'Has_Mismatch' in result_df.columns
        assert report['mismatched_items'] > 0
        assert len(report['alerts']) > 0
        
        print("✅ Agent 3 test passed")
        print(f"   Detected {report['mismatched_items']} mismatch(es)")
        return True
        
    except Exception as e:
        print(f"❌ Agent 3 test failed: {str(e)}")
        return False


def test_agent4():
    """Test Agent 4: Validation"""
    print("\n" + "="*70)
    print("TEST: Agent 4 - Validation Agent")
    print("="*70)
    
    try:
        agent = ValidationAgent()
        
        test_df = pd.DataFrame([{
            'Invoice_Number': 'INV-TEST-001',
            'PO_Number': 'PO-2025-001',
            'Product_ID': 'ABC12345',
            'Has_Mismatch': True,
            'Missing_PO': False,
            'Quantity_Mismatch': True,
            'Quantity_Inv': 50,
            'Quantity_PO': 45,
            'Risk_Score': 0.75
        }])
        
        test_report = {
            'total_items': 1,
            'perfect_matches': 0,
            'mismatched_items': 1,
            'missing_po_items': 0,
            'avg_risk_score': 0.75,
            'high_risk_items': 1,
            'alerts': ['Test alert']
        }
        
        result = agent.process(test_df, test_report, 'test_user', 'test_session')
        
        assert 'points_earned' in result
        assert 'clarification_prompts' in result
        assert result['points_earned'] > 0
        
        print("✅ Agent 4 test passed")
        print(f"   Points earned: {result['points_earned']}")
        return True
        
    except Exception as e:
        print(f"❌ Agent 4 test failed: {str(e)}")
        return False


def test_agent5():
    """Test Agent 5: Audit"""
    print("\n" + "="*70)
    print("TEST: Agent 5 - Audit Agent")
    print("="*70)
    
    try:
        agent = AuditAgent()
        
        test_df = pd.DataFrame([{
            'Invoice_Number': 'INV-TEST-001',
            'vendor_name': 'TechCorp Inc',
            'Price_Inv': 10.50,
            'Has_Mismatch': True
        }])
        
        test_report = {
            'total_items': 1,
            'perfect_matches': 0,
            'mismatched_items': 1,
            'missing_po_items': 0,
            'avg_risk_score': 0.75,
            'high_risk_items': 1,
            'alerts': ['Test alert']
        }
        
        test_validation = {'points_earned': 30}
        
        result = agent.process(test_df, test_report, test_validation)
        
        assert 'audit_log' in result
        assert 'bias_analysis' in result
        assert 'compliance_status' in result
        
        print("✅ Agent 5 test passed")
        print(f"   Compliance: {result['compliance_status']}")
        return True
        
    except Exception as e:
        print(f"❌ Agent 5 test failed: {str(e)}")
        return False


def test_agent6():
    """Test Agent 6: Extension"""
    print("\n" + "="*70)
    print("TEST: Agent 6 - Extension Agent")
    print("="*70)
    
    try:
        agent = ExtensionAgent()
        
        test_df = pd.DataFrame([
            {'Invoice_Number': 'INV-TEST-001', 'vendor_name': 'TechCorp Inc'},
            {'Invoice_Number': 'INV-TEST-002', 'vendor_name': 'GreenVendor Ltd'}
        ])
        
        result = agent.process(test_df)
        
        assert 'sustainability_analysis' in result
        assert 'avg_green_score' in result
        assert 'eco_recommendations' in result
        
        print("✅ Agent 6 test passed")
        print(f"   Avg green score: {result['avg_green_score']:.1f}/10")
        return True
        
    except Exception as e:
        print(f"❌ Agent 6 test failed: {str(e)}")
        return False


def test_orchestrator():
    """Test full orchestrator"""
    print("\n" + "="*70)
    print("TEST: Full Orchestrator")
    print("="*70)
    
    try:
        # Note: This requires actual files, so we'll skip if no sample data
        invoice_files = list(settings.INVOICE_DIR.glob("*.pdf"))
        
        if not invoice_files:
            print("⚠️ No sample invoices found. Run setup.py first.")
            print("   Skipping orchestrator test.")
            return True
        
        orchestrator = InvoicePOOrchestrator()
        
        # Test with first invoice
        result = orchestrator.reconcile(
            file_paths=[str(invoice_files[0])],
            user_id='test_user'
        )
        
        assert result['status'] in ['complete', 'error']
        assert 'match_report' in result
        assert 'validation_result' in result
        assert 'audit_result' in result
        assert 'sustainability_result' in result
        
        print("✅ Orchestrator test passed")
        print(f"   Status: {result['status']}")
        print(f"   Runtime: {result.get('runtime_seconds', 0):.2f}s")
        return True
        
    except Exception as e:
        print(f"❌ Orchestrator test failed: {str(e)}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print("INVOICE-PO RECONCILIATION SYSTEM - INTEGRATION TESTS")
    print("="*70)
    
    tests = [
        ("Agent 1: Extraction", test_agent1),
        ("Agent 2: Retrieval", test_agent2),
        ("Agent 3: Matching", test_agent3),
        ("Agent 4: Validation", test_agent4),
        ("Agent 5: Audit", test_agent5),
        ("Agent 6: Extension", test_agent6),
        ("Orchestrator", test_orchestrator)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"❌ {name} crashed: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, p in results if p)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("="*70)
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print("="*70 + "\n")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
