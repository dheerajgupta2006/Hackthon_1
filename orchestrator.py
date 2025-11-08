"""
LANGGRAPH SUPERVISOR ORCHESTRATOR
Manages parallel and sequential execution of 6 agents
Async processing with state management
"""
import asyncio
from typing import Dict, List, TypedDict, Annotated
from datetime import datetime
import pandas as pd

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage

from agents.agent1_extraction import ExtractionAgent
from agents.agent2_retrieval import RetrievalAgent
from agents.agent3_matching import MatchingAgent
from agents.agent4_validation import ValidationAgent
from agents.agent5_audit import AuditAgent
from agents.agent6_extension import ExtensionAgent

from config import settings


class WorkflowState(TypedDict):
    """State object for the workflow"""
    file_paths: List[str]
    user_id: str
    session_id: str
    
    # Agent outputs
    extracted_df: pd.DataFrame
    enriched_df: pd.DataFrame
    analyzed_df: pd.DataFrame
    match_report: Dict
    validation_result: Dict
    audit_result: Dict
    sustainability_result: Dict
    
    # Metadata
    start_time: str
    end_time: str
    status: str
    errors: List[str]


class InvoicePOOrchestrator:
    """
    LangGraph-based orchestrator for 6-agent reconciliation system
    Manages parallel execution of Audit (Agent 5) and Extension (Agent 6)
    """
    
    def __init__(self):
        """Initialize orchestrator with all agents"""
        print("Initializing Invoice-PO Reconciliation Orchestrator...")
        
        # Initialize all agents
        self.agent1 = ExtractionAgent()
        self.agent2 = RetrievalAgent()
        self.agent3 = MatchingAgent()
        self.agent4 = ValidationAgent()
        self.agent5 = AuditAgent()
        self.agent6 = ExtensionAgent()
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        
        print("✓ Orchestrator initialized with 6 agents")
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow"""
        # Create state graph
        workflow = StateGraph(WorkflowState)
        
        # Add nodes for each agent
        workflow.add_node("extract", self._run_extraction)
        workflow.add_node("retrieve", self._run_retrieval)
        workflow.add_node("match", self._run_matching)
        workflow.add_node("validate", self._run_validation)
        workflow.add_node("parallel_analysis", self._run_parallel_analysis)
        
        # Define edges (sequential flow)
        workflow.set_entry_point("extract")
        workflow.add_edge("extract", "retrieve")
        workflow.add_edge("retrieve", "match")
        workflow.add_edge("match", "validate")
        workflow.add_edge("validate", "parallel_analysis")
        workflow.add_edge("parallel_analysis", END)
        
        return workflow.compile()
    
    def _run_extraction(self, state: WorkflowState) -> WorkflowState:
        """Run Agent 1: Extraction"""
        try:
            extracted_df = self.agent1.process(state['file_paths'])
            state['extracted_df'] = extracted_df
            state['status'] = 'extraction_complete'
        except Exception as e:
            state['errors'].append(f"Extraction error: {str(e)}")
            state['status'] = 'error'
        
        return state
    
    def _run_retrieval(self, state: WorkflowState) -> WorkflowState:
        """Run Agent 2: Retrieval"""
        try:
            enriched_df = self.agent2.process(state['extracted_df'])
            state['enriched_df'] = enriched_df
            state['status'] = 'retrieval_complete'
        except Exception as e:
            state['errors'].append(f"Retrieval error: {str(e)}")
            state['status'] = 'error'
        
        return state
    
    def _run_matching(self, state: WorkflowState) -> WorkflowState:
        """Run Agent 3: Matching"""
        try:
            analyzed_df, match_report = self.agent3.process(state['enriched_df'])
            state['analyzed_df'] = analyzed_df
            state['match_report'] = match_report
            state['status'] = 'matching_complete'
        except Exception as e:
            state['errors'].append(f"Matching error: {str(e)}")
            state['status'] = 'error'
        
        return state
    
    def _run_validation(self, state: WorkflowState) -> WorkflowState:
        """Run Agent 4: Validation"""
        try:
            validation_result = self.agent4.process(
                state['analyzed_df'],
                state['match_report'],
                state['user_id'],
                state['session_id']
            )
            state['validation_result'] = validation_result
            state['status'] = 'validation_complete'
        except Exception as e:
            state['errors'].append(f"Validation error: {str(e)}")
            state['status'] = 'error'
        
        return state
    
    def _run_parallel_analysis(self, state: WorkflowState) -> WorkflowState:
        """Run Agent 5 and Agent 6 (simplified sequential execution for stability)"""
        try:
            print("Running Agent 5: Audit...")
            # Run Agent 5
            try:
                audit_result = self.agent5.process(
                    state['analyzed_df'],
                    state['match_report'],
                    state['validation_result']
                )
                state['audit_result'] = audit_result
                print("✓ Agent 5 complete")
            except Exception as e:
                print(f"Agent 5 error (non-critical): {str(e)}")
                state['audit_result'] = {'status': 'error', 'message': str(e)}
            
            print("Running Agent 6: Sustainability...")
            # Run Agent 6
            try:
                sustainability_result = self.agent6.process(state['analyzed_df'])
                state['sustainability_result'] = sustainability_result
                print("✓ Agent 6 complete")
            except Exception as e:
                print(f"Agent 6 error (non-critical): {str(e)}")
                state['sustainability_result'] = {'status': 'error', 'message': str(e)}
            
            state['status'] = 'complete'
            state['end_time'] = datetime.now().isoformat()
            
        except Exception as e:
            print(f"Parallel analysis error: {str(e)}")
            state['errors'].append(f"Parallel analysis error: {str(e)}")
            state['status'] = 'error'
        
        return state
    
    def reconcile(self, 
                 file_paths: List[str],
                 user_id: str = "user_001",
                 session_id: str = None) -> Dict:
        """
        Main reconciliation method
        
        Args:
            file_paths: List of invoice/PO file paths
            user_id: User identifier
            session_id: Session identifier (auto-generated if None)
        
        Returns:
            Complete reconciliation result
        """
        if session_id is None:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"\n{'='*70}")
        print("INVOICE-PO RECONCILIATION ORCHESTRATOR")
        print(f"{'='*70}")
        print(f"User: {user_id}")
        print(f"Session: {session_id}")
        print(f"Files: {len(file_paths)}")
        print(f"{'='*70}\n")
        
        # Initialize state
        initial_state: WorkflowState = {
            'file_paths': file_paths,
            'user_id': user_id,
            'session_id': session_id,
            'extracted_df': pd.DataFrame(),
            'enriched_df': pd.DataFrame(),
            'analyzed_df': pd.DataFrame(),
            'match_report': {},
            'validation_result': {},
            'audit_result': {},
            'sustainability_result': {},
            'start_time': datetime.now().isoformat(),
            'end_time': '',
            'status': 'started',
            'errors': []
        }
        
        # Run workflow
        try:
            final_state = self.workflow.invoke(initial_state)
            
            # Calculate runtime
            start = datetime.fromisoformat(final_state['start_time'])
            end = datetime.fromisoformat(final_state['end_time']) if final_state['end_time'] else datetime.now()
            runtime = (end - start).total_seconds()
            
            # Compile final result
            result = {
                'status': final_state['status'],
                'runtime_seconds': runtime,
                'session_id': session_id,
                'user_id': user_id,
                
                # Data
                'analyzed_data': final_state['analyzed_df'].to_dict('records'),
                
                # Reports
                'match_report': final_state['match_report'],
                'validation_result': final_state['validation_result'],
                'audit_result': final_state['audit_result'],
                'sustainability_result': final_state['sustainability_result'],
                
                # Metadata
                'start_time': final_state['start_time'],
                'end_time': final_state['end_time'],
                'errors': final_state['errors']
            }
            
            print(f"\n{'='*70}")
            print("RECONCILIATION COMPLETE")
            print(f"{'='*70}")
            print(f"Status: {result['status']}")
            print(f"Runtime: {runtime:.2f} seconds")
            print(f"Total items: {final_state['match_report'].get('total_items', 0)}")
            print(f"Mismatches: {final_state['match_report'].get('mismatched_items', 0)}")
            print(f"Points earned: {final_state['validation_result'].get('points_earned', 0)}")
            print(f"Green score: {final_state['sustainability_result'].get('avg_green_score', 0):.1f}/10")
            print(f"{'='*70}\n")
            
            return result
            
        except Exception as e:
            print(f"\n❌ Orchestration error: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'session_id': session_id
            }


# Test function
if __name__ == "__main__":
    # Create orchestrator
    orchestrator = InvoicePOOrchestrator()
    
    # Test with sample files
    test_files = [
        str(settings.INVOICE_DIR / "sample_invoice.pdf")
    ]
    
    # Run reconciliation
    result = orchestrator.reconcile(test_files)
    
    # Print summary
    print("\n=== RECONCILIATION SUMMARY ===")
    print(f"Status: {result['status']}")
    print(f"Runtime: {result.get('runtime_seconds', 0):.2f}s")
    
    if 'match_report' in result:
        print(f"\nMatch Report:")
        print(f"  Total items: {result['match_report'].get('total_items', 0)}")
        print(f"  Perfect matches: {result['match_report'].get('perfect_matches', 0)}")
        print(f"  Mismatches: {result['match_report'].get('mismatched_items', 0)}")
