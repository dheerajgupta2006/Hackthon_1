"""
Sample Data Generator
Creates realistic invoice and PO data for testing
"""
import pandas as pd
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import random
from datetime import datetime, timedelta

from config import settings


class SampleDataGenerator:
    """Generate sample invoices and POs for testing"""
    
    def __init__(self):
        self.vendors = [
            'TechCorp Inc',
            'GreenVendor Ltd',
            'SupplyChain Co',
            'EcoProducts',
            'InnovateTech Solutions'
        ]
        
        self.products = [
            ('ABC12345', 'Laptop Computer', 10.50),
            ('XYZ67890', 'Office Chair', 25.00),
            ('DEF11111', 'Desk Lamp', 15.75),
            ('GHI22222', 'Monitor Stand', 50.00),
            ('JKL33333', 'Keyboard', 8.99),
            ('MNO44444', 'Mouse', 5.50),
            ('PQR55555', 'USB Cable', 3.25),
            ('STU66666', 'Notebook', 2.99)
        ]
    
    def generate_po_data(self, num_pos: int = 10) -> pd.DataFrame:
        """Generate sample PO data"""
        data = []
        
        for i in range(num_pos):
            po_number = f"PO-2025-{str(i+1).zfill(3)}"
            vendor = random.choice(self.vendors)
            product_id, product_name, base_price = random.choice(self.products)
            quantity = random.randint(10, 100)
            unit_price = base_price * random.uniform(0.9, 1.1)
            total = quantity * unit_price
            date = (datetime.now() - timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d')
            
            data.append({
                'PO_Number': po_number,
                'Product_ID': product_id,
                'Product_Name': product_name,
                'Vendor_Name': vendor,
                'Quantity': quantity,
                'Unit_Price': round(unit_price, 2),
                'Total_Amount': round(total, 2),
                'Date': date,
                'Status': 'Approved'
            })
        
        df = pd.DataFrame(data)
        
        # Save to CSV
        output_path = settings.PO_REPOSITORY_DIR / "sample_pos.csv"
        df.to_csv(output_path, index=False)
        print(f"✓ Generated {len(df)} POs: {output_path}")
        
        return df
    
    def generate_invoice_pdf(self, 
                            invoice_num: str,
                            po_number: str,
                            vendor: str,
                            items: list,
                            output_path: Path,
                            introduce_mismatch: bool = False):
        """Generate a sample invoice PDF"""
        
        c = canvas.Canvas(str(output_path), pagesize=letter)
        width, height = letter
        
        # Header
        c.setFont("Helvetica-Bold", 20)
        c.drawString(1*inch, height - 1*inch, "INVOICE")
        
        # Invoice details
        c.setFont("Helvetica", 12)
        c.drawString(1*inch, height - 1.5*inch, f"Invoice #: {invoice_num}")
        c.drawString(1*inch, height - 1.8*inch, f"PO #: {po_number}")
        c.drawString(1*inch, height - 2.1*inch, f"Vendor: {vendor}")
        c.drawString(1*inch, height - 2.4*inch, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
        
        # Line items header
        y_position = height - 3*inch
        c.setFont("Helvetica-Bold", 11)
        c.drawString(1*inch, y_position, "Product ID")
        c.drawString(2.5*inch, y_position, "Quantity")
        c.drawString(3.5*inch, y_position, "Unit Price")
        c.drawString(5*inch, y_position, "Total")
        
        # Line items
        c.setFont("Helvetica", 10)
        y_position -= 0.3*inch
        
        total_amount = 0
        for item in items:
            product_id = item['product_id']
            quantity = item['quantity']
            unit_price = item['unit_price']
            
            # Introduce mismatch if requested
            if introduce_mismatch and random.random() > 0.5:
                quantity = int(quantity * random.uniform(0.8, 1.2))
            
            line_total = quantity * unit_price
            total_amount += line_total
            
            c.drawString(1*inch, y_position, product_id)
            c.drawString(2.5*inch, y_position, str(quantity))
            c.drawString(3.5*inch, y_position, f"${unit_price:.2f}")
            c.drawString(5*inch, y_position, f"${line_total:.2f}")
            
            y_position -= 0.25*inch
        
        # Total
        y_position -= 0.3*inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(4*inch, y_position, "TOTAL:")
        c.drawString(5*inch, y_position, f"${total_amount:.2f}")
        
        # Footer
        c.setFont("Helvetica", 8)
        c.drawString(1*inch, 1*inch, "Thank you for your business!")
        
        c.save()
        print(f"✓ Generated invoice PDF: {output_path}")
    
    def generate_sample_invoices(self, num_invoices: int = 5, mismatch_rate: float = 0.3):
        """Generate sample invoice PDFs"""
        
        # First generate PO data
        po_df = self.generate_po_data(num_invoices)
        
        # Generate invoices based on POs
        for i in range(num_invoices):
            po_row = po_df.iloc[i]
            
            invoice_num = f"INV-2025-{str(i+481).zfill(4)}"
            po_number = po_row['PO_Number']
            vendor = po_row['Vendor_Name']
            
            items = [{
                'product_id': po_row['Product_ID'],
                'quantity': po_row['Quantity'],
                'unit_price': po_row['Unit_Price']
            }]
            
            # Randomly introduce mismatches
            introduce_mismatch = random.random() < mismatch_rate
            
            output_path = settings.INVOICE_DIR / f"{invoice_num}.pdf"
            
            self.generate_invoice_pdf(
                invoice_num,
                po_number,
                vendor,
                items,
                output_path,
                introduce_mismatch
            )
        
        print(f"\n✓ Generated {num_invoices} sample invoices")
        print(f"✓ Mismatch rate: {mismatch_rate*100:.0f}%")


# Run generator
if __name__ == "__main__":
    print("Generating sample data...\n")
    
    generator = SampleDataGenerator()
    generator.generate_sample_invoices(num_invoices=10, mismatch_rate=0.3)
    
    print("\n✅ Sample data generation complete!")
