# 📄 Supported File Formats Guide

## Overview

The Invoice-PO Reconciliation Agent supports **two types of input files**:
1. **Invoice Files** (CSV or PDF)
2. **PO (Purchase Order) Files** (CSV or PDF)

---

## 📥 Invoice Files

### **Format 1: CSV Invoice File**

**Required Columns:**
```csv
Invoice_Number,PO_Number,Product_ID,Quantity_Inv,Price_Inv,Line_Total_Inv
INV-2025-001,PO-2025-001,ABC12345,50,10.50,525.00
INV-2025-002,PO-2025-002,XYZ67890,100,25.00,2500.00
```

**Flexible Column Names (Auto-Mapped):**
- `Invoice_Number` or `invoice_number` or `InvoiceNo`
- `PO_Number` or `po_number` or `PONo`
- `Product_ID` or `product_id` or `ProductID` or `SKU`
- `Quantity_Inv` or `quantity` or `Quantity`
- `Price_Inv` or `price` or `Price` or `UnitPrice`
- `Line_Total_Inv` or `total` or `Total` or `LineTotal`

**Example Invoice CSV:**
```csv
InvoiceNo,PONo,ProductID,Quantity,UnitPrice,LineTotal
INV-2025-0481,PO-2025-001,ABC12345,50,10.50,525.00
INV-2025-0482,PO-2025-002,XYZ67890,100,25.00,2500.00
INV-2025-0483,PO-2025-003,DEF11111,75,15.75,1181.25
```

### **Format 2: PDF Invoice File**

**Supported:**
- Scanned invoices (OCR extraction)
- Digital invoices (text extraction)
- Multi-page invoices

**Requirements:**
- Clear, readable text
- Standard invoice format
- Contains: Invoice number, PO number, product details, quantities, prices

**Example Invoice PDF Structure:**
```
INVOICE #INV-2025-0481
PO Reference: PO-2025-001
Date: 2025-01-15

Item Description    Product ID    Quantity    Unit Price    Total
Widget A           ABC12345      50          $10.50        $525.00
```

---

## 📦 PO (Purchase Order) Files

### **Format 1: CSV PO File**

**Required Columns:**
```csv
PO_Number,Product_ID,Vendor_Name,Quantity,Unit_Price,Total_Amount,Date,Status
PO-2025-001,ABC12345,TechCorp Inc,45,10.50,472.50,2025-01-15,Approved
PO-2025-002,XYZ67890,GreenVendor Ltd,100,25.00,2500.00,2025-01-20,Approved
```

**Flexible Column Names (Auto-Mapped):**
- `PO_Number` or `po_number` or `PONo`
- `Product_ID` or `product_id` or `ProductID` or `SKU`
- `Vendor_Name` or `vendor` or `Supplier`
- `Quantity` or `quantity` or `Qty`
- `Unit_Price` or `price` or `Price`
- `Total_Amount` or `total` or `Total`

**Example PO CSV:**
```csv
PONo,ProductID,Vendor,Qty,Price,Total,OrderDate,Status
PO-2025-001,ABC12345,TechCorp Inc,45,10.50,472.50,2025-01-15,Approved
PO-2025-002,XYZ67890,GreenVendor Ltd,100,25.00,2500.00,2025-01-20,Approved
PO-2025-003,DEF11111,SupplyChain Co,75,15.75,1181.25,2025-01-25,Approved
```

### **Format 2: PDF PO File**

**Supported:**
- Scanned POs (OCR extraction)
- Digital POs (text extraction)
- Multi-page POs

**Requirements:**
- Clear, readable text
- Standard PO format
- Contains: PO number, product details, vendor, quantities, prices

**Example PO PDF Structure:**
```
PURCHASE ORDER #PO-2025-001
Vendor: TechCorp Inc
Date: 2025-01-15

Item Description    Product ID    Quantity    Unit Price    Total
Widget A           ABC12345      45          $10.50        $472.50
```

---

## 🎯 Usage Examples

### **Example 1: CSV Invoice + CSV PO**

**Invoice File:** `invoice_jan2025.csv`
```csv
InvoiceNo,PONo,ProductID,Quantity,UnitPrice,LineTotal
INV-001,PO-001,PROD-A,50,10.00,500.00
INV-002,PO-002,PROD-B,100,25.00,2500.00
```

**PO File:** `po_repository.csv`
```csv
PONo,ProductID,Vendor,Quantity,Price,Total
PO-001,PROD-A,Vendor A,45,10.00,450.00
PO-002,PROD-B,Vendor B,100,25.00,2500.00
```

