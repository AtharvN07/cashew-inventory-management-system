# Bamane Cashew Inventory Management System v3

**Professional inventory management system for cashew processing industry**

## 🏢 Company Information
- **Name:** Bamane Cashew
- **Location:** Sangli 416416, Maharashtra
- **Version:** 3.0

## ✨ New Features in v3

### 1. **Customizable Banner**
- Beautiful cashew banner on top of every page
- Upload custom banner from local device
- Edit banner anytime from Settings page

### 2. **Raw Material Price Management**
- Edit raw material prices
- Update quantity and cost per unit
- Track total raw material value

### 3. **Advanced Sales System**
- Sell products directly from products page
- Enter client name for each sale
- Custom selling price per sale
- Editable GST percentage
- Discount percentage option
- Automatic calculations:
  - Subtotal
  - Discount amount
  - Amount after discount
  - GST amount
  - Final amount

### 4. **Sales History**
- Complete sales tracking
- View all transactions
- Client-wise sales data
- Download sales report as CSV

### 5. **Comprehensive Reports**
- Products Report (with CSV download)
- Sales Report (with CSV download)
- Raw Materials Report (with CSV download)
- Quick statistics overview

### 6. **Professional UI Design**
- Subtle, elegant color scheme
- Clean and professional look
- Better readability
- Smooth animations
- Responsive design

## 🚀 Quick Start

### Installation

1. **Extract the ZIP file**
2. **Double-click `run.bat`** (Windows)
3. **Wait for setup** (installs dependencies automatically)
4. **Access dashboard** at `http://localhost:5000`

### Manual Installation

```bash
pip install -r requirements.txt
python app.py
```

## 📖 User Guide

### Dashboard
- View key statistics
- Monitor raw materials
- See recent products and sales
- Profit margin visualization

### Products Management
1. **Add Product:** Click "Add New Product"
2. **Edit Product:** Click edit icon in products table
3. **Delete Product:** Click delete icon (with confirmation)
4. **Sell Product:** Click green cart icon

### Selling Products
1. Go to Products page
2. Click **Cart icon** on the product you want to sell
3. Fill in:
   - Client Name
   - Quantity to sell
   - Selling price (editable)
   - GST percentage (editable)
   - Discount percentage (optional)
4. View real-time calculation preview
5. Click "Complete Sale"

### Raw Material Management
1. **View:** Dashboard shows current stock
2. **Add Stock:** Use input field on dashboard
3. **Edit:** Click "Edit" button next to raw material
4. **Update:** Change quantity, price, or unit

### Reports
1. Navigate to Reports page
2. Choose report type:
   - Products Report
   - Sales Report
   - Raw Materials Report
3. Click "Download CSV"
4. Open in Excel or Google Sheets

### Settings
1. **Banner Image:**
   - Upload new banner from device
   - Supports JPG, PNG, WebP
   - Recommended: 1200x250 pixels

2. **Default GST:**
   - Set default GST percentage
   - Used automatically in sales

## 📊 Database Models

### Product
- Name, Description
- Quantity, Cost Price, Selling Price
- Profit calculations

### Sale
- Client Name, Product details
- Quantity, Prices
- Discount, GST
- Final Amount

### RawMaterial
- Name, Quantity, Unit
- Cost per unit

### Settings
- Banner image path
- Default GST percentage

## 🔧 Customization

### Change Port
Edit `app.py`, line at bottom:
```python
app.run(debug=True, host='0.0.0.0', port=5000)  # Change port here
```

### Change Colors
Edit `static/css/style.css`:
```css
:root {
    --primary: #2c5f7d;  /* Change colors */
    --success: #2d6a4f;
    /* etc... */
}
```

## 📁 File Structure

```
bamane-cashew-inventory_v3/
├── app.py                      # Main application
├── database.py                 # Database models
├── requirements.txt            # Dependencies
├── run.bat                     # Launcher
├── README.md                   # This file
├── static/
│   ├── css/style.css          # Styles
│   ├── js/dashboard.js        # JavaScript
│   └── uploads/               # Uploaded banners
└── templates/
    ├── base.html              # Base template
    ├── dashboard.html         # Dashboard
    ├── products.html          # Products list
    ├── add_product.html       # Add product
    ├── edit_product.html      # Edit product
    ├── sell_product.html      # Sell interface
    ├── sales.html             # Sales history
    ├── reports.html           # Reports page
    ├── settings.html          # Settings
    └── edit_raw_material.html # Edit raw material
```

## 🔐 Security Notes

For production use:
1. Change `SECRET_KEY` in app.py
2. Use production database (PostgreSQL/MySQL)
3. Enable HTTPS
4. Add user authentication
5. Regular backups

## 📞 Support

**Bamane Cashew**  
Sangli 416416, Maharashtra

## 📝 Version History

**v3.0** (Current)
- Banner customization
- Advanced sales system
- GST and discount calculations
- Comprehensive reports
- Professional UI redesign

**v2.0**
- Raw material tracking
- Product management
- Basic dashboard

**v1.0**
- Initial release

## 📄 License

Proprietary software for Bamane Cashew.

---

© 2025 Bamane Cashew. All rights reserved.
