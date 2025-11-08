"""
AGENT 6: EXTENSION AGENT
Sustainability scoring for vendors
Green vendor recommendations
RAG on green_vendors.csv
Eco-badge and environmental impact analysis
"""
import pandas as pd
from typing import Dict, List, Optional
import google.generativeai as genai
from pathlib import Path

from config import settings


class ExtensionAgent:
    """Agent 6: Provides sustainability scoring and recommendations"""
    
    def __init__(self):
        """Initialize extension agent with green vendor database"""
        # Initialize Gemini
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.gemini_model = None
        
        # Load green vendors database
        self.green_vendors = self._load_green_vendors()
        
        print(f"✓ Loaded {len(self.green_vendors)} green vendors")
    
    def _load_green_vendors(self) -> pd.DataFrame:
        """Load green vendors database"""
        green_vendor_path = settings.DATA_DIR / "green_vendors.csv"
        
        if green_vendor_path.exists():
            try:
                return pd.read_csv(green_vendor_path)
            except Exception as e:
                print(f"Error loading green vendors: {str(e)}")
                return self._create_sample_green_vendors()
        else:
            return self._create_sample_green_vendors()
    
    def _create_sample_green_vendors(self) -> pd.DataFrame:
        """Create sample green vendors database"""
        sample_data = {
            'vendor_name': [
                'GreenVendor Ltd',
                'EcoProducts',
                'SustainableSupply Co',
                'TechCorp Inc',
                'SupplyChain Co'
            ],
            'sustainability_score': [9.2, 8.7, 8.5, 6.5, 5.8],
            'carbon_neutral': [True, True, True, False, False],
            'renewable_energy': [True, True, False, True, False],
            'eco_certifications': [
                'ISO 14001, B Corp',
                'ISO 14001, Fair Trade',
                'ISO 14001',
                'Energy Star',
                'None'
            ],
            'recycled_materials_pct': [85, 75, 70, 30, 15],
            'waste_reduction_pct': [90, 80, 75, 40, 25]
        }
        
        df = pd.DataFrame(sample_data)
        
        # Save for future use
        try:
            df.to_csv(settings.DATA_DIR / "green_vendors.csv", index=False)
        except Exception as e:
            print(f"Could not save green vendors: {str(e)}")
        
        return df
    
    def get_vendor_sustainability_score(self, vendor_name: str) -> Dict:
        """
        Get sustainability score for a vendor
        
        Args:
            vendor_name: Name of the vendor
        
        Returns:
            Sustainability information dictionary
        """
        # Search in green vendors database
        matches = self.green_vendors[
            self.green_vendors['vendor_name'].str.lower() == vendor_name.lower()
        ]
        
        if not matches.empty:
            vendor_data = matches.iloc[0]
            return {
                'vendor_name': vendor_data['vendor_name'],
                'sustainability_score': float(vendor_data['sustainability_score']),
                'carbon_neutral': bool(vendor_data['carbon_neutral']),
                'renewable_energy': bool(vendor_data['renewable_energy']),
                'eco_certifications': vendor_data['eco_certifications'],
                'recycled_materials_pct': int(vendor_data['recycled_materials_pct']),
                'waste_reduction_pct': int(vendor_data['waste_reduction_pct']),
                'eco_badge': self._get_eco_badge(vendor_data['sustainability_score'])
            }
        else:
            # Unknown vendor - use default low score
            return {
                'vendor_name': vendor_name,
                'sustainability_score': 5.0,
                'carbon_neutral': False,
                'renewable_energy': False,
                'eco_certifications': 'Unknown',
                'recycled_materials_pct': 0,
                'waste_reduction_pct': 0,
                'eco_badge': '🟡 BRONZE'
            }
    
    def _get_eco_badge(self, score: float) -> str:
        """Get eco badge based on sustainability score"""
        if score >= 9.0:
            return '🟢 PLATINUM'
        elif score >= 8.0:
            return '🟢 GOLD'
        elif score >= 7.0:
            return '🟡 SILVER'
        elif score >= 6.0:
            return '🟡 BRONZE'
        else:
            return '🔴 BASIC'
    
    def analyze_sustainability(self, df: pd.DataFrame) -> Dict:
        """
        Analyze sustainability across all vendors in the dataset
        
        Args:
            df: Analyzed DataFrame with vendor information
        
        Returns:
            Sustainability analysis report
        """
        if 'vendor_name' not in df.columns:
            return {
                'avg_sustainability_score': 0.0,
                'vendor_scores': [],
                'recommendations': [],
                'message': 'Vendor information not available'
            }
        
        # Get unique vendors
        unique_vendors = df['vendor_name'].unique()
        
        vendor_scores = []
        for vendor in unique_vendors:
            if vendor and vendor != 'Unknown':
                score_data = self.get_vendor_sustainability_score(vendor)
                vendor_scores.append(score_data)
        
        # Calculate average
        if vendor_scores:
            avg_score = sum(v['sustainability_score'] for v in vendor_scores) / len(vendor_scores)
        else:
            avg_score = 0.0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(vendor_scores)
        
        return {
            'avg_sustainability_score': float(avg_score),
            'vendor_scores': vendor_scores,
            'recommendations': recommendations,
            'total_vendors_analyzed': len(vendor_scores)
        }
    
    def _generate_recommendations(self, vendor_scores: List[Dict]) -> List[str]:
        """Generate sustainability recommendations"""
        recommendations = []
        
        if not vendor_scores:
            return ["No vendor data available for sustainability analysis."]
        
        # Find low-scoring vendors
        low_score_vendors = [v for v in vendor_scores if v['sustainability_score'] < 7.0]
        
        if low_score_vendors:
            for vendor in low_score_vendors:
                # Find better alternatives
                alternatives = [
                    v for v in vendor_scores 
                    if v['sustainability_score'] > vendor['sustainability_score'] + 1.0
                ]
                
                if alternatives:
                    best_alt = max(alternatives, key=lambda x: x['sustainability_score'])
                    recommendations.append(
                        f"🌱 Consider switching from {vendor['vendor_name']} "
                        f"(score: {vendor['sustainability_score']:.1f}) to "
                        f"{best_alt['vendor_name']} "
                        f"(score: {best_alt['sustainability_score']:.1f}) "
                        f"for better sustainability."
                    )
        
        # Highlight top performers
        top_vendors = [v for v in vendor_scores if v['sustainability_score'] >= 8.5]
        if top_vendors:
            for vendor in top_vendors:
                recommendations.append(
                    f"✅ {vendor['vendor_name']} is an excellent sustainable choice "
                    f"with score {vendor['sustainability_score']:.1f}/10 "
                    f"({vendor['eco_badge']})"
                )
        
        if not recommendations:
            recommendations.append(
                "All vendors have moderate sustainability scores. "
                "Consider exploring certified green vendors for future purchases."
            )
        
        return recommendations
    
    def generate_ai_sustainability_insights(self, analysis: Dict) -> str:
        """
        Use Gemini to generate sustainability insights
        
        Args:
            analysis: Sustainability analysis result
        
        Returns:
            AI-generated insights
        """
        if not self.gemini_model:
            return "Enable Gemini API for AI-powered sustainability insights."
        
        try:
            vendor_summary = "\n".join([
                f"- {v['vendor_name']}: {v['sustainability_score']:.1f}/10 "
                f"({'Carbon Neutral' if v['carbon_neutral'] else 'Not Carbon Neutral'})"
                for v in analysis['vendor_scores']
            ])
            
            prompt = f"""
You are a sustainability consultant analyzing vendor environmental performance.

Vendor Sustainability Scores:
{vendor_summary}

Average Score: {analysis['avg_sustainability_score']:.1f}/10

Provide 3 specific, actionable insights to improve the organization's environmental impact 
through better vendor selection. Be concise and practical.
"""
            
            response = self.gemini_model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"AI insights error: {str(e)}")
            return "Could not generate AI insights at this time."
    
    def process(self, df: pd.DataFrame) -> Dict:
        """
        Main processing method
        
        Args:
            df: Final analyzed DataFrame with vendor information
        
        Returns:
            Sustainability analysis and recommendations
        """
        print(f"\n{'='*60}")
        print("AGENT 6: EXTENSION AGENT - Starting")
        print(f"{'='*60}")
        
        # Analyze sustainability
        analysis = self.analyze_sustainability(df)
        
        # Generate AI insights
        ai_insights = self.generate_ai_sustainability_insights(analysis)
        
        result = {
            'sustainability_analysis': analysis,
            'ai_insights': ai_insights,
            'avg_green_score': analysis['avg_sustainability_score'],
            'eco_recommendations': analysis['recommendations']
        }
        
        print(f"\n✓ Analyzed {analysis['total_vendors_analyzed']} vendors")
        print(f"✓ Average sustainability score: {analysis['avg_sustainability_score']:.1f}/10")
        print(f"✓ Generated {len(analysis['recommendations'])} recommendations")
        print(f"{'='*60}\n")
        
        return result


# Test function
if __name__ == "__main__":
    # Create sample data
    sample_df = pd.DataFrame([
        {
            'Invoice_Number': 'INV-2025-0481',
            'vendor_name': 'TechCorp Inc'
        },
        {
            'Invoice_Number': 'INV-2025-0482',
            'vendor_name': 'GreenVendor Ltd'
        }
    ])
    
    agent = ExtensionAgent()
    result = agent.process(sample_df)
    
    print("\nRecommendations:")
    for rec in result['eco_recommendations']:
        print(rec)
    
    print("\nAI Insights:")
    print(result['ai_insights'])