**Upload both files** → System will detect quantity mismatch in PO-001!

---

### **Example 2: PDF Invoice + CSV PO**

**Invoice File:** `invoice_scan.pdf` (scanned document)

**PO File:** `po_database.csv`
```csv
PONo,ProductID,Vendor,Quantity,Price,Total
PO-2025-001,ABC12345,TechCorp,45,10.50,472.50
```

**Upload both files** → System will OCR the PDF and match with PO database!

---

### **Example 3: Multiple Invoices + Single PO Database**

**Invoice Files:**
- `invoice1.csv`
- `invoice2.pdf`
- `invoice3.csv`

**PO File:**
- `all_pos.csv` (contains all POs)

**Upload all files** → System will process each invoice and match against PO database!

---

## 📂 File Placement

### **Option 1: Upload via Dashboard**
1. Open dashboard: `http://localhost:8501`
2. Go to "Upload & Reconcile" tab
3. Click "Browse files"
4. Select invoice files (CSV/PDF)
5. System will match against PO repository

### **Option 2: Place in Directories**

**Invoice Files:**
```
data/invoices/
├── invoice1.csv
├── invoice2.pdf
└── invoice3.csv
```

**PO Files:**
```
data/po_repository/
├── pos_2025.csv
└── vendor_pos.csv
```

---

## ✅ Validation Rules

### **Invoice File Validation:**
- Must have: Invoice_Number, PO_Number, Product_ID
- Quantities and prices must be numeric
- At least one line item required

### **PO File Validation:**
- Must have: PO_Number, Product_ID
- Quantities and prices must be numeric
- At least one PO record required

---

## 🔧 Column Mapping

The system automatically maps common column name variations:

| Standard Column | Accepted Variations |
|----------------|---------------------|
| `Invoice_Number` | invoice_number, InvoiceNo, invoice_no |
| `PO_Number` | po_number, PONo, po_no, PurchaseOrder |
| `Product_ID` | product_id, ProductID, SKU, sku, ItemCode |
| `Quantity` | quantity, Qty, qty, Amount |
| `Price` | price, UnitPrice, unit_price, Rate |
| `Total` | total, LineTotal, line_total, Amount |

---

## 📊 Sample Data Templates

### **Invoice Template (CSV)**
```csv
Invoice_Number,PO_Number,Product_ID,Quantity_Inv,Price_Inv,Line_Total_Inv
INV-001,PO-001,PROD-001,10,50.00,500.00
INV-001,PO-001,PROD-002,5,100.00,500.00
INV-002,PO-002,PROD-003,20,25.00,500.00
```

### **PO Template (CSV)**
```csv
PO_Number,Product_ID,Vendor_Name,Quantity,Unit_Price,Total_Amount,Date,Status
PO-001,PROD-001,Vendor A,10,50.00,500.00,2025-01-15,Approved
PO-001,PROD-002,Vendor A,5,100.00,500.00,2025-01-15,Approved
PO-002,PROD-003,Vendor B,20,25.00,500.00,2025-01-20,Approved
```

---

## 🚀 Quick Start

1. **Prepare your files:**
   - Invoice file (CSV or PDF)
   - PO file (CSV or PDF)

2. **Upload via dashboard:**
   ```bash
   streamlit run dashboard.py
   ```

3. **Or use API:**
   ```python
   import requests
   
   files = [
       ('files', open('invoice.csv', 'rb')),
       ('files', open('po_repository.csv', 'rb'))
   ]
   
   response = requests.post('http://localhost:8000/upload', files=files)
   ```

4. **View results:**
   - Matched items
   - Mismatches with alerts
   - Risk scores
   - Recommendations

---

## ⚠️ Important Notes

1. **No Demo Data:** System no longer uses demo/sample data
2. **Real Files Required:** You must provide actual invoice and PO files
3. **Both Files Needed:** Upload both invoice AND PO files for reconciliation
4. **CSV Recommended:** CSV files process faster than PDFs
5. **PDF Requirements:** Install Poppler for PDF processing

---

## 🎯 Best Practices

1. **Use CSV for speed:** CSV files are processed instantly
2. **Use PDF for scanned documents:** OCR handles scanned invoices
3. **Consistent naming:** Use standard column names when possible
4. **Clean data:** Remove empty rows and invalid characters
5. **One PO database:** Maintain all POs in a single CSV file

---

**Ready to reconcile? Upload your invoice and PO files now!** 🚀
