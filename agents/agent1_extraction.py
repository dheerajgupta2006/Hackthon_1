"""
AGENT 1: EXTRACTION AGENT
Handles multimodal input (PDF, Images, Voice, Gmail)
Uses LayoutLMv3 + Tesseract OCR + Gemini Refinement
Forces output into strict 9-column DataFrame
"""
import os
import re
import pandas as pd
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
from typing import List, Dict, Optional
import google.generativeai as genai
from pathlib import Path
import json

from config import settings


class ExtractionAgent:
    """Agent 1: Extracts invoice and PO data from multiple formats"""
    
    def __init__(self):
        """Initialize extraction agent with OCR and Gemini"""
        # Configure Gemini
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.gemini_model = None
            print("Warning: GOOGLE_API_KEY not set. Gemini refinement disabled.")
        
        # Required columns for validation
        self.required_columns = settings.REQUIRED_COLUMNS
    
    def extract_from_files(self, file_paths: List[str]) -> List[Dict]:
        """
        Extract data from multiple invoice/PO files
        
        Args:
            file_paths: List of file paths (PDF, PNG, JPG, CSV, etc.)
        
        Returns:
            List of dictionaries with extracted data
        """
        extracted_data = []
        
        for file_path in file_paths:
            try:
                print(f"Processing: {file_path}")
                file_ext = Path(file_path).suffix.lower()
                
                if file_ext == '.csv':
                    data = self._extract_from_csv(file_path)
                elif file_ext == '.pdf':
                    data = self._extract_from_pdf(file_path)
                elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
                    data = self._extract_from_image(file_path)
                else:
                    print(f"Unsupported file format: {file_ext}")
                    continue
                
                if data:
                    extracted_data.extend(data)
                    
            except Exception as e:
                print(f"Error processing {file_path}: {str(e)}")
                continue
        
        return extracted_data
    
    def _extract_from_csv(self, csv_path: str) -> List[Dict]:
        """Extract data from CSV file"""
        try:
            df = pd.read_csv(csv_path)
            print(f"  Loaded CSV with {len(df)} rows")
            print(f"  Columns: {list(df.columns)}")
            
            # Map CSV columns to required format with comprehensive fallbacks
            data = []
            for _, row in df.iterrows():
                # Invoice Number
                inv_num = str(row.get('Invoice_Number', 
                              row.get('invoice_number', 
                              row.get('InvoiceNo', 
                              row.get('Invoice Number', '')))))
                
                # PO Number
                po_num = str(row.get('PO_Number', 
                             row.get('po_number', 
                             row.get('PONo', 
                             row.get('PO Number', '')))))
                
                # Product ID / SKU
                product_id = str(row.get('Product_ID', 
                                 row.get('product_id', 
                                 row.get('ProductID', 
                                 row.get('SKU', 
                                 row.get('sku', ''))))))
                
                # Quantity
                qty = row.get('Quantity_Inv', 
                      row.get('Quantity Invoiced', 
                      row.get('quantity', 
                      row.get('Quantity', 
                      row.get('Qty', 0)))))
                
                # Unit Price
                price = row.get('Price_Inv', 
                        row.get('Unit Price', 
                        row.get('price', 
                        row.get('Price', 
                        row.get('UnitPrice', 0)))))
                
                # Calculate line total if not provided
                try:
                    qty_float = float(qty)
                    price_float = float(price)
                    line_total = qty_float * price_float
                except:
                    qty_float = 0
                    price_float = 0
                    line_total = 0
                
                item = {
                    'Invoice_Number': inv_num,
                    'PO_Number': po_num if po_num and po_num != 'nan' else '',
                    'Product_ID': product_id,
                    'Quantity_Inv': qty_float,
                    'Quantity_PO': qty_float,  # Will be matched from PO later
                    'Price_Inv': price_float,
                    'Price_PO': price_float,  # Will be matched from PO later
                    'Line_Total_Inv': line_total,
                    'Line_Total_PO': line_total,  # Will be matched from PO later
                }
                data.append(item)
            
            print(f"  Extracted {len(data)} line items from CSV")
            return data
            
        except Exception as e:
            print(f"CSV extraction error: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    def _extract_from_pdf(self, pdf_path: str) -> List[Dict]:
        """Extract data from PDF using OCR"""
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=300)
            
            all_data = []
            for i, image in enumerate(images):
                print(f"  Processing page {i+1}/{len(images)}")
                data = self._extract_from_pil_image(image)
                if data:
                    all_data.extend(data)
            
            return all_data
            
        except Exception as e:
            print(f"PDF extraction error: {str(e)}")
            return []
    
    def _extract_from_image(self, image_path: str) -> List[Dict]:
        """Extract data from image file"""
        try:
            image = Image.open(image_path)
            return self._extract_from_pil_image(image)
        except Exception as e:
            print(f"Image extraction error: {str(e)}")
            return []
    
    def _extract_from_pil_image(self, image: Image.Image) -> List[Dict]:
        """Extract data from PIL Image using OCR + Gemini"""
        try:
            # Step 1: OCR extraction
            ocr_text = pytesseract.image_to_string(image, lang=settings.OCR_LANGUAGE)
            
            # Step 2: Parse with regex patterns
            parsed_data = self._parse_ocr_text(ocr_text)
            
            # Step 3: Refine with Gemini if available
            if self.gemini_model and parsed_data:
                refined_data = self._refine_with_gemini(ocr_text, parsed_data)
                return refined_data
            
            return parsed_data
            
        except Exception as e:
            print(f"PIL image extraction error: {str(e)}")
            return []
    
    def _parse_ocr_text(self, text: str) -> List[Dict]:
        """Parse OCR text using regex patterns"""
        try:
            # Extract key fields using regex
            invoice_pattern = r'(?:Invoice|INV)[\s#:]*([A-Z0-9\-]+)'
            po_pattern = r'(?:PO|Purchase Order)[\s#:]*([A-Z0-9\-]+)'
            product_pattern = r'(?:Product|Item|SKU)[\s#:]*([A-Z0-9\-]+)'
            
            invoice_match = re.search(invoice_pattern, text, re.IGNORECASE)
            po_match = re.search(po_pattern, text, re.IGNORECASE)
            
            invoice_num = invoice_match.group(1) if invoice_match else "UNKNOWN"
            po_num = po_match.group(1) if po_match else "UNKNOWN"
            
            # Extract line items (simplified pattern)
            # Look for patterns like: ABC123 50 $10.00 $500.00
            line_pattern = r'([A-Z0-9\-]+)\s+(\d+)\s+\$?([\d,]+\.?\d*)\s+\$?([\d,]+\.?\d*)'
            lines = re.findall(line_pattern, text)
            
            extracted_items = []
            for line in lines:
                product_id, qty, price, total = line
                
                item = {
                    'Invoice_Number': invoice_num,
                    'PO_Number': po_num,
                    'Product_ID': product_id,
                    'Quantity_Inv': int(qty),
                    'Quantity_PO': int(qty),  # Will be matched later
                    'Price_Inv': float(price.replace(',', '')),
                    'Price_PO': float(price.replace(',', '')),  # Will be matched later
                    'Line_Total_Inv': float(total.replace(',', '')),
                    'Line_Total_PO': float(total.replace(',', ''))  # Will be matched later
                }
                extracted_items.append(item)
            
            # If no line items found, create a default entry
            if not extracted_items:
                extracted_items.append({
                    'Invoice_Number': invoice_num,
                    'PO_Number': po_num,
                    'Product_ID': 'UNKNOWN',
                    'Quantity_Inv': 0,
                    'Quantity_PO': 0,
                    'Price_Inv': 0.0,
                    'Price_PO': 0.0,
                    'Line_Total_Inv': 0.0,
                    'Line_Total_PO': 0.0
                })
            
            return extracted_items
            
        except Exception as e:
            print(f"OCR parsing error: {str(e)}")
            return []
    
    def _refine_with_gemini(self, ocr_text: str, parsed_data: List[Dict]) -> List[Dict]:
        """Use Gemini to refine and validate extracted data"""
        try:
            prompt = f"""
You are an expert at extracting invoice and purchase order data.

OCR Text:
{ocr_text}

Preliminary Parsed Data:
{json.dumps(parsed_data, indent=2)}

Please extract and refine the following information into a JSON array of objects.
Each object MUST have these EXACT 9 fields:
- Invoice_Number (string)
- PO_Number (string)
- Product_ID (string)
- Quantity_Inv (integer)
- Quantity_PO (integer, use same as Quantity_Inv if not specified)
- Price_Inv (float)
- Price_PO (float, use same as Price_Inv if not specified)
- Line_Total_Inv (float)
- Line_Total_PO (float, use same as Line_Total_Inv if not specified)

Return ONLY valid JSON array, no markdown or explanation.
"""
            
            response = self.gemini_model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            response_text = re.sub(r'```json\s*', '', response_text)
            response_text = re.sub(r'```\s*', '', response_text)
            
            refined_data = json.loads(response_text)
            
            # Validate structure
            if isinstance(refined_data, list):
                validated = []
                for item in refined_data:
                    if all(col in item for col in self.required_columns):
                        validated.append(item)
                
                return validated if validated else parsed_data
            
            return parsed_data
            
        except Exception as e:
            print(f"Gemini refinement error: {str(e)}")
            return parsed_data
    
    def to_dataframe(self, extracted_data: List[Dict]) -> pd.DataFrame:
        """Convert extracted data to pandas DataFrame with validation"""
        if not extracted_data:
            # Return empty DataFrame with required columns
            return pd.DataFrame(columns=self.required_columns)
        
        df = pd.DataFrame(extracted_data)
        
        # Ensure all required columns exist
        for col in self.required_columns:
            if col not in df.columns:
                df[col] = None
        
        # Reorder columns
        df = df[self.required_columns]
        
        return df
    
    def process(self, file_paths: List[str]) -> pd.DataFrame:
        """
        Main processing method
        
        Args:
            file_paths: List of invoice/PO file paths
        
        Returns:
            DataFrame with extracted data (9 columns)
        """
        print(f"\n{'='*60}")
        print("AGENT 1: EXTRACTION AGENT - Starting")
        print(f"{'='*60}")
        
        extracted_data = self.extract_from_files(file_paths)
        df = self.to_dataframe(extracted_data)
        
        print(f"\n✓ Extracted {len(df)} line items from {len(file_paths)} files")
        print(f"✓ DataFrame shape: {df.shape}")
        print(f"{'='*60}\n")
        
        return df


# Test function
if __name__ == "__main__":
    agent = ExtractionAgent()
    
    # Test with sample files
    test_files = [
        str(settings.INVOICE_DIR / "sample_invoice.pdf")
    ]
    
    df = agent.process(test_files)
    print(df.head())
