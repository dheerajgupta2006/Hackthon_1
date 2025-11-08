"""
AGENT 4: VALIDATION & INTERACTION AGENT
Gamification with points and leaderboard
Redis-based real-time collaboration
Gemini-powered clarification prompts
"""
import pandas as pd
from typing import Dict, List, Optional
import redis
import json
from datetime import datetime
import google.generativeai as genai

from config import settings


class ValidationAgent:
    """Agent 4: Validates results and manages gamification"""
    
    def __init__(self):
        """Initialize validation agent with Redis and Gemini"""
        # Initialize Redis client
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                decode_responses=True
            )
            self.redis_available = self.redis_client.ping()
            print("✓ Connected to Redis")
        except Exception as e:
            print(f"Warning: Redis not available: {str(e)}")
            self.redis_available = False
            self.redis_client = None
        
        # Initialize Gemini
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.gemini_model = None
    
    def calculate_points(self, report: Dict) -> int:
        """
        Calculate points based on reconciliation results
        
        Args:
            report: Match report from Agent 3
        
        Returns:
            Points earned
        """
        total_items = report.get('total_items', 0)
        mismatched_items = report.get('mismatched_items', 0)
        missing_po_items = report.get('missing_po_items', 0)
        
        # If no items, return 0 points
        if total_items == 0:
            return 0
        
        # Base points
        if mismatched_items == 0 and missing_po_items == 0:
            # Perfect reconciliation
            points = settings.POINTS_ZERO_MISMATCH * total_items
        else:
            # Partial reconciliation
            points = settings.POINTS_WITH_MISMATCH * total_items
        
        # Bonus for low risk
        if report.get('avg_risk_score', 1.0) < 0.3:
            points += 50
        
        return points
    
    def update_leaderboard(self, user_id: str, points: int, session_id: str) -> Dict:
        """
        Update user score in Redis leaderboard
        
        Args:
            user_id: User identifier
            points: Points to add
            session_id: Current session ID
        
        Returns:
            Leaderboard data
        """
        if not self.redis_available:
            return {
                'user_id': user_id,
                'total_score': points,
                'rank': 1,
                'leaderboard': []
            }
        
        try:
            # Update user score
            self.redis_client.zincrby('leaderboard', points, user_id)
            
            # Get user's total score
            total_score = int(self.redis_client.zscore('leaderboard', user_id) or 0)
            
            # Get user's rank (1-indexed)
            rank = self.redis_client.zrevrank('leaderboard', user_id)
            rank = rank + 1 if rank is not None else 1
            
            # Get top 10 leaderboard
            top_users = self.redis_client.zrevrange('leaderboard', 0, 9, withscores=True)
            leaderboard = [
                {'user_id': user, 'score': int(score)}
                for user, score in top_users
            ]
            
            # Store session data
            session_data = {
                'user_id': user_id,
                'points_earned': points,
                'total_score': total_score,
                'timestamp': datetime.now().isoformat()
            }
            self.redis_client.setex(
                f'session:{session_id}',
                3600,  # 1 hour expiry
                json.dumps(session_data)
            )
            
            return {
                'user_id': user_id,
                'points_earned': points,
                'total_score': total_score,
                'rank': rank,
                'leaderboard': leaderboard
            }
            
        except Exception as e:
            print(f"Leaderboard update error: {str(e)}")
            return {
                'user_id': user_id,
                'total_score': points,
                'rank': 1,
                'leaderboard': []
            }
    
    def generate_clarification_prompts(self, df: pd.DataFrame, report: Dict) -> List[str]:
        """
        Generate clarification prompts for problematic items
        
        Args:
            df: Analyzed DataFrame from Agent 3
            report: Match report
        
        Returns:
            List of clarification prompts
        """
        prompts = []
        
        # Get problematic items
        problematic = df[df['Has_Mismatch'] | df['Missing_PO']]
        
        for idx, row in problematic.iterrows():
            invoice_num = row['Invoice_Number']
            product_id = row['Product_ID']
            
            if row['Missing_PO']:
                prompts.append(
                    f"📋 Please provide a PO number for Invoice #{invoice_num} "
                    f"(Product ID: {product_id})"
                )
            elif row['Quantity_Mismatch']:
                prompts.append(
                    f"📋 Invoice #{invoice_num} shows quantity {int(row['Quantity_Inv'])} "
                    f"but PO shows {int(row['Quantity_PO'])}. Please confirm the correct quantity."
                )
            elif row['Price_Mismatch']:
                prompts.append(
                    f"📋 Invoice #{invoice_num} shows price ${row['Price_Inv']:.2f} "
                    f"but PO shows ${row['Price_PO']:.2f}. Please confirm the correct price."
                )
        
        return prompts
    
    def generate_ai_recommendations(self, report: Dict) -> str:
        """
        Use Gemini to generate intelligent recommendations
        
        Args:
            report: Match report
        
        Returns:
            AI-generated recommendation text
        """
        if not self.gemini_model:
            return "Enable Gemini API for AI-powered recommendations."
        
        try:
            prompt = f"""
You are a financial analyst reviewing invoice-PO reconciliation results.

Summary:
- Total items: {report['total_items']}
- Perfect matches: {report['perfect_matches']}
- Mismatches: {report['mismatched_items']}
- Missing POs: {report['missing_po_items']}
- Average risk score: {report['avg_risk_score']:.2f}
- High risk items: {report['high_risk_items']}

Provide 3 concise, actionable recommendations to improve the reconciliation process.
Format as numbered list. Be specific and practical.
"""
            
            response = self.gemini_model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"AI recommendation error: {str(e)}")
            return "Could not generate recommendations at this time."
    
    def validate_and_interact(self, 
                             df: pd.DataFrame, 
                             report: Dict,
                             user_id: str = "user_001",
                             session_id: str = "session_001") -> Dict:
        """
        Main validation and interaction logic
        
        Args:
            df: Analyzed DataFrame from Agent 3
            report: Match report
            user_id: User identifier
            session_id: Session identifier
        
        Returns:
            Validation result with gamification data
        """
        # Calculate points
        points = self.calculate_points(report)
        
        # Update leaderboard
        leaderboard_data = self.update_leaderboard(user_id, points, session_id)
        
        # Generate clarification prompts
        prompts = self.generate_clarification_prompts(df, report)
        
        # Generate AI recommendations
        recommendations = self.generate_ai_recommendations(report)
        
        result = {
            'points_earned': points,
            'total_score': leaderboard_data['total_score'],
            'rank': leaderboard_data['rank'],
            'leaderboard': leaderboard_data['leaderboard'],
            'clarification_prompts': prompts,
            'ai_recommendations': recommendations,
            'requires_attention': len(prompts) > 0
        }
        
        return result
    
    def process(self, 
               df: pd.DataFrame, 
               report: Dict,
               user_id: str = "user_001",
               session_id: str = "session_001") -> Dict:
        """
        Main processing method
        
        Args:
            df: Analyzed DataFrame from Agent 3
            report: Match report
            user_id: User identifier
            session_id: Session identifier
        
        Returns:
            Validation and gamification result
        """
        print(f"\n{'='*60}")
        print("AGENT 4: VALIDATION & INTERACTION AGENT - Starting")
        print(f"{'='*60}")
        
        result = self.validate_and_interact(df, report, user_id, session_id)
        
        print(f"\n✓ Points earned: {result['points_earned']}")
        print(f"✓ Total score: {result['total_score']}")
        print(f"✓ Leaderboard rank: {result['rank']}")
        print(f"✓ Clarification prompts: {len(result['clarification_prompts'])}")
        print(f"{'='*60}\n")
        
        return result


# Test function
if __name__ == "__main__":
    # Create sample data
    sample_df = pd.DataFrame([
        {
            'Invoice_Number': 'INV-2025-0481',
            'PO_Number': 'PO-2025-001',
            'Product_ID': 'ABC12345',
            'Has_Mismatch': True,
            'Missing_PO': False,
            'Quantity_Mismatch': True,
            'Quantity_Inv': 50,
            'Quantity_PO': 45,
            'Price_Mismatch': False,
            'Risk_Score': 0.75
        }
    ])
    
    sample_report = {
        'total_items': 1,
        'perfect_matches': 0,
        'mismatched_items': 1,
        'missing_po_items': 0,
        'avg_risk_score': 0.75,
        'high_risk_items': 1
    }
    
    agent = ValidationAgent()
    result = agent.process(sample_df, sample_report)
    
    print("\nClarification Prompts:")
    for prompt in result['clarification_prompts']:
        print(prompt)
