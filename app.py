from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file
from database import db, Product, RawMaterial, Sale, Settings
from datetime import datetime
from werkzeug.utils import secure_filename
import os
import csv
import io

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cashew_inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'bamane-cashew-secret-key-2025'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Company Information
COMPANY_NAME = "Bamane Cashew"
COMPANY_ADDRESS = "Sangli 416416, Maharashtra"

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()

    # Initialize with default raw material if not exists
    if RawMaterial.query.count() == 0:
        default_raw = RawMaterial(
            name='Raw Cashew Nuts',
            quantity=1000.0,
            unit='kg',
            cost_per_unit=250.0
        )
        db.session.add(default_raw)
        db.session.commit()

    # Initialize default settings
    if Settings.query.count() == 0:
        default_settings = Settings(
            banner_image='https://images.unsplash.com/photo-1599599810769-bcde5a160d32?w=1200',
            default_gst=18.0
        )
        db.session.add(default_settings)
        db.session.commit()

@app.route('/')
def dashboard():
    products = Product.query.all()
    raw_materials = RawMaterial.query.all()
    settings = Settings.query.first()

    total_products = len(products)
    total_raw_material = sum([rm.quantity for rm in raw_materials])
    total_cost_value = sum([p.cost_price * p.quantity for p in products])
    total_selling_value = sum([p.selling_price * p.quantity for p in products])

    # Calculate total sales
    sales = Sale.query.all()
    total_sales = sum([s.final_amount for s in sales])
    total_sales_count = len(sales)

    if total_cost_value > 0:
        profit_margin = ((total_selling_value - total_cost_value) / total_cost_value) * 100
    else:
        profit_margin = 0

    recent_products = Product.query.order_by(Product.created_at.desc()).limit(5).all()
    recent_sales = Sale.query.order_by(Sale.created_at.desc()).limit(5).all()

    return render_template('dashboard.html',
                         total_products=total_products,
                         total_raw_material=total_raw_material,
                         total_cost_value=total_cost_value,
                         total_selling_value=total_selling_value,
                         profit_margin=profit_margin,
                         recent_products=recent_products,
                         recent_sales=recent_sales,
                         raw_materials=raw_materials,
                         total_sales=total_sales,
                         total_sales_count=total_sales_count,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/products')
def products():
    all_products = Product.query.all()
    settings = Settings.query.first()
    return render_template('products.html', products=all_products,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        quantity = float(request.form['quantity'])
        cost_price = float(request.form['cost_price'])
        selling_price = float(request.form['selling_price'])
        description = request.form.get('description', '')
        subtract_raw = request.form.get('subtract_raw') == 'on'
        raw_material_used = float(request.form.get('raw_material_used', 0))

        new_product = Product(
            name=name,
            quantity=quantity,
            cost_price=cost_price,
            selling_price=selling_price,
            description=description
        )

        if subtract_raw and raw_material_used > 0:
            raw_material = RawMaterial.query.first()
            if raw_material and raw_material.quantity >= raw_material_used:
                raw_material.quantity -= raw_material_used
            else:
                return "Insufficient raw material!", 400

        db.session.add(new_product)
        db.session.commit()

        return redirect(url_for('products'))

    raw_materials = RawMaterial.query.all()
    settings = Settings.query.first()
    return render_template('add_product.html', raw_materials=raw_materials,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/edit_product/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    product = Product.query.get_or_404(id)

    if request.method == 'POST':
        product.name = request.form['name']
        product.quantity = float(request.form['quantity'])
        product.cost_price = float(request.form['cost_price'])
        product.selling_price = float(request.form['selling_price'])
        product.description = request.form.get('description', '')

        db.session.commit()
        return redirect(url_for('products'))

    settings = Settings.query.first()
    return render_template('edit_product.html', product=product,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/delete_product/<int:id>')
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('products'))

@app.route('/sell_product/<int:id>', methods=['GET', 'POST'])
def sell_product(id):
    product = Product.query.get_or_404(id)
    settings = Settings.query.first()

    if request.method == 'POST':
        client_name = request.form['client_name']
        quantity_sold = float(request.form['quantity_sold'])
        selling_price = float(request.form['selling_price'])
        gst_percent = float(request.form['gst_percent'])
        discount_percent = float(request.form.get('discount_percent', 0))

        if quantity_sold > product.quantity:
            return "Insufficient product quantity!", 400

        # Calculations
        subtotal = quantity_sold * selling_price
        discount_amount = (subtotal * discount_percent) / 100
        amount_after_discount = subtotal - discount_amount
        gst_amount = (amount_after_discount * gst_percent) / 100
        final_amount = amount_after_discount + gst_amount

        # Create sale record
        sale = Sale(
            product_id=product.id,
            product_name=product.name,
            client_name=client_name,
            quantity_sold=quantity_sold,
            selling_price=selling_price,
            subtotal=subtotal,
            discount_percent=discount_percent,
            discount_amount=discount_amount,
            gst_percent=gst_percent,
            gst_amount=gst_amount,
            final_amount=final_amount
        )

        # Update product quantity
        product.quantity -= quantity_sold

        db.session.add(sale)
        db.session.commit()

        return redirect(url_for('sales'))

    return render_template('sell_product.html', product=product, settings=settings,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS)

@app.route('/sales')
def sales():
    all_sales = Sale.query.order_by(Sale.created_at.desc()).all()
    settings = Settings.query.first()

    total_sales_amount = sum([s.final_amount for s in all_sales])
    total_sales_count = len(all_sales)

    return render_template('sales.html', sales=all_sales,
                         total_sales_amount=total_sales_amount,
                         total_sales_count=total_sales_count,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/reports')
def reports():
    settings = Settings.query.first()
    products = Product.query.all()
    sales = Sale.query.all()
    raw_materials = RawMaterial.query.all()

    return render_template('reports.html',
                         products=products,
                         sales=sales,
                         raw_materials=raw_materials,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/download_report/<report_type>')
def download_report(report_type):
    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == 'products':
        writer.writerow(['ID', 'Product Name', 'Quantity (kg)', 'Cost Price (₹)', 
                        'Selling Price (₹)', 'Profit Margin %', 'Created Date'])
        products = Product.query.all()
        for p in products:
            writer.writerow([p.id, p.name, p.quantity, p.cost_price, 
                           p.selling_price, round(p.profit_margin_percentage, 2),
                           p.created_at.strftime('%Y-%m-%d')])

    elif report_type == 'sales':
        writer.writerow(['ID', 'Date', 'Product', 'Client Name', 'Quantity', 
                        'Price (₹)', 'Subtotal (₹)', 'Discount %', 'GST %', 
                        'Final Amount (₹)'])
        sales = Sale.query.order_by(Sale.created_at.desc()).all()
        for s in sales:
            writer.writerow([s.id, s.created_at.strftime('%Y-%m-%d %H:%M'), 
                           s.product_name, s.client_name, s.quantity_sold,
                           s.selling_price, s.subtotal, s.discount_percent,
                           s.gst_percent, s.final_amount])

    elif report_type == 'raw_materials':
        writer.writerow(['ID', 'Material Name', 'Quantity', 'Unit', 
                        'Cost per Unit (₹)', 'Total Value (₹)'])
        materials = RawMaterial.query.all()
        for m in materials:
            writer.writerow([m.id, m.name, m.quantity, m.unit, 
                           m.cost_per_unit, m.quantity * m.cost_per_unit])

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'{report_type}_report_{datetime.now().strftime("%Y%m%d")}.csv'
    )

@app.route('/add_raw_material', methods=['POST'])
def add_raw_material():
    if request.method == 'POST':
        raw_material = RawMaterial.query.first()
        quantity_to_add = float(request.form['quantity'])

        if raw_material:
            raw_material.quantity += quantity_to_add
        else:
            raw_material = RawMaterial(
                name='Raw Cashew Nuts',
                quantity=quantity_to_add,
                unit='kg',
                cost_per_unit=250.0
            )
            db.session.add(raw_material)

        db.session.commit()
        return redirect(url_for('dashboard'))

@app.route('/edit_raw_material/<int:id>', methods=['GET', 'POST'])
def edit_raw_material(id):
    material = RawMaterial.query.get_or_404(id)

    if request.method == 'POST':
        material.name = request.form['name']
        material.quantity = float(request.form['quantity'])
        material.cost_per_unit = float(request.form['cost_per_unit'])
        material.unit = request.form['unit']

        db.session.commit()
        return redirect(url_for('dashboard'))

    settings = Settings.query.first()
    return render_template('edit_raw_material.html', material=material,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS,
                         settings=settings)

@app.route('/settings', methods=['GET', 'POST'])
def settings_page():
    settings = Settings.query.first()

    if request.method == 'POST':
        if 'banner_image' in request.files:
            file = request.files['banner_image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                settings.banner_image = f'/static/uploads/{filename}'

        settings.default_gst = float(request.form.get('default_gst', 18.0))

        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('settings.html', settings=settings,
                         company_name=COMPANY_NAME,
                         company_address=COMPANY_ADDRESS)

@app.route('/api/dashboard_stats')
def dashboard_stats():
    products = Product.query.all()
    raw_materials = RawMaterial.query.all()

    total_products = len(products)
    total_raw_material = sum([rm.quantity for rm in raw_materials])
    total_cost_value = sum([p.cost_price * p.quantity for p in products])
    total_selling_value = sum([p.selling_price * p.quantity for p in products])

    if total_cost_value > 0:
        profit_margin = ((total_selling_value - total_cost_value) / total_cost_value) * 100
    else:
        profit_margin = 0

    return jsonify({
        'total_products': total_products,
        'total_raw_material': total_raw_material,
        'total_cost_value': total_cost_value,
        'total_selling_value': total_selling_value,
        'profit_margin': round(profit_margin, 2)
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
