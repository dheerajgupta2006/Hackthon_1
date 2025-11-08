"""
AGENT 2: RETRIEVAL AGENT
RAG-based retrieval using FAISS/Chroma vector stores
Searches PO repository and historical data
Returns top-3 matching POs with similarity scores
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from pathlib import Path
import pickle
import json

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings as ChromaSettings
from cachetools import TTLCache

from config import settings


class RetrievalAgent:
    """Agent 2: Retrieves matching POs using RAG and vector search"""
    
    def __init__(self):
        """Initialize retrieval agent with embeddings and vector store"""
        print("Initializing Retrieval Agent...")
        
        # Load embedding model
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
        # Initialize Chroma vector store
        self.chroma_client = chromadb.Client(ChromaSettings(
            persist_directory=str(settings.CHROMA_PERSIST_DIR),
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection("po_repository")
        except:
            self.collection = self.chroma_client.create_collection(
                name="po_repository",
                metadata={"description": "Purchase Order Repository"}
            )
        
        # Cache for embeddings (5 min TTL)
        self.cache = TTLCache(maxsize=1000, ttl=300)
        
        # Load PO repository
        self.po_data = self._load_po_repository()
        
        print(f"✓ Loaded {len(self.po_data)} POs into vector store")
    
    def _load_po_repository(self) -> pd.DataFrame:
        """Load PO repository from CSV/Excel files"""
        po_files = list(settings.PO_REPOSITORY_DIR.glob("*.csv")) + \
                   list(settings.PO_REPOSITORY_DIR.glob("*.xlsx"))
        
        if not po_files:
            print("Warning: No PO files found. Creating sample data.")
            return self._create_sample_po_data()
        
        all_pos = []
        for po_file in po_files:
            try:
                if po_file.suffix == '.csv':
                    df = pd.read_csv(po_file)
                else:
                    df = pd.read_excel(po_file)
                
                # Normalize column names
                df = self._normalize_po_columns(df)
                all_pos.append(df)
                print(f"  Loaded {len(df)} PO records from {po_file.name}")
            except Exception as e:
                print(f"Error loading {po_file}: {str(e)}")
        
        if all_pos:
            return pd.concat(all_pos, ignore_index=True)
        else:
            return self._create_sample_po_data()
    
    def _normalize_po_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize PO column names to standard format"""
        column_mapping = {}
        
        for col in df.columns:
            col_lower = col.lower().replace(' ', '_')
            if 'po' in col_lower and 'number' in col_lower:
                column_mapping[col] = 'PO_Number'
            elif 'sku' in col_lower or ('product' in col_lower and 'id' in col_lower):
                column_mapping[col] = 'Product_ID'
            elif 'vendor' in col_lower or 'supplier' in col_lower:
                column_mapping[col] = 'Vendor_Name'
            elif 'quantity' in col_lower and 'order' in col_lower:
                column_mapping[col] = 'Quantity'
            elif 'quantity' in col_lower:
                column_mapping[col] = 'Quantity'
            elif 'unit' in col_lower and 'price' in col_lower:
                column_mapping[col] = 'Unit_Price'
            elif 'price' in col_lower:
                column_mapping[col] = 'Unit_Price'
            elif 'date' in col_lower:
                column_mapping[col] = 'Date'
            elif 'status' in col_lower or 'approval' in col_lower:
                column_mapping[col] = 'Status'
        
        df = df.rename(columns=column_mapping)
        
        # Calculate Total_Amount if not present
        if 'Total_Amount' not in df.columns and 'Quantity' in df.columns and 'Unit_Price' in df.columns:
            df['Total_Amount'] = df['Quantity'] * df['Unit_Price']
        
        return df
    
    def _create_sample_po_data(self) -> pd.DataFrame:
        """Create empty PO data - NO DEMO DATA"""
        print("⚠️ WARNING: No PO files found in repository!")
        print("   Please upload PO files via the dashboard.")
        # Return empty DataFrame with correct structure
        return pd.DataFrame(columns=[
            'PO_Number', 'Product_ID', 'Vendor_Name', 
            'Quantity', 'Unit_Price', 'Total_Amount', 
            'Date', 'Status'
        ])
    
    def index_po_repository(self, force_reindex=False):
        """Index PO repository into vector store with batch processing"""
        # Check if already indexed
        current_count = self.collection.count()
        if current_count > 0 and not force_reindex:
            print(f"✓ Vector store already contains {current_count} PO records (skipping re-index)")
            return
        
        print(f"Indexing {len(self.po_data)} PO records into vector store...")
        
        documents = []
        metadatas = []
        ids = []
        
        # Batch processing for large datasets
        batch_size = 1000
        total_rows = len(self.po_data)
        
        for idx, row in self.po_data.iterrows():
            # Create searchable text
            doc_text = f"PO Number: {row.get('PO_Number', 'N/A')} " \
                      f"Product: {row.get('Product_ID', 'N/A')} " \
                      f"Vendor: {row.get('Vendor_Name', 'N/A')} " \
                      f"Quantity: {row.get('Quantity', 0)} " \
                      f"Price: {row.get('Unit_Price', 0)}"
            
            documents.append(doc_text)
            metadatas.append(row.to_dict())
            ids.append(f"po_{idx}")
            
            # Add in batches to show progress
            if len(documents) >= batch_size:
                self.collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                print(f"  Indexed {idx + 1}/{total_rows} records...")
                documents = []
                metadatas = []
                ids = []
        
        # Add remaining documents
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
        
        print(f"✓ Indexed {total_rows} PO records into vector store")
    
    def retrieve_matching_pos(self, 
                             po_number: str, 
                             product_id: str, 
                             top_k: int = 3) -> List[Dict]:
        """
        Retrieve top-k matching POs using vector similarity
        
        Args:
            po_number: PO number to search
            product_id: Product ID to search
            top_k: Number of results to return
        
        Returns:
            List of matching PO dictionaries with similarity scores
        """
        # Create query
        query = f"PO Number: {po_number} Product: {product_id}"
        
        # Check cache
        cache_key = f"{po_number}_{product_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Query vector store
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )
            
            matches = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    match = metadata.copy()
                    match['similarity_score'] = 1.0 - results['distances'][0][i]
                    matches.append(match)
            
            # Cache results
            self.cache[cache_key] = matches
            
            return matches
            
        except Exception as e:
            print(f"Retrieval error: {str(e)}")
            return []
    
    def enrich_invoice_data(self, invoice_df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich invoice data with retrieved PO information
        
        Args:
            invoice_df: DataFrame from Agent 1
        
        Returns:
            Enriched DataFrame with PO data filled in
        """
        enriched_rows = []
        
        for idx, row in invoice_df.iterrows():
            po_number = row['PO_Number']
            product_id = row['Product_ID']
            
            # Retrieve matching POs
            matches = self.retrieve_matching_pos(po_number, product_id, top_k=1)
            
            if matches and matches[0]['similarity_score'] > 0.7:
                # Use best match to fill PO data
                best_match = matches[0]
                
                row['Quantity_PO'] = best_match.get('Quantity', row['Quantity_Inv'])
                row['Price_PO'] = best_match.get('Unit_Price', row['Price_Inv'])
                row['Line_Total_PO'] = row['Quantity_PO'] * row['Price_PO']
                row['similarity_score'] = best_match['similarity_score']
                row['vendor_name'] = best_match.get('Vendor_Name', 'Unknown')
            else:
                # No good match found
                row['similarity_score'] = 0.0
                row['vendor_name'] = 'Unknown'
            
            enriched_rows.append(row)
        
        return pd.DataFrame(enriched_rows)
    
    def process(self, invoice_df: pd.DataFrame) -> pd.DataFrame:
        """
        Main processing method
        
        Args:
            invoice_df: DataFrame from Agent 1
        
        Returns:
            Enriched DataFrame with PO data
        """
        print(f"\n{'='*60}")
        print("AGENT 2: RETRIEVAL AGENT - Starting")
        print(f"{'='*60}")
        
        # Index repository if empty (with optimized check)
        self.index_po_repository(force_reindex=False)
        
        # Enrich invoice data
        enriched_df = self.enrich_invoice_data(invoice_df)
        
        print(f"\n✓ Retrieved and matched {len(enriched_df)} line items")
        print(f"✓ Average similarity score: {enriched_df['similarity_score'].mean():.2f}")
        print(f"{'='*60}\n")
        
        return enriched_df


# Test function
if __name__ == "__main__":
    from agent1_extraction import ExtractionAgent
    
    # Test pipeline
    agent1 = ExtractionAgent()
    agent2 = RetrievalAgent()
    
    # Create sample invoice data
    sample_invoice = pd.DataFrame([{
        'Invoice_Number': 'INV-2025-0481',
        'PO_Number': 'PO-2025-001',
        'Product_ID': 'ABC12345',
        'Quantity_Inv': 50,
        'Quantity_PO': 0,
        'Price_Inv': 10.50,
        'Price_PO': 0,
        'Line_Total_Inv': 525.00,
        'Line_Total_PO': 0
    }])
    
    enriched = agent2.process(sample_invoice)
    print(enriched)
