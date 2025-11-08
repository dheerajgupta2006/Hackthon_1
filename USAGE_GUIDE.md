# 🚀 Quick Usage Guide - Invoice-PO Reconciliation Agent

## 📋 What You Need

### **Required: 2 Types of Files**

1. **Invoice File(s)** - Your invoice data
2. **PO File(s)** - Your purchase order data

### **Supported Formats**
- ✅ **CSV** (Recommended - fastest processing)
- ✅ **PDF** (Requires Poppler installed)
- ✅ **Images** (PNG, JPG - for scanned documents)

---

## 🎯 Quick Start (3 Steps)

### **Step 1: Prepare Your Files**

#### **Invoice File (CSV Example)**
Create `my_invoices.csv`:
```csv
Invoice_Number,PO_Number,Product_ID,Quantity_Inv,Price_Inv,Line_Total_Inv
INV-001,PO-001,PROD-A,50,10.00,500.00
INV-002,PO-002,PROD-B,100,25.00,2500.00
```

#### **PO File (CSV Example)**
Create `my_pos.csv`:
```csv
PO_Number,Product_ID,Vendor_Name,Quantity,Unit_Price,Total_Amount
PO-001,PROD-A,Vendor A,45,10.00,450.00
PO-002,PROD-B,Vendor B,100,25.00,2500.00
```

### **Step 2: Launch Dashboard**
```bash
streamlit run dashboard.py
```

### **Step 3: Upload & Reconcile**
1. Open http://localhost:8501
2. Go to "Upload & Reconcile" tab
3. Upload invoice file(s) in first uploader
4. Upload PO file(s) in second uploader
5. Click "Start Reconciliation"
6. View results!

---

## 📊 What Happens Next

### **Automatic Processing:**
1. ✅ **Agent 1** extracts data from your files
2. ✅ **Agent 2** matches invoices with POs
3. ✅ **Agent 3** detects mismatches and calculates risk
4. ✅ **Agent 4** awards points and generates recommendations
5. ✅ **Agent 5** creates audit trail
6. ✅ **Agent 6** scores vendor sustainability

### **Results You'll See:**
- 📊 Total items processed
- ✅ Perfect matches count
- ⚠️ Mismatches with natural language alerts
- 🎯 Risk scores (0.0-1.0)
- 🏆 Points earned
- 🌱 Sustainability scores
- 🔗 Audit trail

---

## 💡 Example Scenarios

### **Scenario 1: Perfect Match**
**Invoice:** 50 units of PROD-A at $10.00  
**PO:** 50 units of PROD-A at $10.00  
**Result:** ✅ Perfect match! +100 points

### **Scenario 2: Quantity Mismatch**
**Invoice:** 50 units of PROD-A at $10.00  
**PO:** 45 units of PROD-A at $10.00  
**Result:** ⚠️ Mismatch detected!  
**Alert:** "Invoice #INV-001 (Product PROD-A) has quantity 50 but PO shows 45 → Difference: 5 units (11.1%)"  
**Points:** +30 points

### **Scenario 3: Price Mismatch**
**Invoice:** 50 units of PROD-A at $12.00  
**PO:** 50 units of PROD-A at $10.00  
**Result:** ⚠️ Price mismatch!  
**Alert:** "Invoice #INV-001 (Product PROD-A) has price $12.00 but PO shows $10.00 → Difference: $2.00 (20.0%)"  
**Risk:** High (0.85)

---

## 📁 File Templates

### **Use Our Templates**
Located in `data/templates/`:
- `invoice_template.csv` - Copy and fill with your data
- `po_template.csv` - Copy and fill with your data

### **Column Names (Flexible)**
The system auto-maps common variations:

**Invoice Columns:**
- `Invoice_Number` (or `invoice_number`, `InvoiceNo`)
- `PO_Number` (or `po_number`, `PONo`)
- `Product_ID` (or `product_id`, `SKU`)
- `Quantity_Inv` (or `quantity`, `Qty`)
- `Price_Inv` (or `price`, `UnitPrice`)
- `Line_Total_Inv` (or `total`, `LineTotal`)

**PO Columns:**
- `PO_Number` (or `po_number`, `PONo`)
- `Product_ID` (or `product_id`, `SKU`)
- `Vendor_Name` (or `vendor`, `Supplier`)
- `Quantity` (or `quantity`, `Qty`)
- `Unit_Price` (or `price`, `Price`)
- `Total_Amount` (or `total`, `Total`)

---

## 🎯 Best Practices

### **For Best Results:**
1. ✅ **Use CSV files** - Fastest and most reliable
2. ✅ **Clean data** - Remove empty rows
3. ✅ **Consistent naming** - Use standard column names
4. ✅ **Upload both files** - Invoice AND PO required
5. ✅ **One PO database** - Keep all POs in single file

### **For PDF Files:**
1. ✅ **Install Poppler** - Required for PDF processing
2. ✅ **High quality scans** - 300 DPI recommended
3. ✅ **Clear text** - Avoid handwritten documents
4. ✅ **Standard format** - Use typical invoice/PO layouts

---

## 🔧 Troubleshooting

### **Problem: "No data extracted"**
**Solution:** 
- Check file format (CSV recommended)
- Verify column names match expected format
- Ensure file is not empty

### **Problem: "PDF extraction failed"**
**Solution:**
- Install Poppler: https://github.com/oschwartz10612/poppler-windows/releases/
- Add to PATH: `C:\Program Files\poppler\Library\bin`
- Or use CSV instead

### **Problem: "No matches found"**
**Solution:**
- Verify PO numbers match between invoice and PO files
- Check Product IDs are consistent
- Ensure both files uploaded

### **Problem: "Gemini API error"**
**Solution:**
- Add API key to `.env` file
- Get key from: https://makersuite.google.com/app/apikey
- Restart dashboard

---

## 📞 Need Help?

### **Documentation:**
- `FILE_FORMATS.md` - Detailed file format guide
- `README.md` - Full system documentation
- `QUICKSTART.md` - 5-minute setup guide

### **Sample Files:**
- `data/templates/invoice_template.csv`
- `data/templates/po_template.csv`

### **API Documentation:**
- Start API: `python api.py`
- Visit: http://localhost:8000/docs

---

## 🎉 You're Ready!

**Just 3 steps:**
1. Prepare CSV files (invoice + PO)
2. Launch dashboard
3. Upload and reconcile!

**Processing time:** ~10-15 seconds for 60 invoices

**Happy reconciling! 🚀**
